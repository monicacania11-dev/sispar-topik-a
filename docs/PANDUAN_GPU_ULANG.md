# Panduan: Benchmark GPU Ulang (Colab) dan Uji RadioML

Bagian A dan B sudah dikerjakan pada 21 Desember 2026; panduan ini disimpan sebagai catatan langkahnya.
Bagian B (RadioML) membutuhkan unduhan dataset (berkas `RML2016.10a_dict.pkl` di dalamnya 640.919.653 byte).
Teks di dalam kotak kode adalah perintah yang disalin ke PowerShell satu per satu.

---

## 0. Pasang berkas baru di laptop (sekali)

Simpan `pembaruan_gpu_radioml.zip` di folder Downloads, lalu:

```
cd "C:\Users\hp\Downloads\PROJECT PEMPAR\sispar-topik-a"
```

```
Expand-Archive -Path "C:\Users\hp\Downloads\pembaruan_gpu_radioml.zip" -DestinationPath . -Force
```

```
.venv\Scripts\Activate.ps1
```

Isinya: notebook Colab versi 2, `src/radioml.py`, `bench/bench_radioml.py`, dan panduan ini.

---

## A. Benchmark GPU ulang di Google Colab

Yang berubah di notebook versi 2:
- 2 run pemanasan (dicatat sebagai `warmup_s`), lalu **5 run penstabil** yang tidak dicatat, lalu **10 run terukur**.
- Clock SM, clock memori, suhu, daya, dan alasan pembatasan clock GPU dicatat sebelum dan sesudah tiap kernel.
- Bagian baru **6b. Profil memori GPU**.

### A1. Jalankan di Colab

1. Buka colab.research.google.com, pilih **File → Upload notebook**, lalu pilih
   `notebooks\colab_gpu_topik_a.ipynb` dari folder proyek.
2. Pilih **Runtime → Change runtime type → T4 GPU → Save**.
3. Jalankan sel satu per satu dari atas (klik sel, tekan **Shift + Enter**):
   - Bagian 1: cek GPU. Pastikan tertulis **Tesla T4**.
   - Bagian 2: klik **Choose Files**, pilih `data/download_verified_datasets.py`
     dan `verified\topik_a\dataset_manifest.json`.
   - Bagian 3: harus muncul **BIT-IDENTIK**.
   - Bagian 4, 5: harus muncul **LOLOS** pada uji kernel korelasi.
   - Bagian 6: benchmark. Jangan tutup tab sampai selesai.
   - Bagian 6b: profil memori GPU.
   - Bagian 7: mengunduh 4 berkas: `gpu_colab_*.csv`, `gpu_info_*.json`, `gpu_kondisi_*.csv`,
     `gpu_memori_*.csv`. Kalau browser bertanya soal unduhan banyak berkas, pilih **Allow**.
4. Jangan tutup Colab dulu kalau akan mengerjakan Bagian B (RadioML GPU memakai sesi yang sama).

### A2. Pasang hasilnya di laptop

