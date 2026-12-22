"""Harness pengukuran: warm-up terpisah, >= 5 run, median + std, CSV mentah.

Setiap baris CSV adalah SATU run, bukan agregat. Agregasi (median, mean, std)
dihitung ulang dari CSV oleh results/make_figures.py, sehingga setiap angka di
paper dapat ditelusuri ke run mentahnya (TOR Bagian 4 kalimat pembuka).
"""

import csv
import platform
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RAW_DIR = REPO / "results" / "raw"

KOLOM = [
    "timestamp_utc", "run_id", "kernel", "impl", "n", "p", "threads_numba",
    "waktu_s", "warmup_s", "rel_err", "lolos_kebenaran", "ambang",
    "mesin", "os", "python", "gil_aktif", "cpu", "core_fisik", "core_logis",
    "ram_gb", "freq_mhz", "numpy", "scipy", "numba", "data_seed",
    "data_script_version", "template_seed", "thread_lock", "catatan",
]


def info_lingkungan() -> dict:
    """Pelaporan lingkungan wajib (TOR Bagian 4 butir 8)."""
    import numpy as np
    import psutil
    import scipy

    try:
        import numba
        v_numba = numba.__version__
    except ImportError:
        v_numba = "tidak terpasang"

    # Status GIL: build standar vs free-threaded 3.13+
    gil = getattr(sys, "_is_gil_enabled", None)
    gil_aktif = gil() if callable(gil) else True

    try:
        freq = psutil.cpu_freq()
        freq_mhz = round(freq.current, 1) if freq else None
    except Exception:
        freq_mhz = None

    return {
        "mesin": socket.gethostname(),
        "os": platform.platform(),
        "python": platform.python_version(),
        "gil_aktif": gil_aktif,
        "cpu": platform.processor() or platform.machine(),
        "core_fisik": psutil.cpu_count(logical=False),
        "core_logis": psutil.cpu_count(logical=True),
        "ram_gb": round(psutil.virtual_memory().total / 2 ** 30, 1),
        "freq_mhz": freq_mhz,
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "numba": v_numba,
    }


def frekuensi_cpu_sekarang():
    """Frekuensi CPU saat ini (MHz) -- dipanggil tiap run untuk mendeteksi
    thermal throttling, yang WAJIB dicatat menurut TOR Bagian 4 butir 8."""
    try:
        import psutil
        f = psutil.cpu_freq()
        return round(f.current, 1) if f else None
    except Exception:
        return None


def ukur(fn, n_runs: int = 5, n_warmup: int = 1):
    """Jalankan fn() n_warmup kali (dibuang) lalu n_runs kali (dicatat).

    Kembalikan (hasil_run_terakhir, waktu_warmup_total, [waktu_tiap_run]).
    Memakai time.perf_counter() sesuai TOR Bagian 4 butir 6.
    """
    if n_runs < 5:
        raise ValueError("TOR Bagian 4 butir 5 mensyaratkan minimal 5 run per skenario")

    t0 = time.perf_counter()
    hasil = None
    for _ in range(n_warmup):
        hasil = fn()
    warmup_s = time.perf_counter() - t0

    waktu = []
    for _ in range(n_runs):
        t = time.perf_counter()
        hasil = fn()
        waktu.append(time.perf_counter() - t)
    return hasil, warmup_s, waktu


class PencatatCSV:
    """Penulis CSV append-only. Satu file per sesi eksperimen."""

    def __init__(self, nama: str, env: dict | None = None):
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self.path = RAW_DIR / f"{nama}_{stamp}.csv"
        self.env = env or info_lingkungan()
        self._f = open(self.path, "w", newline="", encoding="utf-8")
        self._w = csv.DictWriter(self._f, fieldnames=KOLOM, extrasaction="ignore")
        self._w.writeheader()
        self._n = 0

    def catat(self, **baris):
        baris.setdefault("timestamp_utc",
                         datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        baris.setdefault("freq_mhz", frekuensi_cpu_sekarang())
        lengkap = {**self.env, **baris}
        lengkap["freq_mhz"] = baris.get("freq_mhz", lengkap.get("freq_mhz"))
        self._w.writerow(lengkap)
        self._f.flush()
        self._n += 1

    def tutup(self):
        self._f.close()
        print(f"\n[CSV] {self._n} run tercatat -> {self.path}")
        return self.path

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.tutup()
