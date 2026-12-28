import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 5.6})
fig, ax = plt.subplots(figsize=(3.4, 3.3), dpi=300)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")

def kotak(x, y, w, h, teks, isi="#ffffff"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.15",
                                fc=isi, ec="black", lw=0.7))
    ax.text(x + w / 2, y + h / 2, teks, ha="center", va="center", linespacing=1.25)

def panah(x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", lw=0.7, color="black", mutation_scale=7))

kotak(0.3, 8.55, 9.4, 1.2, "Generator data berseed (seed 2026, v2.0.0)\n10$^7$ sampel I/Q complex64 + verifikasi SHA-256", "#eeeeee")
kotak(0.1, 5.35, 4.7, 2.5, "Laptop 1 dan laptop 2 (CPU)\nNumPy sekuensial\nSciPy fft, workers = p\nNumba prange\np = 1, 2, 4, 8")
kotak(5.2, 5.35, 4.7, 2.5, "Google Colab (Tesla T4)\nCuPy cuFFT\nElementwiseKernel\nH2D | kernel | D2H\n(CUDA Event)")
kotak(0.3, 3.55, 9.4, 1.05, "Uji kebenaran per skenario: $\\|a-b\\|_2/\\|a\\|_2 < 10^{-4}$")
kotak(0.3, 1.95, 9.4, 0.95, "Log CSV: satu baris per run (640 run hasil utama)")
kotak(0.3, 0.1, 9.4, 1.2, "Agregasi: median, std, S(p), E(p), Karp-Flatt,\nbreak-even CPU vs GPU  →  tabel dan gambar", "#eeeeee")
panah(3.5, 8.47, 2.45, 7.95); panah(6.5, 8.47, 7.55, 7.95)
panah(2.45, 5.27, 3.6, 4.68); panah(7.55, 5.27, 6.4, 4.68)
panah(5.0, 3.47, 5.0, 2.98); panah(5.0, 1.87, 5.0, 1.38)
fig.savefig("arsitektur.png", bbox_inches="tight", pad_inches=0.02)
