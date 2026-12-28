"""Satu skrip untuk membuat ulang SEMUA tabel dan grafik paper dari log CSV.

    python results/buat_semua.py

Tidak mengukur apa pun: hanya membaca CSV mentah di results/, menulis
results/tables/ dan results/figures/, lalu mencocokkan setiap angka paper
dengan CSV. Urutannya tetap karena skrip berikutnya membaca tabel sebelumnya.
"""

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKRIP = [
    "results/make_figures.py",
    "results/analisis_lanjut.py",
    "results/fig_mode_daya.py",
    "results/analisis_pinned.py",
    "results/bandingkan_mesin.py",
    "paper/pembangun_docx/cek_angka.py",
]

if __name__ == "__main__":
    for s in SKRIP:
        print(f"\n=== {s}", flush=True)
        if subprocess.run([sys.executable, s], cwd=REPO).returncode != 0:
            sys.exit(f"\n[GAGAL] {s}")
    print("\n[OK] Semua tabel dan grafik dibuat ulang; angka paper cocok dengan CSV.")
