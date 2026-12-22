"""Uji kriteria kebenaran Topik A (TOR Bagian 9: wajib ada di tests/).

Jalankan: python -m pytest tests/ -v
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.env_lock import cap_numba_threads, lock_threads   # noqa: E402
lock_threads(1)
cap_numba_threads(8)   # agar p = 8 dapat diuji juga di mesin < 8 core

import numpy as np                        # noqa: E402
import pytest                             # noqa: E402

from src import correctness as cc          # noqa: E402
from src import signals                   # noqa: E402
from src.kernels_cpu import korelasi_cpu, stft_cpu, fft_cpu, warmup_korelasi_cpu  # noqa: E402
from src.kernels_seq import (fft_seq, ke_frame, korelasi_direct,                   # noqa: E402
                             korelasi_fft, stft_seq)

UKURAN = [10_000, 100_000, 1_000_000]
P = [1, 2, 4]


@pytest.fixture(scope="module")
def template():
    h = signals.matched_filter_template()
    warmup_korelasi_cpu(h, 1)   # JIT di luar pengukuran
    return h


# ---------------------------------------------------------- metrik itu sendiri
def test_relative_error_identik_nol():
    a = np.array([1 + 2j, 3 - 1j], dtype=np.complex64)
    assert cc.relative_error(a, a) == 0.0


def test_relative_error_terskala_energi():
    """Norma relatif harus invarian terhadap penskalaan sinyal -- inilah
    alasan metrik ini dipakai, bukan np.allclose dengan atol tetap."""
    a = np.array([1 + 0j, 2 + 0j], dtype=np.complex128)
    b = a * 1.001
    assert cc.relative_error(a, b) == pytest.approx(cc.relative_error(a * 1e6, b * 1e6))


def test_allclose_menolak_hasil_yang_benar(template):
    """Dokumentasi eksekutabel: mengapa np.allclose TIDAK dipakai.

    korelasi_fft benar secara matematis (algoritma O(N log N) yang setara),
    tetapi jalur pembulatannya berbeda dari korelasi_direct. np.allclose
    dengan toleransi bawaan (rtol=1e-5, atol=1e-8, dikalibrasi untuk float64)
    MENOLAK hasil itu, sedangkan norma relatif ternormalisasi menerimanya
    dengan margin lima orde besaran. Inilah kriteria kebenaran Topik A.
    """
    x = signals.load_stream(100_000)
    a = korelasi_direct(x, template)
    b = korelasi_fft(x, template)
    assert cc.relative_error(a, b) < cc.AMBANG, "norma relatif harus menerima"
    assert not np.allclose(a, b), "np.allclose diharapkan menolak hasil yang benar ini"


# ------------------------------------------------------------------- FFT 1-D
@pytest.mark.parametrize("n", UKURAN)
@pytest.mark.parametrize("p", P)
def test_fft_cpu_lolos_ambang(n, p):
    x = signals.load_stream(n)
    r = cc.assert_correct(fft_seq(x), fft_cpu(x, p), label=f"fft N={n} p={p}")
    assert r["rel_err"] < cc.AMBANG


# ------------------------------------------------------------------ STFT
@pytest.mark.parametrize("n", [100_000, 1_000_000])
@pytest.mark.parametrize("p", P)
def test_stft_cpu_lolos_ambang(n, p):
    xb = ke_frame(signals.load_stream(n))
    r = cc.assert_correct(stft_seq(xb), stft_cpu(xb, p), label=f"stft N={n} p={p}")
    assert r["rel_err"] < cc.AMBANG


# -------------------------------------------------------------- korelasi
@pytest.mark.parametrize("n", UKURAN)
@pytest.mark.parametrize("p", P)
def test_korelasi_cpu_lolos_ambang(n, p, template):
    x = signals.load_stream(n)
    ref = korelasi_direct(x, template)
    r = cc.assert_correct(ref, korelasi_cpu(x, template, p), label=f"corr N={n} p={p}")
    assert r["rel_err"] < cc.AMBANG


@pytest.mark.parametrize("n", UKURAN)
def test_korelasi_fft_setara_direct(n, template):
    """Dua algoritma berbeda (O(N*M) vs O(N log N)) harus sepakat."""
    x = signals.load_stream(n)
    r = cc.assert_correct(korelasi_direct(x, template), korelasi_fft(x, template),
                          label=f"corr direct vs fft N={n}")
    assert r["rel_err"] < cc.AMBANG


@pytest.mark.parametrize("p", [2, 4, 8])
def test_hasil_korelasi_tidak_bergantung_jumlah_thread(p, template):
    """Reproduktibilitas: prange TIDAK boleh mengubah hasil saat p berubah.
    Inilah alasan fastmath=False dan akumulator complex128 dipakai."""
    x = signals.load_stream(200_000)
    a = korelasi_cpu(x, template, 1)
    b = korelasi_cpu(x, template, p)
    assert np.array_equal(a, b), f"hasil berubah antara p=1 dan p={p}"


# ------------------------------------------------------------- penguncian thread
def test_blas_terkunci_satu_thread():
    """Hanya BLAS yang wajib 1 thread. Pool OpenMP milik Numba memang > 1 --
    itu kernel paralel yang sedang diteliti, bukan kebocoran baseline."""
    from src.env_lock import assert_blas_locked
    assert_blas_locked()
