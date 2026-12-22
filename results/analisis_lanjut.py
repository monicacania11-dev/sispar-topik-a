"""
Analisis lanjutan untuk Bab III dan IV paper.

Membaca tabel yang sudah dibuat make_figures.py (jalankan itu dulu):
    results/tables/agregat_waktu.csv
    results/tables/scaling_semua.csv
lalu menghitung, dengan presisi penuh (bukan dari tabel cetak yang dibulatkan):

  1. Break-even CPU vs GPU per kernel dan N
       CPU terbaik = median tercepat di antara SEMUA implementasi CPU
                     (sekuensial maupun paralel, semua p) untuk kernel itu.
       GPU         = gpu_total (H2D + kernel + D2H, ujung ke ujung).
  2. Anatomi biaya GPU: porsi H2D, kernel, D2H terhadap gpu_total.
  3. Ekstrapolasi Karp-Flatt untuk korelasi (uji H3):
       S(inf) = 1/e  (batas Amdahl bila e tetap)
       p*     = jumlah thread agar direct-paralel menyamai T1 absolut,
                dari model Amdahl S(p) = 1 / (e + (1-e)/p).
  4. Catatan presisi: numpy.fft selalu menghitung dalam complex128,
     scipy.fft dan cuFFT mempertahankan complex64.

Hasil ditulis ke results/tables/analisis_lanjut_*.csv dan dicetak.

Pemakaian:
    python results/analisis_lanjut.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

TAB = Path(__file__).resolve().parent / "tables"


def baca():
    f_agg, f_sc = TAB / "agregat_waktu.csv", TAB / "scaling_semua.csv"
    for f in (f_agg, f_sc):
        if not f.exists():
            sys.exit(f"[GAGAL] {f} belum ada. Jalankan dulu: python results/make_figures.py")
    return pd.read_csv(f_agg), pd.read_csv(f_sc)


def breakeven(agg: pd.DataFrame) -> pd.DataFrame:
    cpu = agg[~agg["impl"].str.startswith("gpu")]
    gpu = agg[agg["impl"] == "gpu_total"]
    rows = []
    for (k, n), g in gpu.groupby(["kernel", "n"]):
        c = cpu[(cpu["kernel"] == k) & (cpu["n"] == n)]
        if c.empty:
            continue
        best = c.loc[c["median"].idxmin()]
        t_cpu, t_gpu = float(best["median"]), float(g["median"].iloc[0])
        rows.append({
            "kernel": k, "n": int(n),
            "cpu_terbaik_impl": f"{best['impl']} (p={int(best['p'])})",
            "cpu_terbaik_ms": t_cpu * 1e3,
            "cpu_std_ms": float(best["std"]) * 1e3,
            "gpu_total_ms": t_gpu * 1e3,
            "gpu_std_ms": float(g["std"].iloc[0]) * 1e3,
            "rasio_cpu_per_gpu": t_cpu / t_gpu,
            "pemenang": "GPU" if t_gpu < t_cpu else "CPU",
        })
    return pd.DataFrame(rows).sort_values(["kernel", "n"])


def anatomi_gpu(agg: pd.DataFrame) -> pd.DataFrame:
    rows = []
    g = agg[agg["impl"].str.startswith("gpu")]
    for (k, n), s in g.groupby(["kernel", "n"]):
        m = dict(zip(s["impl"], s["median"]))
        tot = m.get("gpu_total")
        if not tot:
            continue
        r = {"kernel": k, "n": int(n), "gpu_total_ms": tot * 1e3}
        for komp in ("gpu_h2d", "gpu_kernel", "gpu_d2h"):
            if komp in m:
                r[f"{komp}_ms"] = m[komp] * 1e3
                r[f"{komp}_persen"] = 100 * m[komp] / tot
        if "gpu_h2d" in m and "gpu_d2h" in m:
            r["transfer_persen"] = 100 * (m["gpu_h2d"] + m["gpu_d2h"]) / tot
        # komponen diukur terpisah, jadi jumlahnya bisa berbeda dari total
        komp_ada = [m[c] for c in ("gpu_h2d", "gpu_kernel", "gpu_d2h") if c in m]
        r["jumlah_komponen_per_total"] = sum(komp_ada) / tot if komp_ada else np.nan
        rows.append(r)
    return pd.DataFrame(rows).sort_values(["kernel", "n"])


def ekstrapolasi_corr(sc: pd.DataFrame) -> pd.DataFrame:
    rows = []
    s = sc[sc["kernel"] == "corr"]
    for n, g in s.groupby("n"):
        g = g.sort_values("p")
        p_max = int(g["p"].max())
        r_max = g[g["p"] == p_max].iloc[0]
        r_1 = g[g["p"] == 1].iloc[0]
        e = float(r_max["karp_flatt"])
        # kecepatan relatif yang dibutuhkan agar S_absolut = 1
        s_butuh = float(r_1["T_p_median_s"]) / float(r_1["T1_absolut_s"])
        s_inf = 1.0 / e if e > 0 else np.inf
        penyebut = 1.0 / s_butuh - e
        p_bintang = (1.0 - e) / penyebut if penyebut > 0 else np.inf
        rows.append({
            "n": int(n), "p_max_diukur": p_max,
            "e_pada_p_max": e,
            "S_relatif_p_max": float(r_max["S_relatif"]),
            "S_absolut_p_max": float(r_max["S_absolut"]),
            "S_inf_amdahl": s_inf,
            "S_relatif_dibutuhkan": s_butuh,
            "p_bintang_amdahl": p_bintang,
            "e_sepanjang_p": ", ".join(f"p{int(a)}={b:.3f}" for a, b in
                                       zip(g["p"], g["karp_flatt"]) if a > 1),
        })
    return pd.DataFrame(rows)


def catatan_presisi(agg: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for k in ("fft", "stft"):
        a = agg[(agg["kernel"] == k) & (agg["impl"] == "seq_numpy")]
        b = agg[(agg["kernel"] == k) & (agg["impl"] == "cpu_scipy") & (agg["p"] == 1)]
        for n in sorted(set(a["n"]) & set(b["n"])):
            ta = float(a[a["n"] == n]["median"].iloc[0])
            tb = float(b[b["n"] == n]["median"].iloc[0])
            rows.append({"kernel": k, "n": int(n),
                         "numpy_seq_ms (complex128)": ta * 1e3,
                         "scipy_p1_ms (complex64)": tb * 1e3,
                         "numpy_per_scipy": ta / tb})
    return pd.DataFrame(rows)


def main():
    agg, sc = baca()
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 30)
    hasil = {
        "breakeven": breakeven(agg),
        "anatomi_gpu": anatomi_gpu(agg),
        "ekstrapolasi_corr": ekstrapolasi_corr(sc),
        "presisi_fft": catatan_presisi(agg),
    }
    judul = {
        "breakeven": "1. BREAK-EVEN CPU TERBAIK vs GPU TOTAL (median, ms)",
        "anatomi_gpu": "2. ANATOMI BIAYA GPU (porsi terhadap gpu_total)",
        "ekstrapolasi_corr": "3. EKSTRAPOLASI KARP-FLATT KORELASI (uji H3)",
        "presisi_fft": "4. numpy.fft (complex128) vs scipy.fft p=1 (complex64)",
    }
    for nama, df in hasil.items():
        print("\n" + "=" * 78 + f"\n{judul[nama]}\n" + "=" * 78)
        if df.empty:
            print("(tidak ada data -- butuh CSV CPU dan GPU di results/raw)")
            continue
        print(df.to_string(index=False, float_format=lambda v: f"{v:.4g}"))
        df.to_csv(TAB / f"analisis_lanjut_{nama}.csv", index=False)
    print(f"\n[TAB] -> {TAB}/analisis_lanjut_*.csv")


if __name__ == "__main__":
    main()
