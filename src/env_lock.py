"""Penguncian thread pustaka numerik (TOR Bagian 4, butir 2).

PENTING: fungsi-fungsi di sini HARUS dipanggil SEBELUM numpy/scipy diimpor.
OpenBLAS/MKL membaca variabel lingkungan ini satu kali saat modul dimuat;
mengubahnya setelah `import numpy` tidak berpengaruh.

-------------------------------------------------------------------------------
TEMUAN METODOLOGIS -- BACA SEBELUM MENGUBAH FILE INI
-------------------------------------------------------------------------------
TOR meminta OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, dan MKL_NUM_THREADS dikunci.
Mengunci ketiganya ke 1 secara naif MEMATIKAN `scipy.fft(workers=p)`, yaitu
justru objek yang sedang diukur. Diukur di laptop 2 (WSL2) pada FFT ter-batch
(4096 x 1024), median 7 run, results/antar_mesin/laptop2_wsl2/uji_omp_*.csv:

    variabel dikunci ke 1          S(4)    cpu/wall (workers=4)
    ---------------------------    ----    --------------------
    (tidak ada)                    1,65    4,48
    OMP_NUM_THREADS saja           0,97    1,00   <-- paralelisme mati
    OPENBLAS + MKL + BLIS saja     1,55    4,57   <-- dipakai proyek ini
    ketiganya (cara naif)          1,04    0,99   <-- paralelisme mati

Jadi OMP_NUM_THREADS=1 menjadi plafon keras bagi pool thread ducc.
Kelompok yang mengunci ketiganya lalu melaporkan "scipy.fft tidak scaling"
sebenarnya sedang mengukur instrumentasinya sendiri, bukan pustakanya.

Yang dicegah TOR adalah baseline "1 core" yang diam-diam memakai banyak core
lewat BLAS (GEMM, SVD, dan sejenisnya). Itu dicapai sepenuhnya oleh
lock_blas(). Pool thread ducc dan Numba adalah objek penelitian, dan
dikendalikan secara eksplisit per pemanggilan lewat `workers=p` dan
`set_num_threads(p)` -- bukan lewat variabel lingkungan global.

Konsekuensinya: seluruh implementasi (sekuensial maupun paralel) dijalankan
dengan konfigurasi lingkungan yang SAMA, sehingga perbandingannya adil.
-------------------------------------------------------------------------------
"""

import os

# Pustaka aljabar linear. Ini yang bisa membuat baseline "1 core" diam-diam
# memakai banyak core, dan TIDAK dipakai oleh kernel yang sedang diteliti.
_BLAS_VARS = (
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
)

# OMP dipisahkan: ini plafon keras bagi pool thread ducc (scipy.fft).
_OMP_VAR = "OMP_NUM_THREADS"

_BLAS_API = {"openblas", "mkl", "blis"}


def lock_blas(n: int = 1) -> dict:
    """Kunci thread BLAS ke n. INI yang diwajibkan TOR. Tidak menyentuh OMP."""
    for v in _BLAS_VARS:
        os.environ[v] = str(n)
    return {v: os.environ[v] for v in _BLAS_VARS}


def set_omp(n: int | None) -> None:
    """Atur OMP_NUM_THREADS secara eksplisit, atau hapus bila n is None.

    Default proyek ini: DIHAPUS, supaya scipy.fft(workers=p) dapat membuat
    pool thread-nya. Pakai set_omp(1) hanya bila kamu sengaja ingin mengukur
    pengaruh plafon OMP itu sendiri (eksperimen pendukung di Bab III).
    """
    if n is None:
        os.environ.pop(_OMP_VAR, None)
    else:
        os.environ[_OMP_VAR] = str(int(n))


def lock_threads(n: int = 1, omp: int | None = None) -> dict:
    """Konfigurasi lingkungan baku untuk semua entry point proyek.

    BLAS dikunci ke n; OMP dibiarkan tidak diset (omp=None) agar pool thread
    ducc tetap hidup. Baca blok TEMUAN METODOLOGIS di atas sebelum
    mengubah nilai baku ini.
    """
    hasil = lock_blas(n)
    set_omp(omp)
    hasil[_OMP_VAR] = os.environ.get(_OMP_VAR, "(tidak diset -- disengaja)")
    return hasil


def cap_numba_threads(n: int) -> None:
    """Naikkan plafon thread Numba ke n. HARUS dipanggil SEBELUM import numba.

    Numba membaca NUMBA_NUM_THREADS sekali saat impor dan mengunci plafonnya ke
    jumlah core yang terdeteksi. Tanpa ini, set_num_threads(8) di mesin 4-core
    melempar ValueError, sehingga skenario p = 8 yang diminta TOR tidak bisa
    dijalankan sama sekali. Dengan plafon dinaikkan, p = 8 berjalan dalam mode
    oversubscribed -- hasilnya sah dan WAJIB dilaporkan apa adanya.
    """
    os.environ["NUMBA_NUM_THREADS"] = str(int(n))


def verify_locked() -> list:
    """Bukti empiris jumlah thread tiap pustaka yang sudah dimuat.

    threadpoolctl membaca langsung dari pustaka yang dimuat, bukan dari
    variabel lingkungan, sehingga ini verifikasi sesungguhnya. Keluarannya
    dilampirkan ke README dan Bab II paper.
    """
    try:
        from threadpoolctl import threadpool_info
    except ImportError:
        return [{"error": "threadpoolctl tidak terpasang"}]
    return [
        {
            "pustaka": d.get("internal_api"),
            "prefix": d.get("prefix"),
            "num_threads": d.get("num_threads"),
        }
        for d in threadpool_info()
    ]


def assert_blas_locked() -> None:
    """Gagalkan eksperimen bila BLAS masih multi-thread.

    Hanya BLAS yang diperiksa. Pool OpenMP milik Numba (libgomp) MEMANG harus
    > 1 thread saat kernel paralel berjalan -- itu objek penelitian, bukan
    kebocoran baseline.
    """
    bad = [d for d in verify_locked()
           if d.get("pustaka") in _BLAS_API and d.get("num_threads") not in (1, None)]
    if bad:
        raise RuntimeError(
            f"Baseline tidak valid: BLAS masih multi-thread -> {bad}. "
            "Pastikan lock_threads() dipanggil SEBELUM import numpy."
        )
