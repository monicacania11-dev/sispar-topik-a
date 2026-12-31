# Penggunaan AI — Topik A

Kelompok: Monica Cania (2411511003), Aliyah Zahratul Salsa Dira (2411511011)
Alat: Claude (Anthropic)

> Berkas ini disusun dengan bantuan AI berdasarkan isi repositori dan pernyataan kelompok.
>
> **Ringkasan.** Gagasan, penjelasan, dan data berasal dari kelompok. AI terutama membantu menulis
> kode yang tidak disediakan dosen serta menyusun dan menyempurnakan teks berdasarkan gagasan,
> penjelasan, dan data tersebut. Rincian lengkapnya ada di bagian 1 sampai 4.
>
> **Riwayat.** Pada 31 Desember 2026, kolom **Diubah kelompok** untuk teks paper dikoreksi dari
> "Tidak diubah sendiri" menjadi "Kalimat disunting kelompok" berdasarkan pernyataan kelompok.
> Pada hari yang sama, AI menyunting bahasa paper, menambahkan tabel istilah, memperbaiki
> referensi [5], dan memasukkan hasil uji transfer yang diukur kelompok.

## 1. Pembagian peran

| Pekerjaan | Pelaksana |
|---|---|
| Gagasan penelitian, penjelasan penyebab, jawaban hipotesis, dan penyuntingan kalimat paper | Kelompok |
| Menulis kode yang tidak disediakan dosen, notebook, dan skrip analisis | AI (Claude) |
| Menyusun dan menyempurnakan teks berdasarkan gagasan, penjelasan, dan data kelompok; menghimpun pustaka | Dibantu AI (Claude) |
| Merancang uji pinned kedua, uji transfer tambahan, dan replikasi laptop kedua | AI (Claude) |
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
| `notebooks/uji_transfer.py` | Rancangan dan kode uji transfer STFT dan korelasi ditulis AI; dijalankan kelompok di Colab pada 31 Desember 2026 | Tidak diubah sendiri |
| `results/buat_semua.py`, `make_figures.py`, `analisis_lanjut.py`, `fig_mode_daya.py` | Skrip tabel dan grafik ditulis dengan bantuan AI | Tidak diubah sendiri |
| `results/analisis_pinned.py` | Skrip tabel dan grafik uji pinned ditulis AI | Tidak diubah sendiri |
| `bench/run_mesin.py`, `results/bandingkan_mesin.py`, `docs/PANDUAN_LAPTOP_2.md` | Rancangan replikasi, skrip, dan panduan ditulis AI; dijalankan kelompok di laptop kedua | Tidak diubah sendiri |
| `results/**/*.csv` mentah, `gpu_info_*.json`, `results/bukti_tes.txt` | Tidak ada; keluaran skrip di mesin kelompok | Tidak diubah sendiri |
| `results/tables/`, `results/figures/` | Dibuat oleh skrip di atas dari CSV kelompok | Tidak diubah sendiri |
| `paper/Paper_IEEE_Topik_A.docx` / `.pdf` | Penyusunan dan penyempurnaan teks, tabel, gambar, dan tata letak; lihat bagian 3 | Kalimat disunting kelompok; lihat bagian 3 |
| `paper/pembangun_docx/` | Skrip pembangun paper, diagram arsitektur, dan pengecek angka ditulis AI | Tidak diubah sendiri |
| `docs/checkpoint/Checkpoint_1_dan_2_Kelompok10.pdf` | Design Brief dan Bab II disusun dengan bantuan AI; angka pada halaman log dihitung skrip dari CSV kelompok | Tidak diubah sendiri |
| Kerangka paper awal (dihapus dari repositori karena sudah digantikan makalah) | Draf disusun dengan bantuan AI | Tidak diubah sendiri |
| `slide/Slide_Demo_Topik_A.pptx` / `.pdf` | Tata letak dan teks slide disusun AI dari isi paper | Tidak diubah sendiri |
| Video demo (di luar repositori) | Naskah ditulis dan penyuntingan video dibantu AI; rekaman layar, wajah, dan suara dari kelompok | – |
| `README.md`, `AI_USAGE.md`, `docs/PANDUAN_GPU_ULANG.md`, `docs/JALANKAN_DI_WINDOWS.txt` | Teks disusun dengan bantuan AI | Tidak diubah sendiri |
| `data/download_verified_datasets.py`, `docs/dari_dosen/` | Bukan buatan kelompok: berkas dari dosen pengampu | – |

## 3. Paper per bab

| Bagian | Bantuan AI | Diubah kelompok |
|---|---|---|
| Abstrak | Penyusunan dan penyempurnaan teks dari gagasan kelompok | Kalimat disunting kelompok |
| Bab I | Penyusunan dan penyempurnaan teks dari gagasan kelompok; rujukan pustaka dihimpun dengan bantuan AI | Kalimat disunting kelompok |
| Bab II | Penyusunan dan penyempurnaan teks dari kode repositori dan log kelompok | Kalimat disunting kelompok |
| Bab III-A sampai III-H dan III-K | Penyusunan dan penyempurnaan teks dari gagasan dan hasil pengukuran kelompok | Kalimat disunting kelompok; penjelasan penyebab dari kelompok, kecuali penyebab `scipy.fft` di Windows (lihat Bab III-J) |
| Bab III-I (Perbandingan Memori Pinned dan Pageable) | Penyusunan dan penyempurnaan teks; rancangan uji kedua; jalur transfer CuPy dibaca AI dari kode sumber CuPy 14.0.1 | Kalimat disunting kelompok; penjelasan dari kelompok, kecuali jalur transfer CuPy |
| Bab III-J (Replikasi di Laptop Kedua) | Penyusunan dan penyempurnaan teks; rancangan replikasi; penyebab `scipy.fft` datar di Windows ditelusuri AI dari kode sumber dan paket SciPy 1.18.1 | Kalimat disunting kelompok; penjelasan dari kelompok, kecuali penyebab `scipy.fft` di Windows |
| Bab IV | Penyusunan dan penyempurnaan teks dari gagasan kelompok dan hasil Bab III | Kalimat disunting kelompok; jawaban pertanyaan riset dan hipotesis dari kelompok |

Paper memuat satu pernyataan penggunaan AI di bagian akhir, sesuai TOR. Tabel dan grafik data
tidak diberi keterangan, karena datanya berasal dari pengukuran kelompok;
skrip pembuatnya tercantum di bagian 2.

## 4. Catatan uji memori pinned

- Uji pertama (280 run) memberi hasil yang tidak stabil. AI mengusulkan protokol
  kedua, lalu kelompok menjalankannya satu kali (2.160 run).
- Data uji pertama tidak dihapus dan disebut di paper. Tidak ada run yang dibuang.
- Kedua CSV disimpan apa adanya di `results/pinned/`.
