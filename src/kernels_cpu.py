"""Kernel CPU PARALEL.

FFT      : scipy.fft.fft(x, workers=p)
           Catatan TOR: Numba TIDAK mendukung np.fft di mode @njit. Jangan
           menulis FFT sendiri. scipy.fft memakai pocketfft dengan pool thread
           internal, dibagi per sumbu/blok.

Korelasi : Numba @njit(parallel=True) + prange, jumlah thread diatur dengan
           numba.set_num_threads(p).

Waktu kompilasi JIT dipisahkan dari waktu inti lewat fungsi warmup_*()
(TOR Bagian 4 butir 4).
"""

import numpy as np
from numba import njit, prange, set_num_threads, get_num_threads
from scipy.fft import fft as _sp_fft


# ---------------------------------------------------------------- FFT paralel
def fft_cpu(x: np.ndarray, workers: int) -> np.ndarray:
    """Satu FFT 1-D panjang, paralel di dalam satu transform.

    PERINGATAN: bila OMP_NUM_THREADS diset ke 1, pool thread pocketfft tidak
    terbentuk dan fungsi ini diam-diam berjalan serial untuk semua nilai
    workers. Lihat blok TEMUAN METODOLOGIS di src/env_lock.py.
    """
    return _sp_fft(x, workers=workers)


def warmup_fft_cpu(x_kecil: np.ndarray, workers: int) -> None:
    """Paksa pembuatan plan pocketfft & inisialisasi pool thread."""
    _sp_fft(x_kecil, workers=workers)


# ------------------------------------------------------- korelasi paralel
@njit(parallel=True, fastmath=False, cache=True)
def _korelasi_prange(x, hc, out_len, m):
    """Matched filter langsung, paralel atas indeks keluaran n.

    fastmath=False disengaja: fastmath mengizinkan reasosiasi penjumlahan
    floating point, yang membuat hasil berubah tergantung jumlah thread dan
    melanggar syarat reproduktibilitas. Akumulator complex128 dipakai agar
    galat pembulatan tidak tumbuh dengan M.
    """
    y = np.empty(out_len, dtype=np.complex64)
    for n in prange(out_len):
        acc = np.complex128(0.0)
        for k in range(m):
            acc += np.complex128(x[n + k]) * np.complex128(hc[k])
        y[n] = np.complex64(acc)
    return y


def korelasi_cpu(x: np.ndarray, h: np.ndarray, threads: int) -> np.ndarray:
    n, m = x.shape[0], h.shape[0]
    if n < m:
        raise ValueError(f"N ({n}) harus >= panjang template ({m})")
    set_num_threads(threads)
    hc = np.conj(h).astype(np.complex64)
    return _korelasi_prange(x, hc, n - m + 1, m)


def warmup_korelasi_cpu(h: np.ndarray, threads: int = 1) -> float:
    """Jalankan sekali pada data mini untuk memicu kompilasi JIT.

    Kembalikan durasi kompilasi (detik) agar dicatat TERPISAH di CSV.
    """
    import time
    x_mini = np.zeros(h.shape[0] + 16, dtype=np.complex64)
    t = time.perf_counter()
    korelasi_cpu(x_mini, h, threads)
    return time.perf_counter() - t


def numba_threads_aktif() -> int:
    return int(get_num_threads())


def stft_cpu(xb: np.ndarray, workers: int) -> np.ndarray:
    """FFT ter-batch paralel atas sumbu frame (axis=1).

    Dibandingkan dengan fft_cpu() (satu FFT 1-D panjang), keduanya dapat
    diparalelkan oleh pocketfft tetapi lewat mekanisme berbeda: di sini
    pekerjaan dibagi ANTAR-transform yang saling bebas, sedangkan pada FFT 1-D
    tunggal pembagian terjadi DI DALAM satu transform. Perbandingan S(p)
    keduanya adalah salah satu hasil eksperimen, bukan asumsi -- jangan
    menebak hasilnya di komentar kode.
    """
    return _sp_fft(xb, axis=1, workers=workers)


def warmup_stft_cpu(xb_kecil: np.ndarray, workers: int) -> None:
    _sp_fft(xb_kecil, axis=1, workers=workers)
