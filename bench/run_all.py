"""Satu perintah untuk mereproduksi SELURUH eksperimen CPU (TOR Bagian 7).

    python bench/run_all.py

Urutan: verifikasi data -> uji kriteria kebenaran -> benchmark -> tabel dan grafik.
CSV hasil pengulangan disimpan di results/reproduksi/, TERPISAH dari data resmi
di results/raw/, supaya pengukuran dari komputer lain tidak tercampur ke dalam
tabel paper. Tabel dan grafik dibuat ulang dari data resmi.
Berhenti pada kegagalan pertama; angka dari run yang gagal tidak boleh dipakai.
"""

import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PY = sys.executable


def langkah(judul: str, perintah: list[str]) -> None:
    print("\n" + "=" * 72)
    print(f"  {judul}")
    print("=" * 72, flush=True)
    t = time.perf_counter()
    r = subprocess.run(perintah, cwd=REPO)
    if r.returncode != 0:
        sys.exit(f"\n[GAGAL] Langkah '{judul}' keluar dengan kode {r.returncode}. "
                 "Perbaiki dulu sebelum melanjutkan.")
    print(f"\n[OK] {judul} selesai dalam {time.perf_counter() - t:.1f} s")


def main() -> None:
    t0 = time.perf_counter()
    verified = REPO / "verified" / "topik_a"
    if not verified.is_dir():
        langkah("0. Membangkitkan paket data beku Topik A",
                [PY, "data/download_verified_datasets.py", "freeze", "--topik", "A",
                     "--out", "verified"])

    langkah("1. Verifikasi integritas data (SHA-256 terhadap manifest)",
            [PY, "data/download_verified_datasets.py", "verify", "--topik", "A",
             "--out", "verified"])
    langkah("2. Uji kriteria kebenaran",
            [PY, "-m", "pytest", "tests/", "-q"])
    raw, ulang = REPO / "results" / "raw", REPO / "results" / "reproduksi"
    lama = set(raw.glob("*.csv"))
    try:
        langkah("3. Benchmark CPU (FFT, STFT, matched filter)",
                [PY, "bench/bench_cpu.py", "--kernel", "all", "--runs", "5",
                 "--p", "1,2,4,8", "--tag", "cpu"])
    finally:
        for f in sorted(set(raw.glob("*.csv")) - lama):
            ulang.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(ulang / f.name))
    langkah("4. Semua tabel dan grafik dari CSV resmi + cek angka paper",
            [PY, "results/buat_semua.py"])

    print("\n" + "=" * 72)
    print(f"  SELESAI dalam {time.perf_counter() - t0:.1f} s")
    print("=" * 72)
    print("  CSV pengulangan : results/reproduksi/ (tidak tercampur data resmi)")
    print("  CSV resmi       : results/raw/")
    print("  Tabel           : results/tables/")
    print("  Grafik          : results/figures/")
    print("\n  Bagian GPU dijalankan terpisah: notebooks/colab_gpu_topik_a.ipynb")
    print("  CSV resmi GPU sudah ada di results/raw/.")


if __name__ == "__main__":
    main()
