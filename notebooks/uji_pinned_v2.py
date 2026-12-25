# Bagian 9b: uji ulang pinned vs pageable (protokol v2). Jalankan dulu bagian 1 sampai 5 (termasuk kernel korelasi GPU).
# Bedanya dari bagian 9: urutan diacak per putaran, 30 run, clock GPU dinaikkan dan dicatat di setiap run, ada D2H pageable
# dengan buffer dipakai ulang, biaya salin diukur langsung di dalam total, dan STFT serta korelasi ikut diuji.
import gc, time, csv, pathlib, subprocess, sys
from datetime import datetime, timezone
import numpy as np
import cupy as cp
import cupyx

perlu = ['GPU_INFO', 'rel_err', 'AMBANG', 'L_FRAME', 'H_TPL', 'korelasi_direct_np', 'korelasi_gpu', 'mf_colab']
kurang = [k for k in perlu if k not in globals()]
if kurang:
    raise RuntimeError('Jalankan dulu bagian 1 sampai 5. Belum terdefinisi: ' + ', '.join(kurang))
p_stream = pathlib.Path('/content/kerja/verified/topik_a/iq_stream_10M_complex64.npy')
if not p_stream.is_file():
    raise RuntimeError('Data belum ada. Jalankan dulu bagian 2 dan 3.')

try:
    import pynvml
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'nvidia-ml-py'], check=True)
    import pynvml
pynvml.nvmlInit()
_h = pynvml.nvmlDeviceGetHandleByIndex(0)
clock_sm = lambda: pynvml.nvmlDeviceGetClockInfo(_h, pynvml.NVML_CLOCK_SM)

RUN_V2, PEMANASAN_V2, SEED_URUTAN = 30, 7, 2026
UKURAN_V2 = [10_000, 100_000, 1_000_000, 10_000_000]
sinkron = cp.cuda.Stream.null.synchronize
beban = cp.ones(1 << 20, dtype=cp.complex64)

def panaskan(detik):
    """Beban GPU di luar pengukuran supaya clock tidak turun ke kondisi idle."""
    t = time.perf_counter()
    while True:
        cp.fft.fft(beban); sinkron()
        if time.perf_counter() - t >= detik:
            return

stream_v2 = np.load(p_stream, mmap_mode='r')
hg = cp.asarray(np.conj(H_TPL)); M_TPL = H_TPL.shape[0]
acak = np.random.default_rng(SEED_URUTAN)
baris_v2 = []

