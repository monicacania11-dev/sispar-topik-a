"""Harness eksperimen CPU Topik A.

PENTING: file ini mengunci thread BLAS/OpenMP SEBELUM numpy diimpor.
Jangan memindahkan baris import.

Pemakaian:
    python bench/bench_cpu.py --kernel fft   --runs 5
    python bench/bench_cpu.py --kernel corr  --runs 5
    python bench/bench_cpu.py --kernel both  --runs 5 --sizes 10000,100000,1000000
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# ---- penguncian thread HARUS mendahului import numpy -------------------------
from src.env_lock import cap_numba_threads, lock_threads, verify_locked   # noqa: E402
lock_threads(1)
import os as _os                                                  # noqa: E402
# Label diambil dari konfigurasi yang benar-benar berlaku, bukan ditulis mati.
# (CSV 2026-12-21 masih memuat label lama "OMP/OPENBLAS/MKL=1" yang keliru:
#  OMP_NUM_THREADS sebenarnya dihapus oleh lock_threads; lihat README.)
LABEL_KUNCI = (f"BLAS=1; OMP_NUM_THREADS="
               f"{_os.environ.get('OMP_NUM_THREADS', 'tidak diset')}")
# Plafon thread Numba dinaikkan agar skenario p = 8 bisa dijalankan juga di
# mesin < 8 core (mode oversubscribed, dilaporkan apa adanya di paper).
cap_numba_threads(max(int(v) for v in
                      (sys.argv[sys.argv.index("--p") + 1].split(",")
                       if "--p" in sys.argv else ["1", "2", "4", "8"])))
# -----------------------------------------------------------------------------

import argparse                                                 # noqa: E402
import numpy as np                                              # noqa: E402

from bench.harness import PencatatCSV, info_lingkungan, ukur     # noqa: E402
from src import correctness as cc                                # noqa: E402
from src import signals                                          # noqa: E402
from src.kernels_seq import fft_seq, korelasi_direct, korelasi_fft  # noqa: E402

UKURAN_DEFAULT = [10_000, 100_000, 1_000_000, 10_000_000]
P_DEFAULT = [1, 2, 4, 8]


def ringkas(waktu):
    a = np.asarray(waktu, dtype=np.float64)
    return f"median {np.median(a):.4f}s  mean {a.mean():.4f}s  std {a.std(ddof=1):.4f}s"


def jalankan_fft(csv, sizes, ps, runs, data_dir, meta):
    from src.kernels_cpu import fft_cpu, warmup_fft_cpu

    print("\n" + "=" * 72)
    print("KERNEL 1: FFT  (numpy.fft 1 thread  vs  scipy.fft workers=p)")
    print("=" * 72)

    for n in sizes:
        x = signals.load_stream(n, data_dir)
        print(f"\n--- N = {n:,} ---")

        # --- T1 absolut: numpy.fft, 1 thread, tanpa pustaka paralel ----------
        ref, warm, waktu = ukur(lambda: fft_seq(x), runs)
        print(f"  seq  numpy.fft        : {ringkas(waktu)}")
        for i, w in enumerate(waktu):
            csv.catat(run_id=i, kernel="fft", impl="seq_numpy", n=n, p=1,
                      threads_numba="", waktu_s=w, warmup_s=warm if i == 0 else "",
                      rel_err=0.0, lolos_kebenaran=True, ambang=cc.AMBANG,
                      thread_lock=LABEL_KUNCI, catatan="T1 absolut", **meta)

        # --- scipy.fft paralel ----------------------------------------------
        for p in ps:
            warmup_fft_cpu(x[: min(n, 4096)], p)   # plan ducc + pool thread
            hasil, warm, waktu = ukur(lambda: fft_cpu(x, p), runs)
            r = cc.check(ref, hasil, label=f"fft N={n} p={p}")
            tag = "T1 relatif" if p == 1 else ""
            print(f"  cpu  scipy workers={p:<2}: {ringkas(waktu)}  "
                  f"rel_err {r['rel_err']:.2e} {'LOLOS' if r['lolos'] else 'GAGAL'}")
            for i, w in enumerate(waktu):
                csv.catat(run_id=i, kernel="fft", impl="cpu_scipy", n=n, p=p,
                          threads_numba="", waktu_s=w, warmup_s=warm if i == 0 else "",
                          rel_err=r["rel_err"], lolos_kebenaran=r["lolos"],
                          ambang=r["ambang"], thread_lock=LABEL_KUNCI,
                          catatan=tag, **meta)
        del x


def jalankan_korelasi(csv, sizes, ps, runs, data_dir, meta):
    from src.kernels_cpu import korelasi_cpu, warmup_korelasi_cpu

    print("\n" + "=" * 72)
    print("KERNEL 2: MATCHED FILTER  (direct O(N*M) vs FFT O(N log N) vs Numba prange)")
    print("=" * 72)

    h = signals.matched_filter_template()
    m = h.shape[0]
    print(f"Template: {m} tap, seed {meta['template_seed']}")

    jit_s = warmup_korelasi_cpu(h, threads=1)
    print(f"Kompilasi JIT Numba (dicatat terpisah): {jit_s:.3f} s")

    for n in sizes:
        x = signals.load_stream(n, data_dir)
        print(f"\n--- N = {n:,} ---")

        # --- T1 absolut kandidat 1: direct O(N*M) ----------------------------
        ref, warm, waktu = ukur(lambda: korelasi_direct(x, h), runs)
        print(f"  seq  direct O(N*M)   : {ringkas(waktu)}")
        for i, w in enumerate(waktu):
            csv.catat(run_id=i, kernel="corr", impl="seq_direct", n=n, p=1,
                      threads_numba="", waktu_s=w, warmup_s=warm if i == 0 else "",
                      rel_err=0.0, lolos_kebenaran=True, ambang=cc.AMBANG,
                      thread_lock=LABEL_KUNCI,
                      catatan="referensi kebenaran; T1 absolut (algoritma sama)", **meta)

        # --- T1 absolut kandidat 2: FFT O(N log N) ---------------------------
        hasil, warm, waktu = ukur(lambda: korelasi_fft(x, h), runs)
        r = cc.check(ref, hasil, label=f"corr_fft N={n}")
        print(f"  seq  fft O(N log N)  : {ringkas(waktu)}  "
              f"rel_err {r['rel_err']:.2e} {'LOLOS' if r['lolos'] else 'GAGAL'}")
        for i, w in enumerate(waktu):
            csv.catat(run_id=i, kernel="corr", impl="seq_fft", n=n, p=1,
                      threads_numba="", waktu_s=w, warmup_s=warm if i == 0 else "",
                      rel_err=r["rel_err"], lolos_kebenaran=r["lolos"], ambang=r["ambang"],
                      thread_lock=LABEL_KUNCI,
                      catatan="T1 absolut (algoritma sekuensial TERBAIK)", **meta)

        # --- Numba prange ----------------------------------------------------
        for p in ps:
            hasil, warm, waktu = ukur(lambda: korelasi_cpu(x, h, p), runs)
            r = cc.check(ref, hasil, label=f"corr N={n} p={p}")
            tag = "T1 relatif" if p == 1 else ""
            print(f"  cpu  numba prange p={p:<2}: {ringkas(waktu)}  "
                  f"rel_err {r['rel_err']:.2e} {'LOLOS' if r['lolos'] else 'GAGAL'}")
            for i, w in enumerate(waktu):
                csv.catat(run_id=i, kernel="corr", impl="cpu_numba", n=n, p=p,
                          threads_numba=p, waktu_s=w,
                          warmup_s=(jit_s if (i == 0 and p == ps[0] and n == sizes[0]) else ""),
                          rel_err=r["rel_err"], lolos_kebenaran=r["lolos"],
                          ambang=r["ambang"], thread_lock=LABEL_KUNCI,
                          catatan=tag, **meta)
        del x



def jalankan_stft(csv, sizes, ps, runs, data_dir, meta):
    """Skenario FFT ter-batch (STFT). Efek workers=p bergantung pada paket SciPy: ada di Linux/WSL2, tidak ada di Windows."""
    from src.kernels_cpu import stft_cpu, warmup_stft_cpu
    from src.kernels_seq import L_FRAME, ke_frame, stft_seq

    print("\n" + "=" * 72)
    print(f"KERNEL 1b: FFT TER-BATCH / STFT  (frame {L_FRAME}, FFT sepanjang axis=1)")
    print("=" * 72)

    for n in sizes:
        if n < L_FRAME:
            print(f"\n--- N = {n:,} dilewati (lebih kecil dari satu frame {L_FRAME}) ---")
            continue
        x = signals.load_stream(n, data_dir)
        xb = ke_frame(x)
        del x
        print(f"\n--- N = {n:,}  ->  batch {xb.shape} ---")

        ref, warm, waktu = ukur(lambda: stft_seq(xb), runs)
        print(f"  seq  numpy.fft batch  : {ringkas(waktu)}")
        for i, w in enumerate(waktu):
            csv.catat(run_id=i, kernel="stft", impl="seq_numpy", n=n, p=1,
                      threads_numba="", waktu_s=w, warmup_s=warm if i == 0 else "",
                      rel_err=0.0, lolos_kebenaran=True, ambang=cc.AMBANG,
                      thread_lock=LABEL_KUNCI,
                      catatan=f"T1 absolut; batch={xb.shape[0]}x{xb.shape[1]}", **meta)

        for p_ in ps:
            warmup_stft_cpu(xb[: min(8, xb.shape[0])], p_)
            hasil, warm, waktu = ukur(lambda: stft_cpu(xb, p_), runs)
            r = cc.check(ref, hasil, label=f"stft N={n} p={p_}")
            tag = "T1 relatif" if p_ == 1 else ""
            print(f"  cpu  scipy workers={p_:<2}: {ringkas(waktu)}  "
                  f"rel_err {r['rel_err']:.2e} {'LOLOS' if r['lolos'] else 'GAGAL'}")
            for i, w in enumerate(waktu):
                csv.catat(run_id=i, kernel="stft", impl="cpu_scipy", n=n, p=p_,
                          threads_numba="", waktu_s=w, warmup_s=warm if i == 0 else "",
                          rel_err=r["rel_err"], lolos_kebenaran=r["lolos"],
                          ambang=r["ambang"], thread_lock=LABEL_KUNCI,
                          catatan=tag, **meta)
        del xb


def main():
    ap = argparse.ArgumentParser(description="Benchmark CPU Topik A")
    ap.add_argument("--kernel", choices=["fft", "stft", "corr", "all"], default="all")
    ap.add_argument("--runs", type=int, default=5, help="minimal 5 (TOR)")
    ap.add_argument("--sizes", type=lambda s: [int(x) for x in s.split(",")],
                    default=UKURAN_DEFAULT)
    ap.add_argument("--p", type=lambda s: [int(x) for x in s.split(",")], default=P_DEFAULT)
    ap.add_argument("--corr-sizes", type=lambda s: [int(x) for x in s.split(",")],
                    default=None, help="ukuran khusus korelasi (default: sama dengan --sizes)")
    ap.add_argument("--data-dir", type=Path, default=None)
    ap.add_argument("--tag", default="cpu", help="awalan nama file CSV")
    args = ap.parse_args()

    env = info_lingkungan()
    print("LINGKUNGAN")
    for k, v in env.items():
        print(f"  {k:14s}: {v}")
    print("\nVERIFIKASI PENGUNCIAN THREAD (threadpoolctl, bukan env var):")
    for d in verify_locked():
        print(f"  {d}")

    ds = signals.describe_dataset(args.data_dir)
    print(f"\nDATASET: seed {ds['seed']}, skrip v{ds['script_version']}, "
          f"dibekukan {ds['dibuat_utc']}")

    meta = {"data_seed": ds["seed"], "data_script_version": ds["script_version"],
            "template_seed": 20261221}

    with PencatatCSV(args.tag, env) as csv:
        if args.kernel in ("fft", "all"):
            jalankan_fft(csv, args.sizes, args.p, args.runs, args.data_dir, meta)
        if args.kernel in ("stft", "all"):
            jalankan_stft(csv, args.sizes, args.p, args.runs, args.data_dir, meta)
        if args.kernel in ("corr", "all"):
            jalankan_korelasi(csv, args.corr_sizes or args.sizes, args.p,
                              args.runs, args.data_dir, meta)


if __name__ == "__main__":
    main()
