"""Baseline SEKUENSIAL MURNI (T1 absolut, TOR Bagian 4 butir 2).

Tidak ada pustaka paralel di sini. Thread BLAS/OpenMP dikunci ke 1 oleh
entry point (src/env_lock.py) sebelum numpy diimpor.

Dua algoritma korelasi disediakan dengan sengaja:
  * korelasi_direct  -- O(N*M), algoritma yang DIPARALELKAN di kernels_cpu.py
  * korelasi_fft     -- O(N log N), algoritma sekuensial TERBAIK

TOR mendefinisikan T1 absolut sebagai "kode sekuensial murni TERBAIK".
Keduanya dilaporkan: perbandingan direct-paralel vs fft-sekuensial adalah
bukti empiris untuk pertanyaan "kapan paralelisme tidak menguntungkan".
"""

import numpy as np
from numpy.fft import fft as _np_fft


# ---------------------------------------------------------------- FFT
def fft_seq(x: np.ndarray) -> np.ndarray:
    """FFT 1 thread. numpy.fft memakai pocketfft, selalu single-thread."""
    return _np_fft(x)


# ---------------------------------------------------- korelasi / matched filter
def korelasi_direct(x: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Matched filter langsung, O(N*M). Vektorisasi numpy per-tap.

    y[n] = sum_k x[n+k] * conj(h[k]),  n = 0 .. N-M

    Loop berjalan atas M tap (128), bukan atas N sampel, sehingga tiap iterasi
    adalah satu operasi numpy bervektor. Ini implementasi numpy sekuensial
    tercepat yang mungkin untuk algoritma O(N*M), dan menjadi pembanding yang
    jujur bagi versi Numba prange (algoritma sama; yang berbeda adalah urutan
    eksekusi dan akumulatornya: complex64 di sini, complex128 di Numba).
    """
    n, m = x.shape[0], h.shape[0]
    if n < m:
        raise ValueError(f"N ({n}) harus >= panjang template ({m})")
    out_len = n - m + 1
    y = np.zeros(out_len, dtype=np.complex64)
    hc = np.conj(h)
    for k in range(m):
        y += x[k:k + out_len] * hc[k]
    return y


def korelasi_fft(x: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Matched filter lewat FFT, O(N log N). Algoritma sekuensial TERBAIK.

    Memakai overlap-save supaya memori tetap O(blok), bukan O(N), dan supaya
    hasilnya identik secara numerik dengan konvolusi linear (bukan sirkular).
    Hasil dipotong agar sejajar indeks dengan korelasi_direct.
    """
    n, m = x.shape[0], h.shape[0]
    if n < m:
        raise ValueError(f"N ({n}) harus >= panjang template ({m})")
    out_len = n - m + 1

    # Matched filter = konvolusi dengan conj(h) dibalik.
    h_rev = np.conj(h)[::-1].astype(np.complex64)

    # Ukuran blok: pangkat 2 >= 8*m, kompromi antara jumlah FFT dan panjang FFT.
    nfft = 1
    while nfft < 8 * m:
        nfft <<= 1
    step = nfft - m + 1

    H = _np_fft(h_rev, nfft)
    y = np.empty(out_len, dtype=np.complex64)

    pos = 0
    while pos < out_len:
        start = pos
        stop = min(start + step + m - 1, n)
        blok = x[start:stop]
        if blok.shape[0] < nfft:
            blok = np.concatenate([blok, np.zeros(nfft - blok.shape[0], dtype=np.complex64)])
        conv = np.fft.ifft(_np_fft(blok) * H)
        valid = conv[m - 1:m - 1 + step]
        ambil = min(step, out_len - pos)
        y[pos:pos + ambil] = valid[:ambil].astype(np.complex64)
        pos += step
    return y


# -------------------------------------------------- STFT / FFT ter-batch
L_FRAME = 1024  # panjang frame STFT (pangkat 2, khas penerima RF)


def ke_frame(x: np.ndarray, L: int = L_FRAME) -> np.ndarray:
    """Potong aliran menjadi (N//L, L) tanpa tumpang tindih, C-contiguous.

    Ini beban kerja penerima RF yang realistis (spektrogram / deteksi kanal).
    Dibanding satu FFT 1-D panjang dengan jumlah sampel sama, beban ini punya
    kompleksitas lebih rendah (N log L, bukan N log N) dan lokalitas cache
    jauh lebih baik, karena setiap transform muat di cache L1/L2.
    """
    nf = x.shape[0] // L
    if nf == 0:
        raise ValueError(f"N ({x.shape[0]}) lebih kecil dari satu frame ({L})")
    return np.ascontiguousarray(x[: nf * L].reshape(nf, L))


def stft_seq(xb: np.ndarray) -> np.ndarray:
    """FFT ter-batch 1 thread atas sumbu frame."""
    return _np_fft(xb, axis=1)
