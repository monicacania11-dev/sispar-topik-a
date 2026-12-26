# Design Brief — Topik A
**Checkpoint 1 (susulan).** Proyek Akhir Sistem Paralel & Komputasi Terdistribusi
Kelompok: 10 · Anggota: Monica Cania (2411511003), Aliyah Zahratul Salsa Dira (2411511011) · Tanggal: *(isi)*

## 1. Hipotesis

**H1 (break-even).** Terdapat ukuran N* sehingga untuk N < N* GPU lebih lambat
daripada CPU multi-core ketika transfer H2D/D2H diperhitungkan, karena pada
ukuran kecil waktu total GPU didominasi biaya tetap (peluncuran kernel, latensi
PCIe) yang tidak bergantung N, sedangkan waktu komputasi tumbuh dengan N.
Diukur: waktu kernel, H2D, dan D2H dipisahkan dengan CUDA Event.

**H2 (mekanisme paralelisasi FFT).** Satu FFT 1-D panjang dan FFT ter-batch
(STFT) dengan jumlah sampel total sama akan menunjukkan S(p) berbeda, karena
pocketfft membagi pekerjaan di dalam satu transform pada kasus pertama dan
antar-transform pada kasus kedua. Arah perbedaannya ditentukan pengukuran,
tidak diasumsikan.

**H3 (batas paralelisme).** Untuk matched filter, mengganti algoritma dari
direct O(N·M) ke berbasis FFT O(N log N) memberi perbaikan lebih besar daripada
memparalelkan algoritma direct pada jumlah core yang realistis. Artinya ada
rezim di mana paralelisme **tidak** menguntungkan.
Kriteria uji: S_absolut = T₁_absolut / T_p < 1 untuk algoritma direct paralel,
dengan T₁_absolut diambil dari algoritma sekuensial tercepat.

## 2. Pendekatan yang dipilih

| Beban kerja | Sekuensial (T₁ absolut) | CPU paralel | GPU |
|---|---|---|---|
| FFT 1-D, N = 10⁴…10⁷ | `numpy.fft.fft` | `scipy.fft.fft(workers=p)` | `cupy.fft.fft` |
| STFT ter-batch (L=1024) | `numpy.fft.fft(axis=1)` | `scipy.fft.fft(axis=1, workers=p)` | `cupy.fft.fft(axis=1)` |
| Matched filter, M = 128 tap | direct O(N·M) **dan** FFT O(N log N) | Numba `@njit(parallel=True)` + `prange` | `cp.ElementwiseKernel` |

p ∈ {1, 2, 4, 8}. Lima run per skenario setelah warm-up; median dan std dilaporkan.

## 3. Pendekatan alternatif yang dipertimbangkan dan alasan ditolak

**`multiprocessing` / `joblib` untuk korelasi — ditolak.** Beban ini murni
CPU-bound di dalam kernel terkompilasi yang melepas GIL, sehingga thread sudah
cukup. Pendekatan proses akan menambah biaya serialisasi array 80 MB per worker
dan menggandakan jejak memori, tanpa manfaat yang sepadan. Biaya itu baru
terbayar bila pekerjaan tertahan di bytecode Python, yang bukan kasus di sini.

**Menulis FFT sendiri di Numba `@njit` — ditolak.** TOR menyatakan Numba tidak
mendukung `np.fft` di mode `@njit`. Menulis radix-2 sendiri akan kalah telak
dari pocketfft yang sudah di-tune, sehingga baseline menjadi tidak adil dan
kesimpulan tentang arsitektur jadi tidak sah.

**`numpy.correlate` / `scipy.signal.fftconvolve` sebagai satu-satunya
baseline — ditolak sebagai baseline tunggal, tetap dipakai sebagai pembanding.**
Keduanya memakai algoritma berbeda dari versi yang diparalelkan. Memakainya
sebagai satu-satunya T₁ akan mencampur dua efek: perubahan algoritma dan
perubahan jumlah thread. Karena itu **dua** T₁ absolut dilaporkan (direct dan
FFT), sehingga kedua efek dapat dipisahkan — dan perbandingannya justru menjadi
bukti untuk H3.

**`cupy.RawKernel` dengan tiling shared-memory — ditolak untuk versi utama.**
Akan lebih cepat, tetapi membuat algoritma GPU berbeda dari algoritma CPU,
sehingga perbandingan menjadi "kernel teroptimasi vs kernel naif", bukan
"CPU vs GPU". `ElementwiseKernel` memetakan satu thread per sampel keluaran,
persis seperti satu iterasi `prange`.

**Membentuk jendela bergeser lalu GEMV di GPU — ditolak.** Matriks (N−M+1, M)
butuh 10,2 GB pada N = 10⁷ dan akan kehabisan memori di T4; yang terukur pun
jadi bandwidth memori, bukan kernel korelasi.

**Klaster multi-node (Ray/Dask/MPI) — ditolak.** TOR Bagian 3 tidak mewajibkan
klaster untuk Topik A. Beban ini satu-node dan terikat memori-bandwidth;
menambah node akan menambah serialisasi tanpa menjawab pertanyaan riset.

## 4. Rencana eksperimen

| # | Eksperimen | Keluaran |
|---|---|---|
| E0 | Diagnostik mesin: core fisik/logis, verifikasi kunci BLAS, cpu/wall per p | tabel lingkungan |
| E1 | Waktu vs N (log–log) untuk 3 kernel × 4 ukuran × 4 p | `fig_waktu_vs_N_*.png` |
| E2 | Strong scaling S(p), E(p) vs ideal | `fig_speedup_*.png` |
| E3 | Karp–Flatt e(p) + perbandingan Amdahl | `fig_karp_flatt_*.png` |
| E4 | GPU: kernel vs H2D vs D2H terpisah, titik break-even ditandai | `fig_breakeven_gpu_*.png`, `fig_rincian_gpu_*.png` |
| E5 | Kriteria kebenaran ε per N vs ambang 1e-4 | `fig_kriteria_kebenaran.png` |
| E6 | Pengaruh `OMP_NUM_THREADS` terhadap S(p) scipy.fft | tabel di README §6 |

## 5. Risiko dan mitigasi

| Risiko | Mitigasi |
|---|---|
| `OMP_NUM_THREADS=1` mematikan `scipy.fft(workers=p)` | Kunci BLAS saja; verifikasi dengan `cek_mesin.py` sebelum run resmi |
| Mesin < 8 core → p = 8 melempar `ValueError` | `cap_numba_threads()`; mode oversubscribed dilaporkan apa adanya |
| Thermal throttling mengotori scaling | Frekuensi CPU direkam tiap run; charger terpasang, profil performance |
| Sesi Colab terputus / T4 tidak kebagian | CSV diunduh tiap sesi; GPU_INFO disimpan bersama CSV |
| Data Colab ≠ data laptop | SHA-256 dibandingkan terhadap manifest laptop di sel 3 notebook |
