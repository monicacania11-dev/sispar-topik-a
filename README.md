# Topik A — Akselerasi Pemrosesan Sinyal RF Hibrida: CPU Multi-Core vs GPU

Proyek Akhir **Sistem Paralel & Komputasi Terdistribusi (Berbasis Python)**
Dosen pengampu: Dody Ichwana Putra, Ph.D. (Eng) / Desta Yolanda, M.T.

| | |
|---|---|
| **Kelompok** | Kelompok 10 — Teknik Komputer, Universitas Andalas |
| **Anggota** | 2411511003 — Monica Cania — pengukuran di laptop 1<br>2411511011 — Aliyah Zahratul Salsa Dira — pengukuran di laptop 2 (Windows dan WSL2) |
| **Topik** | A — FFT & matched filter pada sinyal I/Q `complex64` hingga 10⁷ sampel |
| **Arsitektur** | Single-node multi-core + GPU (Google Colab T4); pengukuran CPU direplikasi di laptop kedua |

## Mulai dari sini

| Yang dicari | Berkas |
|---|---|
| Paper (IEEE, PDF / Word) | [`paper/Paper_IEEE_Topik_A.pdf`](paper/Paper_IEEE_Topik_A.pdf) · [`.docx`](paper/Paper_IEEE_Topik_A.docx) |
| Slide demo | [`slide/Slide_Demo_Topik_A.pdf`](slide/Slide_Demo_Topik_A.pdf) · [`.pptx`](slide/Slide_Demo_Topik_A.pptx) |
| Menjalankan benchmark utama CPU | `python bench/run_all.py` ([bagian 2](#2-reproduksi-dengan-satu-perintah)) |
| Mengulang di komputer lain | `python bench/run_mesin.py --nama NAMA --mode-daya "..."`, supaya hasilnya tidak bercampur dengan data utama di `results/raw/` |
| Uji kriteria kebenaran | [`tests/`](tests/) (34 tes) |
| Log CSV mentah (semua run) | [`results/raw/`](results/raw/) (utama), [`results/antar_mesin/`](results/antar_mesin/) (laptop 2), sisanya di [bagian 3](#3-struktur-repositori) |
| Tabel dan grafik | [`results/tables/`](results/tables/) · [`results/figures/`](results/figures/) |
| Notebook GPU (Colab T4) | [`notebooks/`](notebooks/) |
| Spesifikasi mesin | [bagian 8](#8-lingkungan) |
| Pengungkapan penggunaan AI | [`AI_USAGE.md`](AI_USAGE.md) |
| Checkpoint 1 dan 2 | [`docs/checkpoint/Checkpoint_1_dan_2_Kelompok10.pdf`](docs/checkpoint/Checkpoint_1_dan_2_Kelompok10.pdf) |
| Panduan kerja, lampiran dosen | [`docs/`](docs/) |

---

## 1. Pertanyaan riset

> Pada ukuran sinyal berapa GPU mulai lebih cepat daripada CPU multi-core, dan
> komponen apa (transfer PCIe, peluncuran kernel, pembuatan plan cuFFT) yang
> mendominasi pada ukuran kecil?

Pertanyaan turunan yang muncul dari pengukuran:

1. Apakah `scipy.fft(workers=p)` menskala berbeda untuk **satu FFT 1-D panjang**
   dibanding **FFT ter-batch (STFT)** dengan jumlah sampel yang sama?
2. Kapan paralelisme **tidak** menguntungkan — yakni kapan mengganti algoritma
   lebih baik daripada menambah thread?

## 2. Reproduksi dengan satu perintah

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
pip install -r requirements.txt     # atau, versi terkunci persis: pip install uv; uv sync

python bench/cek_mesin.py           # WAJIB: diagnostik sebelum run resmi
python bench/run_all.py             # verifikasi -> tes -> benchmark -> grafik
```

`run_all.py` menjalankan, berurutan dan berhenti pada kegagalan pertama:

| # | Langkah | Keluaran |
|---|---|---|
| 0 | `freeze --topik A` (bila `verified/` belum ada) | `verified/topik_a/` |
| 1 | `verify --topik A` — SHA-256 terhadap manifest | `A=LOLOS` |
| 2 | `pytest tests/` — kriteria kebenaran | 34 tes |
| 3 | `bench/bench_cpu.py` — 3 kernel × 4 ukuran × 4 nilai p × ≥5 run | `results/reproduksi/*.csv` (terpisah dari data resmi di `results/raw/`) |
| 4 | `results/buat_semua.py`: semua tabel dan grafik dari CSV resmi, lalu cek angka paper | `results/tables/`, `results/figures/` |

Bagian GPU dijalankan terpisah di `notebooks/colab_gpu_topik_a.ipynb`
(Runtime → T4 GPU). Notebook memeriksa kebenaran kernel GPU sendiri (uji cepat
sebelum benchmark, lalu `rel_err` setiap skenario terhadap ambang 1e-4). Salin
`gpu_colab_*.csv` dan `gpu_info_*.json` hasilnya ke `results/raw/`, lalu ulangi
langkah 4 — grafik break-even CPU vs GPU baru muncul setelah CSV GPU tersedia.

Semua tabel dan grafik paper dibuat ulang dari CSV dengan **satu skrip**, tanpa mengukur ulang:

```bash
python results/buat_semua.py
```

Langkah satu per satu dan pengukuran tambahan:

```bash
python bench/uji_omp.py                      # uji 4 konfigurasi penguncian thread -> results/omp/
python results/analisis_lanjut.py            # break-even, anatomi GPU, perhitungan Karp-Flatt
python results/fig_mode_daya.py              # grafik perbandingan mode daya
python results/analisis_pinned.py            # tabel dan grafik uji memori pinned (Bab III-I)
python bench/profil_memori.py                # profil memori CPU -> results/memori/
python bench/bench_radioml.py                # korelasi pada frame RadioML (berkas DeepSig diunduh sendiri)
python results/bandingkan_mesin.py           # perbandingan dua laptop (Bab III-J)
python paper/pembangun_docx/cek_angka.py     # cek 806 angka paper terhadap CSV
```

Replikasi di laptop kedua (Windows atau WSL2) **tidak** memakai `run_all.py`,
supaya hasilnya tersimpan sebagai data laptop kedua. Pakai:

```bash
python bench/run_mesin.py --nama laptop2 --mode-daya "Best performance, energy saver mati"
```

Hasilnya masuk ke `results/antar_mesin/`. Langkah lengkap: `docs/PANDUAN_LAPTOP_2.md`.

Uji memori pinned dijalankan di Colab: bagian 9 notebook (uji pertama), lalu
`notebooks/uji_pinned_v2.py` setelah bagian 1–5 (uji kedua, dipakai di paper).
Hasilnya disimpan di `results/pinned/`, bukan `results/raw/`.

Waktu transfer STFT dan korelasi (paper Tabel IX) diukur di Colab dengan `notebooks/uji_transfer.py`
setelah bagian 1–5. Hasilnya disimpan di `results/gpu_transfer/`, bukan `results/raw/`.

Versi seluruh pustaka dikunci di `uv.lock` (`uv sync`) dan dicatat persis dari
lingkungan pengukuran di `requirements.lock` (`pip freeze`).

## 3. Struktur repositori

```
src/            env_lock.py  signals.py  correctness.py
                kernels_seq.py  kernels_cpu.py  radioml.py
tests/          test_correctness.py        (34 tes)
bench/          cek_mesin.py  harness.py  bench_cpu.py  run_all.py  uji_omp.py
                bench_radioml.py  profil_memori.py  run_mesin.py
results/        buat_semua.py  make_figures.py  analisis_lanjut.py  fig_mode_daya.py  analisis_pinned.py  bandingkan_mesin.py
  raw/          CSV mentah data utama (CPU Best performance + GPU Colab) + gpu_info
  arsip_energy_saver/   CSV mentah pengukuran pembanding (energy saver aktif)
  arsip_gpu_v1/ CSV run GPU pertama (dipakai untuk biaya start dingin)
  omp/          CSV uji konfigurasi penguncian thread
  memori/       CSV profil memori CPU
  gpu_tambahan/ CSV memori dan kondisi GPU (clock, suhu, daya)
  radioml/      CSV uji korelasi pada frame RadioML + SHA-256 berkas aslinya
                arsip/ = run CPU pertama (120 run, tidak dipakai di paper);
                kontrol_sintetis_*.csv = korelasi sinyal sintetis (120 run, tidak dipakai di paper)
  pinned/       CSV uji memori pinned (uji pertama dan kedua)
  gpu_transfer/ CSV waktu H2D, kernel, D2H, dan total per kernel (sesi Colab tambahan) + kondisi GPU
  antar_mesin/  CSV replikasi di laptop kedua (Windows dan WSL2)
  tables/  figures/     hasil turunan (dibuat ulang oleh skrip)
notebooks/      colab_gpu_topik_a.ipynb  uji_pinned_v2.py  uji_transfer.py
data/           download_verified_datasets.py  (skrip dosen; data TIDAK di-commit)
paper/          Paper_IEEE_Topik_A.docx  .pdf
  pembangun_docx/       skrip pembangun paper + cek_angka.py
slide/          Slide_Demo_Topik_A.pptx  .pdf
docs/           PANDUAN_GPU_ULANG.md  PANDUAN_LAPTOP_2.md  JALANKAN_DI_WINDOWS.txt
  checkpoint/   Checkpoint 1 dan 2 (satu PDF: Design Brief, log baseline, log CSV, Bab II)
  dari_dosen/   lampiran dari dosen: cara menjalankan paket data, cheat sheet klaster
AI_USAGE.md     rincian bantuan AI per berkas
pyproject.toml  uv.lock  requirements.txt  requirements.lock
```

## 3a. Topologi

Topik A tidak memakai klaster. Ada tiga mesin yang **tidak terhubung** selama
pengukuran: laptop 1 (CPU utama), Google Colab (GPU), dan laptop 2 (AMD Ryzen 7
7730U, 8C/16T, 15,4 GB; replikasi CPU di Windows dan WSL2). Semuanya membangkitkan data yang sama dari generator berseed, dan
kesamaan data dibuktikan dengan hash SHA-256 aliran `iq_stream_10M_complex64.npy`.

```
+-----------------------------------+      +-----------------------------------+
| Laptop (mesin CPU utama)          |      | Google Colab (mesin GPU)          |
| AMD Ryzen 5 7540U, 6C/12T, 15,3GB |      | NVIDIA Tesla T4 (PCIe)            |
| Windows 11, Python 3.13.9         |      | Linux, Python 3.13.18, CuPy 14.0.1|
| bench_cpu.py: p = 1, 2, 4, 8      |      | notebook: H2D | kernel | D2H      |
+----------------+------------------+      +-----------------+-----------------+
                 | results/raw/cpu_*.csv                     | gpu_colab_*.csv
                 +-------------------> repositori <----------+ (diunduh manual)
```

Tidak ada komunikasi jaringan di dalam eksperimen, sehingga latensi jaringan
tidak relevan; transfer yang diukur hanya transfer host–GPU melalui PCIe di
dalam mesin Colab.

## 4. Dataset

Dibangkitkan oleh skrip dosen `data/download_verified_datasets.py` v2.0.0, **seed 2026**.
Data utama Topik A **sintetis dan offline** — tidak butuh internet. Uji tambahan
(paper Bab III-H) memakai frame asli DeepSig RadioML 2016.10A (CC BY-NC-SA 4.0),
yang tidak di-commit; hanya CSV hasilnya yang ada di `results/radioml/`.

| File | Jenis | Isi |
|---|---|---|
| `iq_stream_10M_complex64.npy` | sintetis | 10⁷ sampel QPSK, 8 sps, AWGN SNR 10 dB |
| `frames_sintetis_N2x128.npz` | sintetis | 15.000 frame (N,2,128): 5 modulasi × 6 SNR |

> **Data sintetis ini BUKAN RadioML** dan tidak boleh disitasi sebagai RadioML.
> Di paper tulis "sinyal I/Q sintetis (QPSK, AWGN, seed 2026)".
> Bila memakai `RML2016.10a_dict.pkl` asli: unduh dari DeepSig, taruh di
> `verified/topik_a/`, jalankan `verify --topik A`, dan buka dengan `pickle`
> **hanya** bila hasilnya `[OK]` — pickle dapat menjalankan kode sembarang.

**SHA-256 berkas RadioML yang dipakai** (`RML2016.10a_dict.pkl`, 640.919.653 byte):
`b29ccc25b00d0718cd3b70ffa9158662ec83f6d9b63ffd845c7bcbe3b3096e8c`. Rincian rangkaiannya ada di
[`results/radioml/rml_stream_info.json`](results/radioml/rml_stream_info.json).

Folder `verified/` tidak di-commit (lihat `.gitignore`); hanya manifest yang masuk repo.

## 5. Kriteria kebenaran

Error relatif ternormalisasi, dilaporkan **per ukuran N**:

$$\varepsilon = \frac{\lVert a - b\rVert_2}{\lVert a\rVert_2} < 10^{-4}$$

**`np.allclose` sengaja tidak dipakai.** Bukti eksekutabel ada di
`tests/test_correctness.py::test_allclose_menolak_hasil_yang_benar`: korelasi
berbasis FFT benar secara matematis (ε = 2,4×10⁻⁷, lebih dari 400 kali di bawah ambang),
tetapi `np.allclose` dengan toleransi bawaan — yang dikalibrasi untuk `float64`,
bukan `complex64` — **menolaknya**.

Uji tambahan `test_hasil_korelasi_tidak_bergantung_jumlah_thread` memastikan
keluaran `prange` **bit-identik** untuk p = 1, 2, 4, 8. Inilah alasan kernel
Numba memakai `fastmath=False` dan akumulator `complex128`.

## 6. Penguncian thread: BLAS dikunci, `OMP_NUM_THREADS` tidak

TOR Bagian 4 butir 2 meminta `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, dan
`MKL_NUM_THREADS` dikunci. Mengunci ketiganya secara naif **menonaktifkan
`scipy.fft(workers=p)`**, yaitu justru objek yang diukur.

Diukur di laptop 2 dengan WSL2 pada FFT ter-batch (4096 × 1024), median 7 run
(`results/antar_mesin/laptop2_wsl2/uji_omp_20261226T151656Z.csv`):

| Variabel dikunci ke 1 | S(2) | S(4) | cpu/wall pada workers = 4 |
|---|---|---|---|
| (tidak ada) | 1,45 | 1,65 | 4,48 |
| `OPENBLAS` + `MKL` + `BLIS` saja | **1,36** | **1,55** | 4,57 |
| `OMP_NUM_THREADS` saja | **0,85** | **0,97** | 1,00 |
| ketiganya (cara naif) | **0,97** | **1,04** | 0,99 |

Di laptop 1 dengan Windows (`results/omp/uji_omp_20261221T142917Z.csv`, mode Best
performance), `scipy.fft(workers=p)` tidak menambah core yang dipakai di keempat
konfigurasi (S(p) 0,98–1,05; cpu/wall FFT ter-batch 1,31–1,40 sudah muncul pada
workers = 1 dan tidak naik bersama p), sehingga pengaruh penguncian ini tidak dapat ditunjukkan di sana.

`OMP_NUM_THREADS=1` menjadi plafon keras bagi pool thread ducc (pustaka FFT di SciPy 1.18).

**Kebijakan proyek ini:** kunci BLAS saja (`src/env_lock.py::lock_threads`),
biarkan `OMP_NUM_THREADS` tidak diset. Paralelisme dikendalikan eksplisit
per pemanggilan lewat `workers=p` dan `set_num_threads(p)`. Niat TOR —
mencegah baseline "1 core" diam-diam memakai banyak core lewat BLAS — tetap
terpenuhi sepenuhnya, dan diverifikasi dengan `threadpoolctl` (bukan sekadar
membaca variabel lingkungan) di awal setiap sesi pengukuran.

Konsekuensi praktis: **jalankan `python bench/cek_mesin.py` dulu.** Di Linux/WSL2,
`cpu/wall` `scipy.fft` harus naik bersama p; kalau tetap 1,00, periksa
`OMP_NUM_THREADS`. Di Windows, rasio itu memang tidak naik karena paket SciPy-nya
dikompilasi tanpa multithreading FFT (paper Bab III-B). Untuk kernel Numba,
`cpu/wall` harus naik di semua sistem operasi.

## 7. Metodologi pengukuran

| Ketentuan TOR | Implementasi |
|---|---|
| Dua baseline | T₁ absolut = sekuensial murni tercepat; T₁ relatif = kode paralel pada p=1. Keduanya di `results/tables/scaling_*.csv` |
| Thread BLAS dikunci | `src/env_lock.py`, diverifikasi `threadpoolctl` tiap run |
| Warm-up terpisah | Kompilasi JIT Numba, plan ducc/cuFFT, inisialisasi konteks CUDA → kolom `warmup_s` |
| ≥ 5 run | `--runs 5` (minimum dipaksakan di `harness.ukur`) |
| Median + mean ± std | Dihitung ulang dari CSV oleh `make_figures.py` |
| Alat ukur | `time.perf_counter()` (CPU); `cp.cuda.Event` + `synchronize()` (GPU) |
| Karp–Flatt | e = (1/S − 1/p)/(1 − 1/p) per p, dibandingkan hukum Amdahl |
| Telusur angka | Satu baris CSV = satu run; tidak ada agregat yang disimpan mentah |

Setiap baris CSV juga merekam frekuensi CPU yang dilaporkan psutil saat itu.

### Catatan p = 8

Laptop 1 memiliki 6 core fisik dan 12 core logis, sehingga p = 8 melebihi jumlah
core fisiknya (berlabel `SMT`). Laptop 2 memiliki 8 core fisik, sehingga p = 8
berlabel `core fisik`. `bench/cek_mesin.py` mencetak label `core fisik` / `SMT` /
`OVERSUBSCRIBED` untuk tiap p. Pada mesin dengan core logis kurang dari 8,
`cap_numba_threads()` menaikkan plafon `NUMBA_NUM_THREADS` supaya p = 8 tetap bisa
dijalankan.

## 8. Lingkungan

| Butir | Mesin CPU (utama) | GPU (Colab) |
|---|---|---|
| Model CPU / GPU | AMD Ryzen 5 7540U (Zen 4) | NVIDIA Tesla T4 (cc 7.5, 40 SM) |
| Core fisik / logis | 6 / 12 | — |
| RAM / VRAM | 15.3 GB | 14.56 GB (dari 16 GB kartu T4) |
| Clock GPU / memori | — | 1590 MHz / 5001 MHz, bus 256-bit (BW teoretis 320.1 GB/s) |
| OS | Windows 11 (build 10.0.26300), tanpa WSL2 | Linux 6.6.159+ (Google Colab) |
| Python | 3.13.9 | 3.13.18 |
| Status GIL | aktif (GIL on) | aktif (GIL on) |
| numpy / scipy / numba | 2.5.5 / 1.18.1 / 0.68.1 | numpy 2.4.6 / cupy 14.0.1 (CUDA runtime 13.0) |
| Mode daya & charger | **Utama:** Best performance, energy saver mati, charger tercolok. **Pembanding:** Balanced, energy saver aktif (dibaca setelah pengukuran) | — (terkelola Google) |
| Frekuensi CPU (psutil) | Utama: 3201 MHz di semua run. Pembanding: 2489–3201 MHz (2489 MHz di semua run FFT) | — |
| Thermal throttling | tidak diukur: psutil di Windows tidak melaporkan clock boost | clock, suhu, dan alasan pembatasan clock dicatat dengan nvidia-smi (`results/gpu_tambahan/`) |

> Perbandingan CPU (laptop) dan GPU (Colab) adalah **lintas mesin**. TOR Bagian 2
> mengizinkannya untuk Topik A asalkan spesifikasi keduanya dilaporkan lengkap.
> **Angka CPU dari Colab tidak dipakai sama sekali.**

> **Catatan label CSV.** Kolom `thread_lock` di `results/arsip_energy_saver/cpu_20261221T090635Z.csv`
> bertuliskan `OMP/OPENBLAS/MKL=1`. Label itu ditulis mati di kode versi lama dan
> keliru: saat run tersebut `lock_threads(1)` mengunci BLAS ke 1 dan **menghapus**
> `OMP_NUM_THREADS` sebelum NumPy diimpor (lihat `src/env_lock.py`). CSV mentah
> tidak diubah; versi kode sekarang menulis label dari konfigurasi yang berlaku.

**Laptop 2 (replikasi CPU, bukan sumber angka utama):** AMD Ryzen 7 7730U, 8 core
fisik / 16 logis, RAM 15,4 GB (7,4 GB di WSL2), Windows 11 build
10.0.26300 dan WSL2 (Linux 6.18, Ubuntu 24.04), Python 3.13.9 (GIL aktif), numpy
2.5.5 / scipy 1.18.1 / numba 0.68.1, Best performance, energy saver mati, charger
tercolok. Rincian: `results/antar_mesin/*/info_mesin_*.json`.

### Temuan khusus mesin ini

Data utama: `results/raw/cpu_20261221T142727Z.csv` (Best performance) dan
`results/raw/gpu_colab_20261221T234257Z.csv`. Data pembanding mode energy saver
ada di `results/arsip_energy_saver/` dan **sengaja tidak** berada di
`results/raw/`, supaya tidak tercampur saat agregasi.

- **scipy.fft(workers=p) tidak scaling** di mesin ini (S(p) 0,68–1,19 untuk FFT
  1-D dan STFT), di kedua mode daya. `bench/uji_omp.py` menunjukkan hal yang sama
  di empat konfigurasi penguncian thread, jadi penyebabnya bukan penguncian.
  Penyebabnya: paket SciPy 1.18.1 untuk Windows dikompilasi tanpa multithreading
  FFT (`scipy/fft/_duccfft/meson.build`, `DUCC0_NO_LOWLEVEL_THREADING`).
- **Korelasi Numba prange scaling**: S(8) = 3,05–3,41, E(2) 0,94–1,00 untuk
  N >= 10^5. Karp–Flatt pada p = 8 seragam 0,19–0,23.
- **Algoritma vs paralelisme (H3)**: direct paralel mengalahkan korelasi FFT
  sekuensial hanya untuk N <= 10^5: mulai p = 4 pada N = 10^5 dan pada p = 8 untuk
  N = 10^4. Untuk N >= 10^6, jumlah thread yang dibutuhkan 14,1–33,4, melebihi 12 core
  logis (dihitung dari e terukur dengan rumus Karp–Flatt, bukan diukur langsung).
- **Break-even GPU (pengukuran utama, transfer pageable)**: FFT 1-D antara 10^4 dan 10^5; korelasi antara 10^5 dan
  10^6; STFT tidak tercapai sampai 10^7 (CPU tetap 1,7–10,4x lebih cepat).
- **Memori pinned (uji kedua)**: titik impas FFT 1-D tetap; STFT turun ke antara
  10^5 dan 10^6 (GPU hanya 1,03× dan 1,05× lebih cepat bila data harus disalin dulu ke buffer pinned);
  korelasi di GPU sudah unggul mulai 10^4 bahkan dengan pageable, pada sesi
  dengan clock GPU yang lebih tinggi daripada pengukuran utama.
- **Laptop kedua**: `scipy.fft` juga datar di Windows, tetapi scaling di WSL2
  (S terbaik FFT 1-D 2,46 dan STFT 1,77 pada N = 10^6). H2 didukung sebagian:
  selisihnya tidak konsisten di ukuran lain. H3 bergantung pada mesin: di laptop 2
  dengan Windows, direct paralel menang pada N = 10^7 (S_abs(8) = 1,37).
- **Mode daya**: energy saver membuat kernel CPU 1,3–2,1x lebih lambat pada N = 10^7, tetapi
  menaikkan S(8) korelasi dari 3,41 ke 4,78, sehingga kesimpulan H3 berubah.
- Seluruh 34 tes kebenaran lolos; rel_err 1,2e-7 sampai 2,9e-7 (ambang 1e-4).

## 9. Keterbatasan

- CPU dan GPU diukur di mesin berbeda (diizinkan TOR Bagian 2 untuk Topik A).
- Pengukuran GPU utama memakai memori *pageable* dengan clock SM tercatat 585–1590 MHz,
  sehingga titik impas STFT dan korelasinya berlaku untuk kondisi itu.
  Uji pinned membandingkan GPU dengan waktu CPU dari sesi lain.
- Sinyal utama sintetis. Frame RadioML 2016.10A dirangkai menjadi aliran hanya
  untuk benchmark korelasi; tangkapan SDR nyata belum diuji.
- Mode daya pengukuran pembanding (energy saver) dibaca setelah pengukuran,
  bukan direkam otomatis oleh harness.
- Hash `frames_sintetis_N2x128.npz` berbeda antara laptop 1 dan Colab, tetapi berkas itu
  tidak dipakai dalam benchmark. Hash aliran `iq_stream_10M_complex64.npy` yang dipakai identik di semua mesin.
- Colab T4 dibagi bersama pengguna lain; simpangan baku antar-run dan clock GPU dilaporkan.
- Pengukuran utama di Windows tanpa WSL2; hanya laptop kedua yang diukur di WSL2. TOR menyarankan Linux/WSL2, tetapi Topik A tidak
  mewajibkan klaster fisik sehingga tidak ada kebutuhan MPI/Ray multi-node.

## 10. Penggunaan AI (TOR Bagian 8 butir D)

Bagian ini ringkasan. Daftar lengkap bantuan AI per berkas ada di `AI_USAGE.md`;
pernyataannya juga ada di akhir paper.

**Dari kelompok:** gagasan penelitian, penjelasan penyebab, jawaban hipotesis, dan penyuntingan
kalimat paper, serta seluruh pengukuran di dua laptop dan Google Colab. Semua angka hasil
eksperimen berasal dari log CSV pengukuran tersebut; tidak ada angka yang dibuat atau diubah oleh AI.

**Dibantu AI (Claude):**

- **Kode** yang tidak disediakan dosen: kerangka repositori, harness pengukuran, uji
  kebenaran, notebook Colab, serta skrip tabel dan grafik.
- **Teks:** membantu menyusun dan menyempurnakan teks paper dan Design Brief berdasarkan
  gagasan, penjelasan, dan data kelompok.
- **Rancangan dan penelusuran:** protokol uji pinned kedua, uji transfer tambahan,
  replikasi di laptop kedua, diagram arsitektur, serta penelusuran jalur transfer CuPy
  dan konfigurasi SciPy dari kode sumbernya.

Data primer institusi tidak dipakai di Topik A. Setiap anggota bertanggung jawab memahami
dan mampu menjelaskan seluruh kode dan hasil.

## 11. Sitasi

- T. J. O'Shea and N. West, "Radio Machine Learning Dataset Generation with GNU
  Radio," *Proc. GNU Radio Conference*, 2016. Dipakai untuk uji korelasi tambahan (Bab III-H).
- D. I. Putra and D. Yolanda, "download_verified_datasets.py: paket data
  terverifikasi Proyek Akhir Sistem Paralel," versi 2.0.0, Desember 2026.
  Data sintetis Topik A, seed 2026 (dicatat di
  `verified/topik_a/dataset_manifest.json`).
