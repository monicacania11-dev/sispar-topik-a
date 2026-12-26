# Panduan Laptop Kedua (Topik A)

Laptop 1 = laptop yang datanya sudah dipakai di paper (Ryzen 5 7540U). Laptop 2 = laptop anggota satunya.
Kedua laptop **tidak perlu disambungkan**. Laptop 2 mengulang eksperimen CPU yang sama, lalu hasilnya dibandingkan.
Bagian GPU (Colab) tidak perlu diulang.

> **Jangan jalankan `bench/run_all.py` di laptop 2.** `make_figures.py` menggabungkan semua CSV di
> `results/raw/`, sehingga data dua laptop akan tercampur dan angka paper rusak. Pakai `bench/run_mesin.py`.

| Langkah | Di mana | Hasil |
|---|---|---|
| 1. Pasang skrip baru | Laptop 1 | skrip ada di GitHub |
| 2. Ukur di Windows | Laptop 2 | `results/antar_mesin/laptop2_windows/` |
| 3. Ukur di WSL2 | Laptop 2 | `results/antar_mesin/laptop2_wsl2/` |
| 4. Simpan ke GitHub | Laptop 2 | commit atas nama pemilik laptop 2 |
| 5. Bandingkan | Laptop 1 | tabel dan grafik dua laptop |

## 1. Laptop 1: pasang skrip baru

Simpan `pembaruan_laptop2.zip` di Downloads, lalu di PowerShell:

```
cd "C:\Users\hp\Downloads\PROJECT PEMPAR\sispar-topik-a"
Expand-Archive -Path "C:\Users\hp\Downloads\pembaruan_laptop2.zip" -DestinationPath . -Force
git add PANDUAN_LAPTOP_2.md bench/run_mesin.py results/bandingkan_mesin.py
git commit -m "Tambah skrip pengukuran laptop kedua"
git push
```

Di GitHub, buka **Settings > Collaborators** pada repositori dan undang akun GitHub pemilik laptop 2.

## 2. Laptop 2: ukur di Windows

**Siapkan laptop:** colok charger, buka Settings > System > Power & battery, pilih **Best performance**,
matikan **Energy saver**, tutup aplikasi lain. Ini harus sama dengan kondisi laptop 1.

Pasang Git dan uv (sekali saja), lalu **tutup dan buka lagi PowerShell**:

```
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
```

Ambil proyek dan pasang Python serta pustaka dengan versi yang sama persis seperti laptop 1:

```
cd $HOME\Documents
git clone https://github.com/monicacania11-dev/sispar-topik-a.git
cd sispar-topik-a
uv sync --python 3.13.9
```

Jalankan. Jangan sentuh laptop sampai muncul **SELESAI** (perkiraan 10-25 menit):

```
.venv\Scripts\python bench\run_mesin.py --nama laptop2 --mode-daya "Best performance, energy saver mati"
```

Yang harus muncul: `[OK] Aliran identik dengan acuan`, `34 passed`, lalu `SELESAI`.
Kalau muncul `[GAGAL]`, kirim tangkapan layarnya ke Claude; angkanya jangan dipakai.

## 3. Laptop 2: ukur lagi di WSL2 (sangat disarankan)

**Alasannya:** SciPy versi Windows dikompilasi tanpa multithreading FFT, jadi `scipy.fft(workers=p)` akan tetap
datar di laptop Windows mana pun yang memakai paket SciPy yang sama. Di Linux/WSL2 fitur itu aktif, sehingga H2 bisa diuji.

PowerShell **sebagai Administrator**, lalu restart laptop:

```
wsl --install -d Ubuntu-24.04
```

Buka aplikasi **Ubuntu**, buat username dan password, lalu:

```
sudo apt update && sudo apt install -y git curl
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.local/bin/env
git clone https://github.com/monicacania11-dev/sispar-topik-a.git
cd sispar-topik-a
uv sync --python 3.13.9
.venv/bin/python bench/run_mesin.py --nama laptop2 --mode-daya "Best performance, energy saver mati"
```

Salin hasilnya ke folder Windows (ganti `NAMA` dengan nama user Windows laptop 2):

```
cp -r results/antar_mesin/laptop2_wsl2 "/mnt/c/Users/NAMA/Documents/sispar-topik-a/results/antar_mesin/"
```

## 4. Laptop 2: simpan ke GitHub

TOR menilai kontribusi antara lain dari riwayat commit, jadi pakai nama dan email GitHub **pemilik laptop 2**:

```
cd $HOME\Documents\sispar-topik-a
git config user.name "NAMA PEMILIK LAPTOP 2"
git config user.email "EMAIL GITHUB PEMILIK LAPTOP 2"
git add results/antar_mesin
git commit -m "Tambah data CPU laptop kedua (Windows dan WSL2)"
git push
```

## 5. Laptop 1: bandingkan

```
git pull
.venv\Scripts\python results\bandingkan_mesin.py
```

Keluaran: `results/tables/mesin_scaling.csv`, `results/tables/mesin_breakeven.csv`, dan
`results/figures/fig_antar_mesin.png`. Lalu kemas untuk dikirim ke Claude:

```
Compress-Archive -Path results\antar_mesin, results\tables\mesin_*.csv, results\figures\fig_antar_mesin.png -DestinationPath "$HOME\Downloads\hasil_dua_laptop.zip" -Force
```

## 6. Cara membaca hasilnya

| Hipotesis | Lihat | Artinya |
|---|---|---|
| H1 | rasio CPU/GPU per N | Ukuran N tempat rasio melewati 1 = titik impas. Sama di dua laptop = kesimpulan lebih kuat; berbeda = titik impas bergantung CPU |
| H2 | S(p) FFT 1-D vs STFT di `laptop2_wsl2` | Baru bisa dijawab bila S(p) naik di WSL2 |
| H3 | S absolut korelasi | Di bawah 1 = mengganti algoritma lebih baik daripada menambah thread |

Untuk pengaruh **perangkat keras**, bandingkan `laptop1_windows` dengan `laptop2_windows`.
Untuk pengaruh **sistem operasi**, bandingkan `laptop2_windows` dengan `laptop2_wsl2`.
Jangan membandingkan laptop 1 Windows langsung dengan laptop 2 WSL2: dua hal berubah sekaligus.

## 7. Yang berubah di paper

1. **Tabel II:** tambah kolom laptop 2 (isi dari `info_mesin_*.json`).
2. **Bab II-A dan II-E:** laptop 1 tetap mesin utama; laptop 2 mesin replikasi; jumlah run diperbarui.
3. **Bab III:** subbab baru "Replikasi di Laptop Kedua" dengan `fig_antar_mesin.png`.
4. **Bab III-B dan Keterbatasan:** kalimat "penyebabnya belum teridentifikasi" untuk `scipy.fft` diganti, misalnya:

   > Penyebabnya ada pada paket SciPy untuk Windows. Berkas `scipy/fft/_duccfft/meson.build` pada SciPy 1.18.1
   > mengaktifkan `DUCC0_NO_LOWLEVEL_THREADING` bila pustaka dikompilasi dengan MinGW GCC di Windows, dan paket
   > Windows x64 yang kami pakai memang dibangun dengan GCC. Akibatnya argumen `workers=p` diterima tetapi tidak membagi pekerjaan.

   Rujukan: kode sumber SciPy v1.18.1, `github.com/scipy/scipy`.
5. **Istilah:** SciPy 1.18 memakai **ducc**, bukan lagi pocketfft. Perbaiki sebutan pocketfft di README dan komentar kode.
6. **README bagian 3a dan 8:** tambah laptop 2.
