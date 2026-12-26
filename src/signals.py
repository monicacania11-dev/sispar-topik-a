"""Pemuatan data beku Topik A + pembuatan template matched filter.

Data berasal dari paket beku dosen (verified/topik_a/), dibangkitkan oleh
download_verified_datasets.py dengan seed tetap. Modul ini TIDAK pernah
membangkitkan ulang data; ia hanya memuat dan memverifikasi.
"""

import json
from pathlib import Path

import numpy as np

# Konstelasi QPSK ternormalisasi daya 1 -- HARUS sama dengan MODULASI_A["QPSK"]
# di download_verified_datasets.py, karena template matched filter diturunkan
# dari konstelasi yang sama dengan yang dipakai membangkitkan iq_stream.
_QPSK = np.exp(1j * (np.pi / 4 + np.pi / 2 * np.arange(4)))
_QPSK = _QPSK / np.sqrt(np.mean(np.abs(_QPSK) ** 2))

SPS = 8  # sampel per simbol, sama dengan generator dosen


def default_data_dir() -> Path:
    """verified/topik_a/ relatif terhadap akar repositori."""
    return Path(__file__).resolve().parent.parent / "verified" / "topik_a"


def load_manifest(data_dir: Path | None = None) -> dict:
    d = Path(data_dir) if data_dir else default_data_dir()
    p = d / "dataset_manifest.json"
    if not p.is_file():
        raise FileNotFoundError(
            f"Manifest tidak ditemukan: {p}\n"
            "Jalankan dulu: python data/download_verified_datasets.py freeze --topik A --out verified\n"
            "lalu           python data/download_verified_datasets.py verify --topik A --out verified"
        )
    return json.loads(p.read_text(encoding="utf-8"))


def load_stream(n: int | None = None, data_dir: Path | None = None) -> np.ndarray:
    """Muat aliran I/Q kontinu complex64. n = potongan awal stream[:n].

    Memakai mmap supaya N=10^7 tidak dibaca seluruhnya saat hanya butuh 10^4.
    """
    d = Path(data_dir) if data_dir else default_data_dir()
    p = d / "iq_stream_10M_complex64.npy"
    if not p.is_file():
        raise FileNotFoundError(f"Aliran I/Q tidak ditemukan: {p}")
    arr = np.load(p, mmap_mode="r")
    if arr.dtype != np.complex64:
        raise TypeError(f"dtype aliran harus complex64, bukan {arr.dtype}")
    if n is None:
        n = arr.shape[0]
    if n > arr.shape[0]:
        raise ValueError(f"Diminta {n} sampel, aliran hanya {arr.shape[0]}")
    # np.ascontiguousarray memaksa salinan nyata di RAM: pengukuran waktu kernel
    # tidak boleh tercampur dengan page fault dari mmap.
    return np.ascontiguousarray(arr[:n])


def load_frames(data_dir: Path | None = None) -> dict:
    """Muat frame berlabel (N, 2, 128) -> dict dengan kunci X, mod, snr."""
    d = Path(data_dir) if data_dir else default_data_dir()
    p = d / "frames_sintetis_N2x128.npz"
    if not p.is_file():
        raise FileNotFoundError(f"Frame sintetis tidak ditemukan: {p}")
    z = np.load(p, allow_pickle=False)
    return {"X": z["X"], "mod": z["mod"], "snr": z["snr"]}


def frames_to_complex(X: np.ndarray) -> np.ndarray:
    """(N, 2, 128) float32 -> (N, 128) complex64."""
    return (X[:, 0, :] + 1j * X[:, 1, :]).astype(np.complex64)


def matched_filter_template(n_sym: int = 16, seed: int = 20261221) -> np.ndarray:
    """Template preamble QPSK pulsa persegi (n_sym * SPS tap), complex64.

    Seed template dicatat di CSV supaya hasil korelasi dapat direproduksi.
    Template dinormalisasi ke energi 1 agar puncak korelasi punya skala yang
    sebanding antar ukuran N.
    """
    rng = np.random.default_rng(seed)
    sym = _QPSK[rng.integers(0, len(_QPSK), n_sym)]
    h = np.repeat(sym, SPS).astype(np.complex64)
    h = h / np.sqrt(np.sum(np.abs(h) ** 2))
    return h.astype(np.complex64)


def describe_dataset(data_dir: Path | None = None) -> dict:
    """Ringkasan untuk README & Bab II paper (jenis data, seed, versi skrip)."""
    m = load_manifest(data_dir)
    return {
        "topik": m.get("topik"),
        "judul": m.get("judul"),
        "seed": m.get("seed"),
        "script_version": m.get("script_version"),
        "dibuat_utc": m.get("dibuat_utc"),
        "sumber": m.get("sumber", []),
        "sitasi": m.get("sitasi", []),
        "files": {k: {"jenis": v["jenis"], "sha256": v["sha256"][:16] + "...", "bytes": v["bytes"]}
                  for k, v in m.get("files", {}).items()},
        "external_files": list(m.get("external_files", {}).keys()),
    }
