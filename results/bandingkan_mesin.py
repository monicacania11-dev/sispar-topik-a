"""Bandingkan hasil CPU laptop utama dengan laptop lain (dan WSL2).

    python results/bandingkan_mesin.py

Masukan : results/raw/cpu_*.csv                     (laptop utama)
          results/antar_mesin/<mesin>/cpu_*.csv     (berkas terbaru per mesin)
          results/raw/gpu_colab_*.csv               (GPU, untuk titik impas)
Keluaran: results/tables/mesin_scaling.csv, mesin_breakeven.csv
          results/figures/fig_antar_mesin.png
Data antar-mesin tidak pernah digabung; setiap mesin diagregasi sendiri.
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
import pandas as pd                       # noqa: E402

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "results"))
from make_figures import FIG, JUDUL_KERNEL, RAW, TAB, agregat, gaya, tabel_scaling  # noqa: E402

SPEK = {"fft": ("cpu_scipy", ["seq_numpy"]),
        "stft": ("cpu_scipy", ["seq_numpy"]),
        "corr": ("cpu_numba", ["seq_direct", "seq_fft"])}


def baca(files) -> pd.DataFrame:
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    gagal = df["lolos_kebenaran"].astype(str).str.lower() != "true"
    if gagal.any():
        sys.exit(f"[GAGAL] {int(gagal.sum())} run tidak lolos kebenaran di {[f.name for f in files]}")
    return df


def main():
    utama = sorted(RAW.glob("cpu_*.csv"))
    if len(utama) != 1:
        sys.exit(f"[GAGAL] results/raw harus berisi tepat satu cpu_*.csv (ada {len(utama)}). "
                 "CSV laptop lain disimpan di results/antar_mesin/.")
    sumber = {"laptop1_windows": utama[0]}
    for d in sorted((REPO / "results" / "antar_mesin").glob("*/")):
        f = sorted(d.glob("cpu_*.csv"))
        if f:
            sumber[d.name] = f[-1]
    if len(sumber) < 2:
        sys.exit("[GAGAL] Belum ada data laptop lain di results/antar_mesin/. "
                 "Jalankan bench/run_mesin.py di laptop itu dulu.")

    gpu_f = sorted(RAW.glob("gpu_colab_*.csv"))
    gpu = agregat(baca(gpu_f)).query("impl == 'gpu_total'").set_index(["kernel", "n"])["median"] \
        if gpu_f else pd.Series(dtype=float)

    scal, be = [], []
    print("MESIN")
    for m, f in sumber.items():
        df = baca([f])
        r = df.iloc[0]
        print(f"  {m}: {r['core_fisik']} core fisik / {r['core_logis']} logis, {r['ram_gb']} GB, "
              f"{r['os']}, {len(df)} run ({f.name})")
        agg = agregat(df)
        for k, (par, abs_) in SPEK.items():
            t = tabel_scaling(agg, k, par, abs_)
            if len(t):
                scal.append(t.assign(mesin=m, core_fisik=r["core_fisik"]))
        for (k, n), g in agg.groupby(["kernel", "n"]):
            b = g.loc[g["median"].idxmin()]
            tg = gpu.get((k, n))
            be.append({"mesin": m, "kernel": k, "n": int(n),
                       "cpu_terbaik": f"{b['impl']} (p={int(b['p'])})", "cpu_ms": b["median"] * 1e3,
                       "gpu_total_ms": tg * 1e3 if tg else None,
                       "rasio_cpu_per_gpu": b["median"] / tg if tg else None})
    scal, be = pd.concat(scal, ignore_index=True), pd.DataFrame(be)
    scal = scal[["mesin", "core_fisik"] + [c for c in scal if c not in ("mesin", "core_fisik")]]
    TAB.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
    scal.to_csv(TAB / "mesin_scaling.csv", index=False)
    be.to_csv(TAB / "mesin_breakeven.csv", index=False)

    n_maks = int(scal["n"].max())
    print("\nSPEEDUP RELATIF S(p)")
    print(scal.pivot_table(index=["kernel", "n", "p"], columns="mesin", values="S_relatif")
          .query("p > 1").round(2).to_string())
    print("\nS ABSOLUT KORELASI (H3: < 1 berarti ganti algoritma lebih baik daripada menambah thread)")
    print(scal.query("kernel == 'corr' and p > 1").pivot_table(
        index=["n", "p"], columns="mesin", values="S_absolut").round(2).to_string())
    if gpu_f:
        print("\nRASIO CPU TERBAIK / GPU TOTAL (H1: > 1 berarti GPU lebih cepat)")
        print(be.pivot_table(index=["kernel", "n"], columns="mesin",
                             values="rasio_cpu_per_gpu").round(2).to_string())

    fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.7), dpi=200, sharey=True)
    for ax, k in zip(axs, SPEK):
        d = scal[(scal["kernel"] == k) & (scal["n"] == n_maks)]
        ps = sorted(d["p"].unique())
        ax.plot(ps, ps, color="0.6", lw=0.8, label="ideal")
        for i, m in enumerate(sumber):
            s = d[d["mesin"] == m].sort_values("p")
            ax.plot(s["p"], s["S_relatif"], marker="os^D"[i % 4], ms=3.5, lw=1.2,
                    ls=["-", "--", "-.", ":"][i % 4], label=m.replace("_", " "))
        ax.set_xticks(ps)
        gaya(ax, "Jumlah thread p", "S(p)" if k == "fft" else "", JUDUL_KERNEL[k])
        if k != "fft":
            ax.get_legend().remove()
    fig.tight_layout()
    fig.savefig(FIG / "fig_antar_mesin.png"); plt.close(fig)
    print(f"\n[TAB] mesin_scaling.csv, mesin_breakeven.csv\n[FIG] fig_antar_mesin.png (N = {n_maks:,})")


if __name__ == "__main__":
    main()
