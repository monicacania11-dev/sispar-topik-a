"""Diagnostik mesin: jalankan INI DULU sebelum eksperimen apa pun.

    python bench/cek_mesin.py

Menjawab tiga pertanyaan yang menentukan validitas seluruh eksperimen:
  1. Berapa core fisik vs logis yang benar-benar tersedia?
  2. Apakah penguncian thread BLAS berhasil?
  3. Apakah paralelisme benar-benar aktif (cpu_time / wall_time)?
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.env_lock import cap_numba_threads, lock_threads, verify_locked   # noqa: E402
lock_threads(1)
cap_numba_threads(8)

import time                      # noqa: E402
import numpy as np               # noqa: E402
import psutil                    # noqa: E402

from bench.harness import info_lingkungan   # noqa: E402


def rasio(fn):
    """cpu_time / wall_time ~= jumlah core yang benar-benar bekerja."""
    fn()
    w, c = time.perf_counter(), time.process_time()
    fn()
    dw, dc = time.perf_counter() - w, time.process_time() - c
    return dw, dc, (dc / dw if dw > 0 else 0.0)


def main():
    env = info_lingkungan()
    print("=" * 68)
    print("  LINGKUNGAN")
    print("=" * 68)
    for k, v in env.items():
        print(f"  {k:14s}: {v}")

    fisik, logis = env["core_fisik"], env["core_logis"]
    print("\n" + "=" * 68)
    print("  REKOMENDASI SKENARIO p")
    print("=" * 68)
    if fisik:
        print(f"  Core fisik = {fisik}. p sampai {fisik} memakai core nyata.")
        for p in (1, 2, 4, 8):
            if p <= fisik:
                ket = "core fisik"
            elif logis and p <= logis:
                ket = "SMT/hyperthread -- p melebihi core fisik, laporkan di paper"
            else:
                ket = "OVERSUBSCRIBED -- sah, tapi WAJIB dilaporkan apa adanya"
            print(f"    p = {p}: {ket}")

    print("\n" + "=" * 68)
    print("  PENGUNCIAN THREAD BLAS (threadpoolctl, bukan env var)")
    print("=" * 68)
    for d in verify_locked():
        tanda = "OK " if d.get("num_threads") in (1, None) else "CEK"
        print(f"  [{tanda}] {d}")

    print("\n" + "=" * 68)
    print("  APAKAH PARALELISME BENAR-BENAR AKTIF?")
    print("=" * 68)

    from scipy.fft import fft as spfft
    nf, L = 2048, 8192
    xb = np.ones((nf, L), dtype=np.complex64)
    print(f"\n  scipy.fft ter-batch {xb.shape}, axis=1:")
    dasar = None
    for p in (1, 2, 4, 8):
        dw, dc, r = rasio(lambda: spfft(xb, axis=1, workers=p))
        if dasar is None:
            dasar = dw
        print(f"    workers={p}: wall {dw*1e3:7.1f} ms  cpu/wall {r:4.2f}  S(p) {dasar/dw:4.2f}")
    print("    -> Di Linux/WSL2, cpu/wall harus NAIK bersama workers. Kalau tetap 1,00,")
    print("       periksa OMP_NUM_THREADS=1 di lingkungan kamu (lihat src/env_lock.py).")
    print("       Di Windows, cpu/wall memang tidak naik: paket SciPy-nya dikompilasi")
    print("       tanpa multithreading FFT (paper Bab III-B).")

    print(f"\n  scipy.fft SATU FFT 1-D (N = {nf*L:,}):")
    x1 = np.ones(nf * L, dtype=np.complex64)
    dasar = None
    for p in (1, 2, 4, 8):
        dw, dc, r = rasio(lambda: spfft(x1, workers=p))
        if dasar is None:
            dasar = dw
        print(f"    workers={p}: wall {dw*1e3:7.1f} ms  cpu/wall {r:4.2f}  S(p) {dasar/dw:4.2f}")
    print("    -> Bandingkan S(p) di sini dengan kasus ter-batch di atas. Keduanya")
    print("       dapat diparalelkan, tetapi lewat mekanisme berbeda (di dalam satu")
    print("       transform vs antar-transform). Mana yang lebih baik di mesin kamu")
    print("       adalah HASIL EKSPERIMEN -- catat angkanya, jangan menebak.")

    from src.kernels_cpu import korelasi_cpu, warmup_korelasi_cpu
    from src.signals import matched_filter_template
    h = matched_filter_template()
    jit = warmup_korelasi_cpu(h, 1)
    print(f"\n  Numba prange (kompilasi JIT {jit:.2f} s, di luar pengukuran):")
    x = np.ones(2_000_000, dtype=np.complex64)
    dasar = None
    for p in (1, 2, 4, 8):
        dw, dc, r = rasio(lambda: korelasi_cpu(x, h, p))
        if dasar is None:
            dasar = dw
        print(f"    p={p}: wall {dw*1e3:7.1f} ms  cpu/wall {r:4.2f}  S(p) {dasar/dw:4.2f}")
    print("    -> cpu/wall harus mendekati p sampai batas core fisik.")

    print("\n" + "=" * 68)
    print("  Mode daya: pastikan charger terpasang dan profil 'performance'")
    print("  aktif sebelum run resmi. Catat frekuensi CPU selama run.")
    print("=" * 68)


if __name__ == "__main__":
    main()
