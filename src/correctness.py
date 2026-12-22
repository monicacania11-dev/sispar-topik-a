"""Kriteria kebenaran Topik A (TOR Bagian 2).

Error relatif ternormalisasi  ||a - b|| / ||a||  < 1e-4, dilaporkan per ukuran N.

Mengapa BUKAN np.allclose:
  np.allclose memakai toleransi bawaan rtol=1e-5, atol=1e-8 yang diturunkan
  untuk float64. Untuk complex64 (mantissa 24 bit, eps ~ 1.19e-7), akumulasi
  galat FFT tumbuh ~ sqrt(log2 N) * eps, sehingga atol=1e-8 lebih kecil
  daripada galat pembulatan yang WAJAR terjadi. np.allclose akan melaporkan
  "salah" pada implementasi yang sebenarnya benar, atau menyembunyikan galat
  nyata pada elemen bermagnitudo besar. Norma relatif global tidak punya
  masalah ini karena diskalakan oleh energi sinyal itu sendiri.
"""

import numpy as np

AMBANG = 1e-4


def relative_error(a: np.ndarray, b: np.ndarray) -> float:
    """||a - b||_2 / ||a||_2 dihitung di float64 agar metrik tidak ikut bulat."""
    a = np.asarray(a)
    b = np.asarray(b)
    if a.shape != b.shape:
        raise ValueError(f"Bentuk berbeda: {a.shape} vs {b.shape}")
    a64 = a.astype(np.complex128, copy=False) if np.iscomplexobj(a) else a.astype(np.float64, copy=False)
    b64 = b.astype(np.complex128, copy=False) if np.iscomplexobj(b) else b.astype(np.float64, copy=False)
    denom = np.linalg.norm(a64)
    if denom == 0.0:
        return float(np.linalg.norm(a64 - b64))
    return float(np.linalg.norm(a64 - b64) / denom)


def check(a: np.ndarray, b: np.ndarray, ambang: float = AMBANG, label: str = "") -> dict:
    """Kembalikan dict hasil pemeriksaan; dipakai tests/ dan harness bench."""
    err = relative_error(a, b)
    return {
        "label": label,
        "n": int(np.size(a)),
        "rel_err": err,
        "ambang": ambang,
        "lolos": bool(err < ambang),
    }


def assert_correct(a: np.ndarray, b: np.ndarray, ambang: float = AMBANG, label: str = "") -> dict:
    r = check(a, b, ambang, label)
    if not r["lolos"]:
        raise AssertionError(
            f"KRITERIA KEBENARAN GAGAL [{label}]: rel_err = {r['rel_err']:.3e} "
            f">= ambang {ambang:.1e} (N = {r['n']})"
        )
    return r
