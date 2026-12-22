"""Agregasi CSV mentah -> tabel metrik + seluruh grafik paper.

Satu perintah (TOR Bagian 9: "Grafik dibuat ulang dari CSV dengan satu skrip"):
    python results/make_figures.py

Tidak ada angka yang ditulis tangan: semuanya dihitung dari results/raw/*.csv.
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
import numpy as np                        # noqa: E402
import pandas as pd                       # noqa: E402

REPO = Path(__file__).resolve().parent.parent
RAW = REPO / "results" / "raw"
FIG = REPO / "results" / "figures"
TAB = REPO / "results" / "tables"

LABEL = {
    "seq_numpy":  "Sekuensial (numpy.fft, 1 thread)",
    "cpu_scipy":  "CPU paralel (scipy.fft, workers=p)",
    "seq_direct": "Sekuensial direct O(N*M)",
    "seq_fft":    "Sekuensial FFT O(N log N)",
    "cpu_numba":  "CPU paralel (Numba prange, p thread)",
    "gpu_total":  "GPU total (kernel + transfer)",
    "gpu_kernel": "GPU kernel saja",
    "gpu_h2d":    "Transfer H2D",
    "gpu_d2h":    "Transfer D2H",
}
JUDUL_KERNEL = {
    "fft":  "FFT 1-D tunggal",
    "stft": f"FFT ter-batch / STFT",
    "corr": "Matched filter",
}


# ----------------------------------------------------------------- pemuatan
def muat() -> pd.DataFrame:
    files = sorted(RAW.glob("*.csv"))
    if not files:
        sys.exit(f"[GAGAL] Tidak ada CSV di {RAW}. Jalankan bench/bench_cpu.py dulu.")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df["n"] = pd.to_numeric(df["n"], errors="coerce")
    df["p"] = pd.to_numeric(df["p"], errors="coerce")
    df["waktu_s"] = pd.to_numeric(df["waktu_s"], errors="coerce")
    df = df.dropna(subset=["n", "p", "waktu_s"])
    print(f"[DATA] {len(files)} file, {len(df)} run mentah, "
          f"kernel: {sorted(df['kernel'].unique())}")
    gagal = df[df["lolos_kebenaran"].astype(str).str.lower() == "false"]
    if len(gagal):
        print(f"[PERINGATAN] {len(gagal)} run GAGAL kriteria kebenaran -- "
              "angka ini tidak boleh dipakai di paper:")
        print(gagal[["kernel", "impl", "n", "p", "rel_err"]].to_string(index=False))
    return df


def agregat(df: pd.DataFrame) -> pd.DataFrame:
    """Median, mean, std, jumlah run per skenario (TOR Bagian 4 butir 5)."""
    g = (df.groupby(["kernel", "impl", "n", "p"])["waktu_s"]
           .agg(median="median", mean="mean",
                std=lambda s: s.std(ddof=1) if len(s) > 1 else 0.0,
                n_run="count")
           .reset_index())
    err = (df.groupby(["kernel", "impl", "n", "p"])["rel_err"]
             .max().reset_index().rename(columns={"rel_err": "rel_err_maks"}))
    return g.merge(err, on=["kernel", "impl", "n", "p"])


# ------------------------------------------------------- metrik skalabilitas
def karp_flatt(S: float, p: int) -> float:
    """e = (1/S - 1/p) / (1 - 1/p). Tidak terdefinisi untuk p = 1."""
    if p <= 1 or S <= 0:
        return np.nan
    return (1.0 / S - 1.0 / p) / (1.0 - 1.0 / p)


def amdahl(p, e):
    """S_Amdahl(p) dengan fraksi serial e. Pembanding untuk Karp-Flatt."""
    return 1.0 / (e + (1.0 - e) / p)


def tabel_scaling(agg: pd.DataFrame, kernel: str, impl_par: str,
                  impl_abs: list[str]) -> pd.DataFrame:
    """Hitung S(p), E(p), Karp-Flatt untuk baseline absolut DAN relatif."""
    rows = []
    sub = agg[(agg["kernel"] == kernel) & (agg["impl"] == impl_par)]
    for n in sorted(sub["n"].unique()):
        s_n = sub[sub["n"] == n].sort_values("p")
        rel = s_n[s_n["p"] == 1]["median"]
        t1_rel = float(rel.iloc[0]) if len(rel) else np.nan

        # T1 absolut = kode sekuensial murni TERCEPAT di antara kandidat
        kand = agg[(agg["kernel"] == kernel) & (agg["impl"].isin(impl_abs)) &
                   (agg["n"] == n)]
        if len(kand):
            best = kand.loc[kand["median"].idxmin()]
            t1_abs, impl_abs_terpilih = float(best["median"]), str(best["impl"])
        else:
            t1_abs, impl_abs_terpilih = np.nan, ""

        for _, r in s_n.iterrows():
            p, tp = int(r["p"]), float(r["median"])
            S_rel = t1_rel / tp if tp > 0 else np.nan
            S_abs = t1_abs / tp if tp > 0 else np.nan
            rows.append({
                "kernel": kernel, "n": int(n), "p": p,
                "T_p_median_s": tp, "std_s": float(r["std"]), "n_run": int(r["n_run"]),
                "T1_relatif_s": t1_rel, "S_relatif": S_rel,
                "E_relatif": S_rel / p if p else np.nan,
                "karp_flatt": karp_flatt(S_rel, p),
                "T1_absolut_s": t1_abs, "impl_T1_absolut": impl_abs_terpilih,
                "S_absolut": S_abs, "E_absolut": S_abs / p if p else np.nan,
                "rel_err_maks": float(r["rel_err_maks"]),
            })
    return pd.DataFrame(rows)


# ------------------------------------------------------------------- grafik
def gaya(ax, xlabel, ylabel, judul):
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); ax.set_title(judul, fontsize=10)
    ax.grid(True, which="both", alpha=0.3, linewidth=0.5)
    ax.legend(fontsize=7, framealpha=0.9)


def fig_waktu_vs_ukuran(agg: pd.DataFrame, kernel: str, p_sorot: int = 4):
    """Waktu vs ukuran (log-log) -- TOR Bagian 2, grafik wajib Topik A."""
    sub = agg[agg["kernel"] == kernel]
    if sub.empty:
        return
    fig, ax = plt.subplots(figsize=(5.0, 3.4), dpi=200)
    for impl in sorted(sub["impl"].unique()):
        d = sub[sub["impl"] == impl]
        if impl.startswith("seq") or impl.startswith("gpu"):
            d = d[d["p"] == d["p"].min()]
        else:
            if p_sorot not in set(d["p"]):
                continue
            d = d[d["p"] == p_sorot]
        d = d.sort_values("n")
        if d.empty:
            continue
        lab = LABEL.get(impl, impl)
        if impl.startswith("cpu"):
            lab += f" [p={p_sorot}]"
        ax.errorbar(d["n"], d["median"], yerr=d["std"], marker="o", ms=3.5,
                    lw=1.2, capsize=2, label=lab)
    ax.set_xscale("log"); ax.set_yscale("log")
    gaya(ax, "Jumlah sampel N", "Waktu eksekusi (s, median dari >=5 run)",
         f"{JUDUL_KERNEL.get(kernel, kernel)}: waktu vs ukuran")
    fig.tight_layout()
    out = FIG / f"fig_waktu_vs_N_{kernel}.png"
    fig.savefig(out); plt.close(fig)
    print(f"  [FIG] {out.name}")


def fig_speedup(tab: pd.DataFrame, kernel: str):
    """S(p) dan E(p) vs ideal."""
    if tab.empty:
        return
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.0), dpi=200)
    ps = sorted(tab["p"].unique())
    for n in sorted(tab["n"].unique()):
        d = tab[tab["n"] == n].sort_values("p")
        axs[0].plot(d["p"], d["S_relatif"], marker="o", ms=3.5, lw=1.2,
                    label=f"N = {int(n):.0e}")
        axs[1].plot(d["p"], d["E_relatif"], marker="o", ms=3.5, lw=1.2,
                    label=f"N = {int(n):.0e}")
    axs[0].plot(ps, ps, "k--", lw=1, label="ideal (linear)")
    axs[1].axhline(1.0, color="k", ls="--", lw=1, label="ideal (E = 1)")
    gaya(axs[0], "Jumlah thread p", "Speedup relatif S(p)",
         f"{JUDUL_KERNEL.get(kernel, kernel)}: S(p)")
    gaya(axs[1], "Jumlah thread p", "Efficiency E(p)",
         f"{JUDUL_KERNEL.get(kernel, kernel)}: E(p)")
    axs[1].set_ylim(0, 1.15)
    fig.tight_layout()
    out = FIG / f"fig_speedup_{kernel}.png"
    fig.savefig(out); plt.close(fig)
    print(f"  [FIG] {out.name}")


def fig_karp_flatt(tab: pd.DataFrame, kernel: str):
    """Karp-Flatt e(p) + prediksi Amdahl (TOR Bagian 4 butir 7)."""
    d = tab[tab["p"] > 1]
    if d.empty:
        return
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.0), dpi=200)
    for n in sorted(d["n"].unique()):
        s = d[d["n"] == n].sort_values("p")
        axs[0].plot(s["p"], s["karp_flatt"], marker="s", ms=3.5, lw=1.2,
                    label=f"N = {int(n):.0e}")
    gaya(axs[0], "Jumlah thread p", "Fraksi serial e (Karp-Flatt)",
         f"{JUDUL_KERNEL.get(kernel, kernel)}: Karp-Flatt")

    # Amdahl memakai e dari p terkecil > 1; e yang NAIK dengan p berarti
    # ada overhead yang tumbuh, bukan sekadar fraksi serial tetap.
    n_maks = d["n"].max()
    s = d[d["n"] == n_maks].sort_values("p")
    if len(s):
        e0 = float(s["karp_flatt"].iloc[0])
        ps = np.array(sorted(tab["p"].unique()), dtype=float)
        axs[1].plot(ps, ps, "k--", lw=1, label="ideal")
        axs[1].plot(ps, amdahl(ps, e0), lw=1.2, marker="^", ms=3.5,
                    label=f"Amdahl (e = {e0:.3f})")
        t = tab[tab["n"] == n_maks].sort_values("p")
        axs[1].plot(t["p"], t["S_relatif"], marker="o", ms=3.5, lw=1.2,
                    label="terukur")
        gaya(axs[1], "Jumlah thread p", "Speedup S(p)",
             f"Terukur vs Amdahl (N = {int(n_maks):.0e})")
    fig.tight_layout()
    out = FIG / f"fig_karp_flatt_{kernel}.png"
    fig.savefig(out); plt.close(fig)
    print(f"  [FIG] {out.name}")


def fig_breakeven_gpu(agg: pd.DataFrame):
    """Titik break-even CPU vs GPU, dengan dan tanpa transfer."""
    gpu = agg[agg["impl"].str.startswith("gpu")]
    if gpu.empty:
        print("  [LEWAT] fig_breakeven_gpu: belum ada data GPU "
              "(jalankan notebooks/colab_gpu_topik_a.ipynb lalu salin CSV ke results/raw/)")
        return
    for kernel in sorted(gpu["kernel"].unique()):
        fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=200)
        sub = agg[agg["kernel"] == kernel]
        kurva = {}
        for impl in ["seq_numpy", "seq_direct", "seq_fft", "cpu_scipy", "cpu_numba",
                     "gpu_total", "gpu_kernel"]:
            d = sub[sub["impl"] == impl]
            if d.empty:
                continue
            if impl.startswith("cpu"):
                pmax = d["p"].max()
                d = d[d["p"] == pmax]
                lab = f"{LABEL.get(impl, impl)} [p={int(pmax)}]"
            else:
                d = d[d["p"] == d["p"].min()]
                lab = LABEL.get(impl, impl)
            d = d.sort_values("n")
            ax.plot(d["n"], d["median"], marker="o", ms=3.5, lw=1.2, label=lab)
            kurva[impl] = d.set_index("n")["median"]

        # tandai break-even CPU-terbaik vs GPU total
        cpu_keys = [k for k in ("cpu_numba", "cpu_scipy", "seq_fft") if k in kurva]
        if cpu_keys and "gpu_total" in kurva:
            cpu_best = pd.concat([kurva[k] for k in cpu_keys], axis=1).min(axis=1)
            g = kurva["gpu_total"]
            bersama = cpu_best.index.intersection(g.index)
            if len(bersama) > 1:
                cb, gb = cpu_best.loc[bersama].sort_index(), g.loc[bersama].sort_index()
                tanda = np.sign(gb.values - cb.values)
                for i in range(len(tanda) - 1):
                    if tanda[i] > 0 and tanda[i + 1] <= 0:
                        x0, x1 = cb.index[i], cb.index[i + 1]
                        ax.axvspan(x0, x1, color="orange", alpha=0.18)
                        ax.annotate("break-even\nCPU vs GPU",
                                    xy=(np.sqrt(x0 * x1), gb.iloc[i + 1]),
                                    fontsize=7, ha="center",
                                    bbox=dict(boxstyle="round,pad=0.25",
                                              fc="white", ec="orange", lw=0.7))
                        break
        ax.set_xscale("log"); ax.set_yscale("log")
        gaya(ax, "Jumlah sampel N", "Waktu eksekusi (s, median)",
             f"{JUDUL_KERNEL.get(kernel, kernel)}: CPU vs GPU")
        fig.tight_layout()
        out = FIG / f"fig_breakeven_gpu_{kernel}.png"
        fig.savefig(out); plt.close(fig)
        print(f"  [FIG] {out.name}")


def fig_rincian_gpu(agg: pd.DataFrame):
    """Porsi kernel vs transfer H2D/D2H -- menjawab 'komponen apa yang dominan'."""
    g = agg[agg["impl"].isin(["gpu_kernel", "gpu_h2d", "gpu_d2h"])]
    if g.empty:
        print("  [LEWAT] fig_rincian_gpu: belum ada data GPU")
        return
    for kernel in sorted(g["kernel"].unique()):
        sub = g[g["kernel"] == kernel]
        piv = sub.pivot_table(index="n", columns="impl", values="median").fillna(0)
        for c in ("gpu_h2d", "gpu_kernel", "gpu_d2h"):
            if c not in piv:
                piv[c] = 0.0
        piv = piv[["gpu_h2d", "gpu_kernel", "gpu_d2h"]]
        frac = piv.div(piv.sum(axis=1), axis=0) * 100

        fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1), dpi=200)
        x = np.arange(len(piv))
        bawah = np.zeros(len(piv))
        for c in piv.columns:
            axs[0].bar(x, piv[c], bottom=bawah, label=LABEL.get(c, c))
            bawah += piv[c].values
        axs[0].set_xticks(x); axs[0].set_xticklabels([f"{int(v):.0e}" for v in piv.index])
        axs[0].set_yscale("log")
        gaya(axs[0], "N", "Waktu (s)", f"{JUDUL_KERNEL.get(kernel, kernel)}: rincian GPU")

        bawah = np.zeros(len(frac))
        for c in frac.columns:
            axs[1].bar(x, frac[c], bottom=bawah, label=LABEL.get(c, c))
            bawah += frac[c].values
        axs[1].set_xticks(x); axs[1].set_xticklabels([f"{int(v):.0e}" for v in frac.index])
        axs[1].set_ylim(0, 100)
        gaya(axs[1], "N", "Porsi waktu (%)", "Proporsi kernel vs transfer")
        fig.tight_layout()
        out = FIG / f"fig_rincian_gpu_{kernel}.png"
        fig.savefig(out); plt.close(fig)
        print(f"  [FIG] {out.name}")


def fig_kebenaran(agg: pd.DataFrame):
    """Error relatif ternormalisasi per N vs ambang 1e-4 (TOR: dilaporkan per N)."""
    d = agg[agg["rel_err_maks"] > 0]
    if d.empty:
        return
    fig, ax = plt.subplots(figsize=(5.2, 3.2), dpi=200)
    for (kernel, impl), s in d.groupby(["kernel", "impl"]):
        s = s.groupby("n")["rel_err_maks"].max().sort_index()
        ax.plot(s.index, s.values, marker="o", ms=3.5, lw=1.2,
                label=f"{kernel} / {impl}")
    ax.axhline(1e-4, color="red", ls="--", lw=1.2, label="ambang TOR = 1e-4")
    ax.set_xscale("log"); ax.set_yscale("log")
    gaya(ax, "Jumlah sampel N", r"$\|a-b\|_2\,/\,\|a\|_2$",
         "Kriteria kebenaran per ukuran N")
    fig.tight_layout()
    out = FIG / "fig_kriteria_kebenaran.png"
    fig.savefig(out); plt.close(fig)
    print(f"  [FIG] {out.name}")


# --------------------------------------------------------------------- main
def main():
    FIG.mkdir(parents=True, exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)

    df = muat()
    agg = agregat(df)
    agg.to_csv(TAB / "agregat_waktu.csv", index=False)
    print(f"[TAB] agregat_waktu.csv ({len(agg)} skenario)")

    spek = {
        "fft":  ("cpu_scipy", ["seq_numpy"]),
        "stft": ("cpu_scipy", ["seq_numpy"]),
        "corr": ("cpu_numba", ["seq_direct", "seq_fft"]),
    }
    semua = []
    print("\n[GRAFIK]")
    for kernel, (impl_par, impl_abs) in spek.items():
        if kernel not in set(agg["kernel"]):
            continue
        tab = tabel_scaling(agg, kernel, impl_par, impl_abs)
        if tab.empty:
            continue
        semua.append(tab)
        tab.to_csv(TAB / f"scaling_{kernel}.csv", index=False)
        fig_waktu_vs_ukuran(agg, kernel)
        fig_speedup(tab, kernel)
        fig_karp_flatt(tab, kernel)

    fig_breakeven_gpu(agg)
    fig_rincian_gpu(agg)
    fig_kebenaran(agg)

    if semua:
        gab = pd.concat(semua, ignore_index=True)
        gab.to_csv(TAB / "scaling_semua.csv", index=False)
        print("\n" + "=" * 78)
        print("RINGKASAN SKALABILITAS (median >=5 run; e = Karp-Flatt)")
        print("=" * 78)
        tampil = gab[["kernel", "n", "p", "T_p_median_s", "std_s", "n_run",
                      "S_relatif", "E_relatif", "karp_flatt",
                      "S_absolut", "impl_T1_absolut", "rel_err_maks"]].copy()
        for c in ("T_p_median_s", "std_s"):
            tampil[c] = tampil[c].map(lambda v: f"{v:.5f}")
        for c in ("S_relatif", "E_relatif", "karp_flatt", "S_absolut"):
            tampil[c] = tampil[c].map(lambda v: "-" if pd.isna(v) else f"{v:.3f}")
        tampil["rel_err_maks"] = tampil["rel_err_maks"].map(lambda v: f"{v:.2e}")
        tampil["n"] = tampil["n"].map(lambda v: f"{int(v):.0e}")
        print(tampil.to_string(index=False))
        print(f"\n[TAB] tabel lengkap -> {TAB}")
    print(f"[FIG] grafik -> {FIG}")


if __name__ == "__main__":
    main()
