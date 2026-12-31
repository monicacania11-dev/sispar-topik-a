# Bagian 10: waktu H2D, kernel, D2H, dan total untuk FFT 1-D, STFT, dan korelasi dalam satu sesi (TOR Bagian 2, Topik A).
# Jalankan dulu bagian 1 sampai 5 notebook colab_gpu_topik_a.ipynb. Protokol sama dengan pengukuran utama:
# transfer pageable, CUDA Event, 2 run pemanasan, 5 run penstabil, 10 run terukur.
import csv, gc, pathlib
from datetime import datetime, timezone
import numpy as np
import cupy as cp

perlu = ['GPU_INFO', 'rel_err', 'AMBANG', 'L_FRAME', 'H_TPL', 'korelasi_direct_np', 'korelasi_gpu', 'mf_colab',
         'ukur_event', 'ringkas', 'kondisi_gpu', 'kondisi', 'N_WARMUP', 'N_STABIL', 'N_RUNS']
kurang = [k for k in perlu if k not in globals()]
if kurang:
    raise RuntimeError('Jalankan dulu bagian 1 sampai 5. Belum terdefinisi: ' + ', '.join(kurang))
p_stream = pathlib.Path('/content/kerja/verified/topik_a/iq_stream_10M_complex64.npy')
if not p_stream.is_file():
    raise RuntimeError('Data belum ada. Jalankan dulu bagian 2 dan 3.')

stream_t = np.load(p_stream, mmap_mode='r')
hg_t = cp.asarray(np.conj(H_TPL)); M_t = H_TPL.shape[0]
baris_t, awal_kondisi = [], len(kondisi)


def catat_t(kernel, impl, n, waktu, warmup_s, err, byte):
    for i, w in enumerate(waktu):
        baris_t.append({
            'timestamp_utc': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
            'run_id': i, 'kernel': kernel, 'impl': impl, 'n': n, 'byte': byte, 'waktu_s': w,
            'warmup_s': warmup_s if i == 0 else '', 'rel_err': err, 'lolos_kebenaran': bool(err < AMBANG),
            'ambang': AMBANG, 'gpu': GPU_INFO['gpu_nama'], 'cupy': GPU_INFO['cupy'],
            'data_seed': mf_colab['seed'], 'data_script_version': mf_colab['script_version'],
            'protokol': f'pageable; {N_WARMUP} pemanasan, {N_STABIL} penstabil, {len(waktu)} run'})


for n in (10_000, 100_000, 1_000_000, 10_000_000):
    x1 = np.ascontiguousarray(stream_t[:n])
    nf = n // L_FRAME
    xb = np.ascontiguousarray(x1[:nf * L_FRAME].reshape(nf, L_FRAME))
    KERNEL_T = {
        'fft': (x1, lambda g: cp.fft.fft(g), np.fft.fft(x1)),
        'stft': (xb, lambda g: cp.fft.fft(g, axis=1), np.fft.fft(xb, axis=1)),
        'corr': (x1, lambda g, o=n - M_t + 1: korelasi_gpu(g, hg_t, o, M_t), korelasi_direct_np(x1, H_TPL)),
    }
    print(f'\nN = {n:,}')
    for k, (x, f, ref) in KERNEL_T.items():
        kondisi_gpu(k, n, 'sebelum')
        xg, warm, w = ukur_event(lambda: cp.asarray(x))
        catat_t(k, 'gpu_h2d', n, w, warm, rel_err(x, cp.asnumpy(xg)), x.nbytes); med = [np.median(w)]
        yg, warm, w = ukur_event(lambda: f(xg))
        e = rel_err(ref, cp.asnumpy(yg)); catat_t(k, 'gpu_kernel', n, w, warm, e, x.nbytes); med.append(np.median(w))
        y, warm, w = ukur_event(lambda: cp.asnumpy(yg))
        catat_t(k, 'gpu_d2h', n, w, warm, rel_err(ref, y), ref.astype(np.complex64).nbytes); med.append(np.median(w))
        y, warm, w = ukur_event(lambda: cp.asnumpy(f(cp.asarray(x))))
        e = rel_err(ref, y); catat_t(k, 'gpu_total', n, w, warm, e, x.nbytes); med.append(np.median(w))
        kondisi_gpu(k, n, 'sesudah')
        print(f'  {k:5s} H2D {med[0]*1e3:9.3f} | kernel {med[1]*1e3:9.3f} | D2H {med[2]*1e3:9.3f} | total {med[3]*1e3:9.3f} ms'
              f' | galat {e:.1e} {"LOLOS" if e < AMBANG else "GAGAL"}')
        del xg, yg, y
        cp.get_default_memory_pool().free_all_blocks()
    del KERNEL_T, x1, xb, x, f, ref
    gc.collect()

gagal_t = [b for b in baris_t if not b['lolos_kebenaran']]
cap = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
berkas_t = {f'gpu_transfer_{cap}.csv': baris_t, f'gpu_transfer_kondisi_{cap}.csv': kondisi[awal_kondisi:]}
for nama_t, data_t in berkas_t.items():
    with open(nama_t, 'w', newline='', encoding='utf-8') as fh:
        tulis = csv.DictWriter(fh, fieldnames=list(data_t[0])); tulis.writeheader(); tulis.writerows(data_t)
print(f'\nSelesai. {len(baris_t)} run tercatat; gagal kebenaran: {len(gagal_t)}.')
from google.colab import files
for nama_t in berkas_t:
    files.download(nama_t)
