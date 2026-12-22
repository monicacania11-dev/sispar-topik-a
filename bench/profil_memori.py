"""Profil memori puncak setiap kernel CPU (FFT, STFT, matched filter).

Setiap skenario (kernel x implementasi x N x p) dijalankan di PROSES BARU,
supaya angka puncak tidak tercampur dengan skenario sebelumnya. Di dalam proses
itu, data masukan dimuat lebih dulu, lalu dicatat memori dasar (RSS), kemudian
kernel dipanaskan dengan masukan kecil (memicu JIT Numba tanpa memesan memori seukuran N),
lalu dijalankan tiga kali pada ukuran N selama dipantau.

Memori diukur dari sistem operasi lewat psutil (RSS proses), bukan dari
tracemalloc, sehingga alokasi di dalam pustaka C/C++ (pocketfft, Numba) ikut
terhitung. Sebuah thread memantau RSS terus-menerus selama kernel dijalankan
3 kali. Yang dilaporkan adalah TAMBAHAN memori: RSS tertinggi selama run
dikurangi RSS sesudah data dimuat dan pemanasan kecil, serta rasionya terhadap
ukuran masukan (N x 8 byte untuk complex64).

Pemakaian (dari akar repositori, .venv aktif):
    python bench/profil_memori.py
Hasil: results/memori/profil_memori_<waktu>.csv
"""
from __future__ import annotations

import csv
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
OUT = AKAR / "results" / "memori"
UKURAN = [10_000, 100_000, 1_000_000, 10_000_000]

SKENARIO = [  # (kernel, impl, p)
    ("fft", "seq_numpy", 1), ("fft", "cpu_scipy", 1), ("fft", "cpu_scipy", 8),
    ("stft", "seq_numpy", 1), ("stft", "cpu_scipy", 1), ("stft", "cpu_scipy", 8),
    ("corr", "seq_direct", 1), ("corr", "seq_fft", 1),
    ("corr", "cpu_numba", 1), ("corr", "cpu_numba", 8),
]

ANAK = r"""
import json, sys, os, threading, time, gc
sys.path.insert(0, sys.argv[5])
from src.env_lock import cap_numba_threads, lock_threads
lock_threads(1); cap_numba_threads(8)
import numpy as np, psutil
from src.signals import load_stream, matched_filter_template
from src.kernels_seq import fft_seq, korelasi_direct, korelasi_fft, ke_frame, stft_seq
from src.kernels_cpu import fft_cpu, stft_cpu, korelasi_cpu

kernel, impl, n, p = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
proc = psutil.Process()
h = matched_filter_template()
def siapkan(m):
    v = np.ascontiguousarray(load_stream(m))
    return np.ascontiguousarray(ke_frame(v)) if kernel == "stft" else v
def kernel_untuk(v):
    return {
        ("fft", "seq_numpy"): lambda: fft_seq(v),
        ("fft", "cpu_scipy"): lambda: fft_cpu(v, p),
        ("stft", "seq_numpy"): lambda: stft_seq(v),
        ("stft", "cpu_scipy"): lambda: stft_cpu(v, p),
        ("corr", "seq_direct"): lambda: korelasi_direct(v, h),
        ("corr", "seq_fft"): lambda: korelasi_fft(v, h),
        ("corr", "cpu_numba"): lambda: korelasi_cpu(v, h, p),
    }[(kernel, impl)]
# Pemanasan dengan masukan KECIL: memicu kompilasi JIT Numba dan inisialisasi pustaka,
# tetapi tidak memesan memori seukuran N, supaya alokasi run terukur benar-benar baru.
y = kernel_untuk(siapkan(4096))(); del y
x = siapkan(n)
f = kernel_untuk(x)
gc.collect()
dasar = proc.memory_info().rss      # RSS sesudah data dimuat dan pemanasan kecil
puncak = [dasar]; jalan = [True]; sampel = [0]
def pantau():
    while jalan[0]:
        r = proc.memory_info().rss
        if r > puncak[0]:
            puncak[0] = r
        sampel[0] += 1
t = threading.Thread(target=pantau, daemon=True); t.start()
time.sleep(0.01)
t0 = time.perf_counter()
for _ in range(3):
    y = f(); del y
durasi = (time.perf_counter() - t0) / 3
time.sleep(0.01); jalan[0] = False; t.join()
print(json.dumps({"rss_dasar": dasar, "puncak": puncak[0], "sampel": sampel[0], "durasi_s": durasi,
                  "masukan_byte": int(x.nbytes)}))
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    f_out = OUT / f"profil_memori_{stamp}.csv"
    baris = []
    print(f"{'kernel':<5} {'impl':<11} {'p':>2} {'N':>10} {'masukan MB':>11} {'tambahan MB':>12} {'x masukan':>10}")
    for kernel, impl, p in SKENARIO:
        for n in UKURAN:
            r = subprocess.run([sys.executable, "-c", ANAK, kernel, impl, str(n), str(p), str(AKAR)],
                               capture_output=True, text=True, cwd=AKAR)
            if r.returncode != 0:
                sys.exit(f"[GAGAL] {kernel}/{impl}/N={n}/p={p}:\n{r.stderr[-2000:]}")
            d = json.loads(r.stdout.strip().splitlines()[-1])
            tambahan = max(d["puncak"] - d["rss_dasar"], 0)
            mb_in = d["masukan_byte"] / 2**20
            print(f"{kernel:<5} {impl:<11} {p:>2} {n:>10,} {mb_in:11.2f} {tambahan / 2**20:12.2f} "
                  f"{tambahan / d['masukan_byte']:10.2f}")
            baris.append({"waktu_utc": stamp, "kernel": kernel, "impl": impl, "p": p, "n": n,
                          "masukan_byte": d["masukan_byte"],
                          "rss_dasar_byte": d["rss_dasar"], "puncak_byte": d["puncak"],
                          "sampel_rss": d["sampel"], "durasi_run_s": d["durasi_s"],
                          "tambahan_byte": tambahan, "tambahan_per_masukan": tambahan / d["masukan_byte"],
                          "os": platform.platform(), "python": platform.python_version()})
    with open(f_out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(baris[0])); w.writeheader(); w.writerows(baris)
    print(f"\n[CSV] {f_out}")
    print("Catatan: 'tambahan' = RSS tertinggi yang terpantau selama 3 run dikurangi RSS sesudah data\n"
          "dimuat dan pemanasan. Run yang sangat singkat (N kecil) bisa lebih cepat dari interval pantau,\n"
          "sehingga angkanya batas bawah; lihat kolom sampel_rss dan durasi_run_s di CSV.")


if __name__ == "__main__":
    main()
