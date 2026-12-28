# Penggunaan AI — Topik A

Kelompok: Monica Cania (2411511003), Aliyah Zahratul Salsa Dira (2411511011)
Alat: Claude (Anthropic)

> Berkas ini disusun ulang oleh AI pada 25 Desember 2026 dari isi repositori,
> keterangan AI di paper, dan keterangan kelompok. Kolom **Diubah kelompok** diisi
> berdasarkan pernyataan kelompok: berkas tidak disunting atas inisiatif sendiri,
> dan perubahan yang dilakukan kelompok mengikuti arahan AI.
> Bagian tentang laptop kedua ditambahkan AI pada 26 Desember 2026.

## 1. Pembagian peran

| Pekerjaan | Pelaksana |
|---|---|
| Menulis kode, notebook, skrip analisis, dan draf teks | AI (Claude) |
| Menjalankan seluruh pengukuran di laptop dan Google Colab | Kelompok |
| Angka hasil eksperimen | Log CSV dari mesin kelompok; AI tidak membuat atau mengubah data |
| Pencocokan angka paper dengan CSV | `paper/pembangun_docx/cek_angka.py` (ditulis AI, dijalankan juga oleh kelompok) |
| Memahami dan mempertanggungjawabkan kode serta hasil | Kedua anggota |

## 2. Rincian per berkas

| Berkas | Bagian yang dibantu AI | Diubah kelompok |
|---|---|---|
| `src/*.py` | Kode ditulis dengan bantuan AI | Tidak diubah sendiri |
| `tests/test_correctness.py` | Kode uji ditulis dengan bantuan AI | Tidak diubah sendiri |
| `bench/*.py` | Harness dan skrip pengukuran ditulis dengan bantuan AI; dijalankan kelompok | Tidak diubah sendiri |
| `notebooks/colab_gpu_topik_a.ipynb` | Kode dan teks sel ditulis dengan bantuan AI; dijalankan kelompok di Colab | Tidak diubah sendiri; dua perbaikan bug di sel Colab dilakukan sesuai arahan AI |
| `notebooks/uji_pinned_v2.py` | Protokol dan kode uji pinned kedua dirancang dan ditulis AI; dijalankan kelompok di Colab | Tidak diubah sendiri |
| `results/buat_semua.py`, `make_figures.py`, `analisis_lanjut.py`, `fig_mode_daya.py` | Skrip tabel dan grafik ditulis dengan bantuan AI | Tidak diubah sendiri |
| `results/analisis_pinned.py` | Skrip tabel dan grafik uji pinned ditulis AI | Tidak diubah sendiri |
| `bench/run_mesin.py`, `results/bandingkan_mesin.py`, `docs/PANDUAN_LAPTOP_2.md` | Rancangan replikasi, skrip, dan panduan ditulis AI; dijalankan kelompok di laptop kedua | Tidak diubah sendiri |
| `results/**/*.csv` mentah, `gpu_info_*.json`, `results/bukti_tes.txt` | Tidak ada; keluaran skrip di mesin kelompok | Tidak diubah sendiri |
| `results/tables/`, `results/figures/` | Dibuat oleh skrip di atas dari CSV kelompok | Tidak diubah sendiri |
| `paper/Paper_IEEE_Topik_A.docx` / `.pdf` | Draf teks, tabel, gambar, dan tata letak; lihat bagian 3 | Tidak diubah sendiri |
| `paper/pembangun_docx/` | Skrip pembangun paper, diagram arsitektur, dan pengecek angka ditulis AI | Tidak diubah sendiri |
| `docs/checkpoint/Checkpoint_1_dan_2_Kelompok10.pdf` | Draf Design Brief dan Bab II disusun dengan bantuan AI; angka pada halaman log dihitung skrip dari CSV kelompok | Tidak diubah sendiri |
| Kerangka paper awal (dihapus dari repositori karena sudah digantikan makalah) | Draf disusun dengan bantuan AI | Tidak diubah sendiri |
| `slide/Slide_Demo_Topik_A.pptx` / `.pdf` | Tata letak dan teks slide disusun AI dari isi paper | Tidak diubah sendiri |
| Video demo (di luar repositori) | Naskah ditulis dan penyuntingan video dibantu AI; rekaman layar, wajah, dan suara dari kelompok | – |
| `README.md`, `AI_USAGE.md`, `docs/PANDUAN_GPU_ULANG.md`, `docs/JALANKAN_DI_WINDOWS.txt` | Teks disusun dengan bantuan AI | Tidak diubah sendiri |
| `data/download_verified_datasets.py`, `docs/dari_dosen/` | Bukan buatan kelompok: berkas dari dosen pengampu | – |

## 3. Paper per bab

| Bagian | Bantuan AI | Diubah kelompok |
|---|---|---|
| Abstrak | Draf teks | Tidak diubah sendiri |
| Bab I | Draf teks; rujukan pustaka dihimpun dengan bantuan AI | Tidak diubah sendiri |
| Bab II | Draf teks dari kode repositori dan log kelompok | Tidak diubah sendiri |
| Bab III-A sampai III-H dan III-K | Draf pembahasan dari hasil pengukuran kelompok | Tidak diubah sendiri |
| Bab III-I (Pinned vs Pageable) | Draf teks dan rancangan uji kedua; jalur transfer CuPy dibaca AI dari kode sumber CuPy 14.0.1 | Tidak diubah sendiri |
| Bab III-J (Replikasi di Laptop Kedua) | Draf teks dan rancangan replikasi; penyebab `scipy.fft` datar di Windows ditelusuri AI dari kode sumber dan paket SciPy 1.18.1 | Tidak diubah sendiri |
| Bab IV | Draf teks dari hasil Bab III | Tidak diubah sendiri |

Paper memuat satu pernyataan penggunaan AI di bagian akhir, sesuai TOR. Tabel dan grafik data
tidak diberi keterangan, karena datanya berasal dari pengukuran kelompok;
skrip pembuatnya tercantum di bagian 2.

## 4. Catatan uji memori pinned

- Uji pertama (280 run) memberi hasil yang tidak stabil. AI mengusulkan protokol
  kedua, lalu kelompok menjalankannya satu kali (2.160 run).
- Data uji pertama tidak dihapus dan disebut di paper. Tidak ada run yang dibuang.
- Kedua CSV disimpan apa adanya di `results/pinned/`.