for n in UKURAN_V2:
    x1 = np.array(stream_v2[:n])
    nf = n // L_FRAME
    KERNEL = {
        'fft': (x1, lambda g: cp.fft.fft(g), np.fft.fft(x1)),
        'stft': (x1[:nf * L_FRAME].reshape(nf, L_FRAME), lambda g: cp.fft.fft(g, axis=1),
                 np.fft.fft(x1[:nf * L_FRAME].reshape(nf, L_FRAME), axis=1)),
        'corr': (x1, lambda g, o=n - M_TPL + 1: korelasi_gpu(g, hg, o, M_TPL), korelasi_direct_np(x1, H_TPL)),
    }
    uji = {}      # (kernel, impl) -> (fungsi, referensi)
    for k, (x, f, ref) in KERNEL.items():
        xp = cupyx.empty_pinned(x.shape, dtype=np.complex64); np.copyto(xp, x)
        yp = cupyx.empty_pinned(ref.shape, dtype=np.complex64); yp[...] = 0
        yn = np.zeros(ref.shape, dtype=np.complex64)          # pageable, dipakai ulang
        def salin_total(x=x, xp=xp, yp=yp, f=f):
            np.copyto(xp, x)
            return f(cp.asarray(xp)).get(out=yp)
        uji[k, 'total_pageable'] = (lambda x=x, f=f: cp.asnumpy(f(cp.asarray(x))), ref)
        uji[k, 'total_pageable_ulang'] = (lambda x=x, f=f, yn=yn: f(cp.asarray(x)).get(out=yn), ref)
        uji[k, 'total_pinned'] = (lambda xp=xp, f=f, yp=yp: f(cp.asarray(xp)).get(out=yp), ref)
        uji[k, 'total_pinned_salin'] = (salin_total, ref)
        if k == 'fft':
            yg = f(cp.asarray(x)); sinkron()
            uji[k, 'h2d_pageable'] = (lambda x=x: cp.asarray(x), x)
            uji[k, 'h2d_pinned'] = (lambda xp=xp: cp.asarray(xp), x)
            uji[k, 'd2h_pageable'] = (lambda yg=yg: cp.asnumpy(yg), ref)
            uji[k, 'd2h_pageable_ulang'] = (lambda yg=yg, yn=yn: yg.get(out=yn), ref)
            uji[k, 'd2h_pinned'] = (lambda yg=yg, yp=yp: yg.get(out=yp), ref)
            uji[k, 'salin_ke_pinned'] = (lambda x=x, xp=xp: np.copyto(xp, x), None)

    for fn, _ in uji.values():
        for _i in range(PEMANASAN_V2):
            fn()
        sinkron()
    panaskan(2.0)
    kunci = list(uji)
    mulai, selesai = cp.cuda.Event(), cp.cuda.Event()
    gc.collect(); gc.disable()
    for r in range(RUN_V2):
        for posisi, j in enumerate(acak.permutation(len(kunci))):
            k, impl = kunci[j]; fn, ref = uji[k, impl]
            panaskan(0.005)
            t0 = time.perf_counter()
            mulai.record(); hasil = fn(); selesai.record(); selesai.synchronize()
            host_s = time.perf_counter() - t0
            clk = clock_sm()
            w = host_s if impl == 'salin_ke_pinned' else cp.cuda.get_elapsed_time(mulai, selesai) / 1000.0
            err = ''
            if ref is not None and r in (0, RUN_V2 - 1):       # kebenaran dicek di run pertama dan terakhir
                err = rel_err(ref, cp.asnumpy(hasil))
            baris_v2.append({
                'timestamp_utc': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                'run_id': r, 'urutan': posisi, 'kernel': k, 'impl': impl, 'n': n, 'byte': KERNEL[k][0].nbytes,
                'waktu_s': w, 'waktu_host_s': host_s, 'clock_sm_mhz': clk, 'rel_err': err,
                'lolos_kebenaran': '' if err == '' else bool(err < AMBANG), 'ambang': AMBANG,
                'gpu': GPU_INFO['gpu_nama'], 'cupy': GPU_INFO['cupy'], 'data_seed': mf_colab['seed'],
                'data_script_version': mf_colab['script_version'], 'seed_urutan': SEED_URUTAN,
                'protokol': f'v2: {PEMANASAN_V2} pemanasan, {RUN_V2} run, urutan acak per putaran, beban 5 ms sebelum tiap run'})
            del hasil
    gc.enable()

    print(f'\nN = {n:,}')
    for k, impl in kunci:
        b = [q for q in baris_v2 if (q['kernel'], q['impl'], q['n']) == (k, impl, n)]
        a = np.array([q['waktu_s'] for q in b]) * 1e3
        c = [q['clock_sm_mhz'] for q in b]
        print(f'  {k:5s}{impl:22s} median {np.median(a):9.3f}  IQR {np.percentile(a, 25):9.3f}-{np.percentile(a, 75):9.3f}'
              f'  maks {a.max():9.3f} ms  clock {min(c)}-{max(c)} MHz')
    del uji, KERNEL, fn, ref, x, xp, yp, yn, yg, f, x1, salin_total
    gc.collect(); cp.get_default_memory_pool().free_all_blocks(); cp.get_default_pinned_memory_pool().free_all_blocks()

gagal_v2 = [q for q in baris_v2 if q['lolos_kebenaran'] is False]
nama_v2 = 'gpu_pinned_v2_' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '.csv'
with open(nama_v2, 'w', newline='', encoding='utf-8') as fh:
    tulis = csv.DictWriter(fh, fieldnames=list(baris_v2[0])); tulis.writeheader(); tulis.writerows(baris_v2)
print(f'\nSelesai. {len(baris_v2)} run tercatat; gagal kebenaran: {len(gagal_v2)}. Berkas: {nama_v2}')
from google.colab import files
files.download(nama_v2)
