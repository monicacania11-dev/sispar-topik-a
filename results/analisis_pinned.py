"""Ringkasan uji memori pinned vs pageable (Bab III-I paper).

Membaca results/pinned/gpu_pinned_v2_*.csv (uji kedua, notebooks/uji_pinned_v2.py) dan
results/tables/analisis_lanjut_breakeven.csv (CPU tercepat), lalu menulis:
  results/tables/pinned_v2_ringkas.csv  median, kuartil, min, maks, dan rasio CPU/GPU per skenario
  results/figures/fig_pinned.png        rasio CPU tercepat / GPU ujung-ke-ujung per kernel

Pemakaian: python results/analisis_pinned.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
f = sorted((AKAR / "results" / "pinned").glob("gpu_pinned_v2_*.csv"))
if len(f) != 1:
    raise SystemExit(f"[GAGAL] harus ada tepat satu gpu_pinned_v2_*.csv (ditemukan {len(f)})")
d = pd.read_csv(f[0])
if (d.lolos_kebenaran.dropna().astype(str) != "True").any():
    raise SystemExit("[GAGAL] ada run yang tidak lolos kriteria kebenaran")
be = pd.read_csv(AKAR / "results" / "tables" / "analisis_lanjut_breakeven.csv").set_index(["kernel", "n"])

g = d.assign(ms=d.waktu_s * 1e3).groupby(["kernel", "impl", "n"]).ms
r = pd.DataFrame({"median_ms": g.median(), "q1_ms": g.quantile(.25), "q3_ms": g.quantile(.75),
                  "min_ms": g.min(), "maks_ms": g.max(), "jumlah_run": g.size()}).reset_index()
total = r.impl.str.startswith("total")
r.loc[total, "cpu_tercepat_ms"] = [be.loc[(k, n)].cpu_terbaik_ms for k, n in zip(r[total].kernel, r[total].n)]
r["rasio_cpu_per_gpu"] = r.cpu_tercepat_ms / r.median_ms
out_t = AKAR / "results" / "tables" / "pinned_v2_ringkas.csv"
r.to_csv(out_t, index=False)

fig, ax = plt.subplots(3, 1, figsize=(5.2, 5.6), dpi=200, sharex=True)
gaya = [("total_pageable", "o-", "tab:blue", "Pageable"), ("total_pinned_salin", "^--", "tab:green", "Pinned + salin"),
        ("total_pinned", "s-", "tab:orange", "Pinned")]
for a, (k, judul) in zip(ax, [("fft", "FFT 1-D"), ("stft", "STFT ter-batch"), ("corr", "Matched filter")]):
    for impl, gy, w, lbl in gaya:
        t = r[(r.kernel == k) & (r.impl == impl)].sort_values("n")
        a.plot(t.n, t.rasio_cpu_per_gpu, gy, color=w, ms=5, lw=1.5, label=lbl)
    a.axhline(1, color="black", lw=0.9, ls=":")
    a.set_xscale("log"); a.set_yscale("log"); a.grid(alpha=0.3); a.set_title(judul, fontsize=10)
    a.set_yticks([0.1, 0.2, 0.5, 1, 2, 5, 10] if k != "corr" else [1, 1.5, 2, 3])
    a.get_yaxis().set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    a.minorticks_off()
ax[1].set_ylabel("Rasio waktu CPU tercepat / GPU (di atas 1: GPU lebih cepat)")
ax[0].legend(fontsize=9); ax[2].set_xlabel("Jumlah sampel N")
fig.tight_layout()
out_f = AKAR / "results" / "figures" / "fig_pinned.png"
fig.savefig(out_f)
print("tulis:", out_t.relative_to(AKAR), "dan", out_f.relative_to(AKAR))
