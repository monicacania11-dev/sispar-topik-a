"""Ulangi eksperimen CPU di laptop lain, TANPA mencampur datanya dengan data utama.

    python bench/run_mesin.py --nama laptop2 --mode-daya "Best performance, energy saver mati"

Kenapa bukan run_all.py? make_figures.py menggabungkan SEMUA CSV di results/raw/
tanpa membedakan mesin. Bila CSV laptop kedua masuk ke sana, median di paper
menjadi campuran dua laptop. Skrip ini menyimpan hasilnya di
    results/antar_mesin/<nama>_<windows|wsl2|linux>/
dan tidak mengubah results/raw/, results/tables/, maupun results/omp/.

Urutan: data -> SHA-256 -> uji kebenaran -> benchmark CPU -> uji cpu/wall.
Berhenti pada kegagalan pertama.
"""

import argparse
import hashlib
import json
import platform
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
PY = sys.executable
STREAM = REPO / "verified" / "topik_a" / "iq_stream_10M_complex64.npy"
RAW, OMP = REPO / "results" / "raw", REPO / "results" / "omp"
# Hash aliran seed 2026, skrip dosen v2.0.0, dibangkitkan di Linux.
SHA_ACUAN = "18691b6116bf9d87cd36403500097f6954828e0b1fa131f855d5ce2f97f01db7"


def jenis_os() -> str:
    if platform.system() == "Windows":
        return "windows"
    return "wsl2" if "microsoft" in platform.release().lower() else platform.system().lower()


def nama_cpu() -> str:
    try:
        if platform.system() == "Windows":
            import winreg
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
        for baris in Path("/proc/cpuinfo").read_text().splitlines():
            if baris.startswith("model name"):
                return baris.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def charger():
    """True/False, atau None bila tidak terbaca (desktop, sebagian WSL2)."""
    try:
        import psutil
        b = psutil.sensors_battery()
        return None if b is None else b.power_plugged
    except Exception:
        return None


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def langkah(judul: str, perintah: list) -> None:
    print("\n" + "=" * 72 + f"\n  {judul}\n" + "=" * 72, flush=True)
    r = subprocess.run([PY, *perintah], cwd=REPO)
    if r.returncode != 0:
        raise RuntimeError(f"Langkah '{judul}' keluar dengan kode {r.returncode}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--nama", default="laptop2", help="nama mesin, mis. laptop2")
    ap.add_argument("--mode-daya", required=True, help="ditulis apa adanya di info_mesin.json")
    ap.add_argument("--runs", type=int, default=5, help="minimal 5 (TOR)")
    ap.add_argument("--sizes", default="10000,100000,1000000,10000000")
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]+", a.nama):
        ap.error("--nama hanya boleh huruf, angka, dan tanda hubung")

    from bench.harness import info_lingkungan
    tujuan = REPO / "results" / "antar_mesin" / f"{a.nama}_{jenis_os()}"
    info = {**info_lingkungan(), "cpu_model": nama_cpu(), "jenis_os": jenis_os(),
            "mode_daya": a.mode_daya, "charger_awal": charger(),
            "mulai_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    print(f"CPU: {info['cpu_model']} | {info['core_fisik']} core fisik / {info['core_logis']} logis"
          f" | {info['jenis_os']} | charger: {info['charger_awal']}")
    if info["charger_awal"] is False:
        sys.exit("[BERHENTI] Charger tidak tercolok. Colokkan dulu, lalu ulangi.")

    lama = {p: set(p.glob("*.csv")) for p in (RAW, OMP)}
    t0, sukses = time.perf_counter(), False
    try:
        if not STREAM.is_file():
            langkah("1. Membangkitkan data (seed 2026)",
                    ["data/download_verified_datasets.py", "freeze", "--topik", "A",
                     "--out", "verified"])
        langkah("2. Verifikasi data", ["data/download_verified_datasets.py", "verify", "--topik", "A",
             "--out", "verified"])
        info["sha256_stream"] = sha256(STREAM)
        info["stream_sama_dengan_acuan"] = info["sha256_stream"] == SHA_ACUAN
        print(f"\n  SHA-256 aliran: {info['sha256_stream']}")
        if not info["stream_sama_dengan_acuan"]:
            raise RuntimeError("Aliran berbeda dari acuan; hasil antar-laptop tidak sebanding. "
                               "Salin iq_stream_10M_complex64.npy dari laptop utama")
        print("  [OK] Aliran identik dengan acuan.")
        langkah("3. Uji kriteria kebenaran", ["-m", "pytest", "tests/", "-q"])
        langkah("4. Benchmark CPU (jangan sentuh laptop)",
                ["bench/bench_cpu.py", "--kernel", "all", "--runs", str(a.runs),
                 "--sizes", a.sizes, "--p", "1,2,4,8", "--tag", "cpu"])
        langkah("5. Uji cpu/wall scipy.fft", ["bench/uji_omp.py"])
        sukses = True
    except RuntimeError as e:
        print(f"\n[GAGAL] {e}.")
    finally:
        # Hanya berkas yang dibuat run ini yang dipindahkan; data utama tidak disentuh.
        baru = [f for p, s in lama.items() if p.is_dir() for f in sorted(set(p.glob("*.csv")) - s)]
        folder = tujuan if sukses else tujuan / "gagal"
        if baru or sukses:
            folder.mkdir(parents=True, exist_ok=True)
        for f in baru:
            shutil.move(str(f), str(folder / f.name))
    if not sukses:
        sys.exit("Perbaiki penyebabnya lalu ulangi. Angka dari run ini jangan dipakai.")

    info["charger_akhir"] = charger()
    info["durasi_s"] = round(time.perf_counter() - t0, 1)
    info["berkas"] = [f.name for f in baru]
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (tujuan / f"info_mesin_{stamp}.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n" + "=" * 72 + f"\n  SELESAI dalam {info['durasi_s'] / 60:.1f} menit"
          f"\n  Hasil: {tujuan.relative_to(REPO)}\n" + "=" * 72)


if __name__ == "__main__":
    main()
