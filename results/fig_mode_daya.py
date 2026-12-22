"""Gambar perbandingan mode daya (Bab III-F paper).

Membaca CSV mentah langsung dari repositori:
  results/arsip_energy_saver/cpu_*.csv   (energy saver aktif, pembanding)
  results/raw/cpu_*.csv                  (Best performance, data utama)
dan menulis results/figures/fig_mode_daya.png.

Pemakaian: python results/fig_mode_daya.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]


def median_cpu(folder):
    f = sorted((AKAR / folder).glob("cpu_*.csv"))
    if not f:
        raise SystemExit(f"[GAGAL] tidak ada cpu_*.csv di {folder}")
    d = pd.concat(pd.read_csv(x) for x in f)
    return d.groupby(["kernel", "impl", "n", "p"])["waktu_s"].median()


def T(m, impl, n, p=1):
    return float(m[("corr", impl, n, p)])


hemat, utama = median_cpu("results/arsip_energy_saver"), median_cpu("results/raw")
P = [1, 2, 4, 8]
fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0), dpi=200)
gaya = {"Energy saver": ("tab:orange", hemat), "Best performance": ("tab:blue", utama)}
for lab, (col, m) in gaya.items():
    ax[0].plot(P, [T(m, "cpu_numba", 10**7, p) * 1e3 for p in P], "o-", color=col, label=f"Numba prange ({lab})")
    ax[0].axhline(T(m, "seq_fft", 10**7) * 1e3, color=col, ls="--", lw=1, label=f"FFT sekuensial ({lab})")
    for n, mk in ((10**5, "s"), (10**7, "o")):
        ax[1].plot(P, [T(m, "seq_fft", n) / T(m, "cpu_numba", n, p) for p in P], marker=mk, color=col,
                   ls="-" if n == 10**7 else ":", label=f"{lab}, N=1e{len(str(n)) - 1}")
ax[1].axhline(1, color="black", lw=0.8)
ax[0].set_yscale("log"); ax[0].set_xlabel("Jumlah thread p"); ax[0].set_ylabel("Waktu (ms, median)")
ax[0].set_title("Korelasi, N = 1e7", fontsize=9)
ax[1].set_xlabel("Jumlah thread p"); ax[1].set_ylabel("S_abs (vs FFT sekuensial)")
ax[1].set_title("Speedup absolut korelasi", fontsize=9)
for x in ax:
    x.set_xticks(P); x.grid(alpha=0.3); x.legend(fontsize=6)
fig.tight_layout()
out = AKAR / "results" / "figures" / "fig_mode_daya.png"
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out)
print(f"[FIG] {out}")
