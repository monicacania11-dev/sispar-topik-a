"""
Uji perangkap OMP_NUM_THREADS untuk scipy.fft(workers=p), DI MESIN KALIAN.

Paper menyebut bahwa mengunci OMP_NUM_THREADS=1 dapat mematikan paralelisme
scipy.fft(workers=p). Klaim itu harus didukung data dari mesin kalian sendiri,
jadi skrip ini mengukurnya di bawah empat konfigurasi variabel lingkungan:

  tanpa_kunci : tidak ada variabel thread yang diset
  blas_saja   : OPENBLAS/MKL/BLIS = 1   (konfigurasi yang dipakai proyek)
  omp_saja    : OMP_NUM_THREADS = 1
  semua       : BLAS + OMP = 1          (bacaan harfiah TOR Bagian 4 butir 3)

Setiap konfigurasi dijalankan di subprocess baru, karena variabel thread hanya
berpengaruh bila diset SEBELUM numpy/scipy diimpor.

Diukur: S(p) = T(workers=1) / T(workers=p) dan rasio cpu/wall untuk
FFT 1-D tunggal dan FFT ter-batch. cpu/wall mendekati 1 berarti hanya satu
core yang benar-benar bekerja.

Pemakaian (dari folder proyek, .venv aktif):
    python bench/uji_omp.py
Hasil: results/omp/uji_omp_<waktu>.csv  (BUKAN di results/raw, supaya tidak
tercampur dengan data benchmark utama).
"""
from __future__ import annotations

import csv
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
OUT = AKAR / "results" / "omp"

BLAS = ["OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"]
SEMUA_VAR = BLAS + ["OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"]

KONFIG = {
    "tanpa_kunci": {},
    "blas_saja": {v: "1" for v in BLAS},
    "omp_saja": {"OMP_NUM_THREADS": "1"},
    "semua": {v: "1" for v in BLAS + ["OMP_NUM_THREADS"]},
}

ANAK = r"""
import json, sys, time
import numpy as np, scipy, scipy.fft as sf
ps = [int(a) for a in sys.argv[1].split(',')]
runs = int(sys.argv[2])
rng = np.random.default_rng(2026)
kasus = {
    'fft_1d':    (rng.standard_normal(1 << 22) + 1j*rng.standard_normal(1 << 22)).astype(np.complex64),
    'fft_batch': (rng.standard_normal((4096, 1024)) + 1j*rng.standard_normal((4096, 1024))).astype(np.complex64),
}
hasil = {'scipy': scipy.__version__, 'numpy': np.__version__, 'data': {}}
for nama, x in kasus.items():
    ax = -1
    for p in ps:
        sf.fft(x, axis=ax, workers=p)          # pemanasan
        walls, cpus = [], []
        for _ in range(runs):
            c0, w0 = time.process_time(), time.perf_counter()
            sf.fft(x, axis=ax, workers=p)
            walls.append(time.perf_counter() - w0)
            cpus.append(time.process_time() - c0)
        walls.sort(); cpus.sort()
        hasil['data'][f'{nama}|{p}'] = {'wall_median': walls[len(walls)//2],
                                        'cpu_median': cpus[len(cpus)//2]}
print(json.dumps(hasil))
"""


def jalankan(nama, env_tambah, ps, runs):
    env = {k: v for k, v in os.environ.items() if k not in SEMUA_VAR}
    env.update(env_tambah)
    r = subprocess.run([sys.executable, "-c", ANAK, ",".join(map(str, ps)), str(runs)],
                       env=env, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"[GAGAL] konfigurasi {nama}:\n{r.stderr}")
    return json.loads(r.stdout.strip().splitlines()[-1])


def main():
    runs = 7
    n_logis = os.cpu_count() or 1
    ps = [p for p in (1, 2, 4) if p <= n_logis] or [1]
    print(f"Mesin: {platform.platform()} | core logis: {n_logis} | p diuji: {ps} | {runs} run\n")

    OUT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    f_out = OUT / f"uji_omp_{stamp}.csv"
    baris = []

    print(f"{'konfigurasi':<12} {'kasus':<10} {'p':>2} {'wall ms':>9} {'cpu/wall':>9} {'S(p)':>6}")
    for nama, env in KONFIG.items():
        h = jalankan(nama, env, ps, runs)
        for kasus in ("fft_1d", "fft_batch"):
            t1 = h["data"][f"{kasus}|1"]["wall_median"]
            for p in ps:
                d = h["data"][f"{kasus}|{p}"]
                rasio = d["cpu_median"] / d["wall_median"] if d["wall_median"] else float("nan")
                S = t1 / d["wall_median"]
                print(f"{nama:<12} {kasus:<10} {p:>2} {d['wall_median']*1e3:9.2f} {rasio:9.2f} {S:6.2f}")
                baris.append({"waktu_utc": stamp, "konfigurasi": nama,
                              "env": ";".join(f"{k}={v}" for k, v in env.items()) or "-",
                              "kasus": kasus, "p": p, "wall_median_s": d["wall_median"],
                              "cpu_median_s": d["cpu_median"], "cpu_per_wall": rasio,
                              "S_p": S, "run": runs, "core_logis": n_logis,
                              "os": platform.platform(), "python": platform.python_version(),
                              "numpy": h["numpy"], "scipy": h["scipy"]})
        print()

    with open(f_out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(baris[0]))
        w.writeheader(); w.writerows(baris)

    def S_of(konf, kasus, p):
        for b in baris:
            if b["konfigurasi"] == konf and b["kasus"] == kasus and b["p"] == p:
                return b["S_p"]
    p_uji = ps[1] if len(ps) > 1 else 1
    print("KESIMPULAN (FFT ter-batch, p =", p_uji, ")")
    s_bebas, s_omp = S_of("tanpa_kunci", "fft_batch", p_uji), S_of("semua", "fft_batch", p_uji)
    print(f"  S tanpa kunci = {s_bebas:.2f} | S dengan OMP=1 = {s_omp:.2f}")
    if s_bebas < 1.2:
        print("  -> workers=p TIDAK scaling bahkan tanpa kunci apa pun di mesin ini.\n"
              "     Perangkap OMP tidak bisa dibuktikan di sini; jangan klaim di paper\n"
              "     sebagai hasil mesin ini.")
    elif s_omp < 1.2:
        print("  -> Perangkap OMP TERBUKTI di mesin ini: OMP_NUM_THREADS=1 mematikan workers=p.")
    else:
        print("  -> OMP_NUM_THREADS=1 TIDAK mematikan workers=p di mesin ini.")
    print(f"\n[CSV] {f_out}")


if __name__ == "__main__":
    main()