Data GPU lama dipindahkan ke arsip lebih dulu. Ini wajib: skrip analisis menggabungkan **semua**
`gpu_*.csv` di `results\raw\`, jadi data lama dan baru tidak boleh bercampur.

```
New-Item -ItemType Directory -Force results\arsip_gpu_v1, results\gpu_tambahan
```

```
Move-Item results\raw\gpu_colab_20261221T094604Z.csv, results\raw\gpu_info_20261221T094604Z.json results\arsip_gpu_v1\
```

Pindahkan berkas **terbaru** dari Downloads (perintah ini hanya mengambil satu berkas terbaru per jenis):

```
Get-ChildItem "C:\Users\hp\Downloads\gpu_colab_*.csv" | Sort-Object LastWriteTime | Select-Object -Last 1 | Move-Item -Destination results\raw\
```

```
Get-ChildItem "C:\Users\hp\Downloads\gpu_info_*.json" | Sort-Object LastWriteTime | Select-Object -Last 1 | Move-Item -Destination results\raw\
```

```
Get-ChildItem "C:\Users\hp\Downloads\gpu_kondisi_*.csv" | Sort-Object LastWriteTime | Select-Object -Last 1 | Move-Item -Destination results\gpu_tambahan\
```

```
Get-ChildItem "C:\Users\hp\Downloads\gpu_memori_*.csv" | Sort-Object LastWriteTime | Select-Object -Last 1 | Move-Item -Destination results\gpu_tambahan\
```

Cek isi folder `results\raw`. Harus ada tepat satu `gpu_colab_` dan satu `gpu_info_`:

```
Get-ChildItem results\raw
```

Bangun ulang tabel dan grafik:

```
python results\make_figures.py
```

```
python results\analisis_lanjut.py
```

Lalu cek angka paper:

```
python paper\pembangun_docx\cek_angka.py
```

Pada tahap ini hasilnya **TIDAK COCOK** untuk angka GPU, karena paper masih memakai data GPU lama.
Kirim hasilnya ke Claude untuk memperbarui tabel dan teks paper:

```
Compress-Archive -Path results -DestinationPath "C:\Users\hp\Downloads\hasil_gpu_v2.zip" -Force
```

---

## B. Uji korelasi RadioML 2016.10A

Dataset: DeepSig RadioML 2016.10A (O'Shea & West, GNU Radio Conference 2016), lisensi CC BY-NC-SA 4.0.
Frame RadioML (128 sampel per frame, 11 modulasi × 20 SNR) dirangkai menjadi satu aliran 10⁷ sampel.
Di paper, sebut sebagai **"rangkaian frame RadioML 2016.10A untuk keperluan benchmark"**.

### B1. Unduh dan pasang dataset

1. Buka halaman datasets di situs resmi DeepSig (deepsig.ai), unduh **RML2016.10a.tar.bz2**
   ke folder Downloads. Jangan mengambil dari situs cermin (mirror).
2. Ekstrak (Windows 11 sudah punya perintah `tar`):

```
tar -xjf "C:\Users\hp\Downloads\RML2016.10a.tar.bz2" -C "C:\Users\hp\Downloads"
```

3. Pindahkan berkas pickle ke folder data:

```
Move-Item "C:\Users\hp\Downloads\RML2016.10a_dict.pkl" verified\topik_a\
```

4. Pastikan berkasnya ada. Harus muncul `True`:

```
Test-Path verified\topik_a\RML2016.10a_dict.pkl
```

Kalau `False`, ulangi langkah 2 dan 3. **Jangan** menjalankan `freeze --force` dari skrip dosen:
perintah itu menghapus lalu membangun ulang seluruh folder `topik_a`, termasuk berkas RadioML.

5. Pastikan data sintetis dan tes tetap utuh:

```
python data/download_verified_datasets.py verify --topik A --out verified
```

```
python -m pytest tests -q
```

Harus `A=LOLOS` dan `34 passed`.

### B2. Jalankan uji CPU di laptop

Charger tercolok dan mode daya **Best performance**, sama seperti pengukuran utama.

```
python bench\bench_radioml.py
```

Jalan pertama membangun `verified\topik_a\rml_stream_10M_complex64.npy` (80 MB) dan
`rml_stream_info.json`. Setiap baris korelasi harus **LOLOS**. Hasilnya di
`results\radioml\cpu_radioml_*.csv`.

### B3. Jalankan uji GPU di Colab

Di sesi Colab yang sama (setelah Bagian 7 notebook), jalankan **Bagian 8**. Saat diminta,
unggah dua berkas dari `verified\topik_a\`: `rml_stream_10M_complex64.npy` dan `rml_stream_info.json`.
Notebook memeriksa bahwa stream identik dengan laptop, lalu mengunduh `gpu_radioml_*.csv`.

Kalau sesi Colab sudah tertutup, jalankan ulang Bagian 1 sampai 5 saja, lalu langsung Bagian 8.

### B4. Pasang hasil GPU RadioML di laptop

```
Get-ChildItem "C:\Users\hp\Downloads\gpu_radioml_*.csv" | Sort-Object LastWriteTime | Select-Object -Last 1 | Move-Item -Destination results\radioml\
```

Lalu kirim ke Claude:

```
Compress-Archive -Path results\radioml -DestinationPath "C:\Users\hp\Downloads\hasil_radioml.zip" -Force
```

---

Catatan: `RML2016.10a_dict.pkl` dan `rml_stream_10M_complex64.npy` ada di `verified\`, yang sudah
dikecualikan oleh `.gitignore`, sehingga tidak ikut terunggah ke GitHub.
