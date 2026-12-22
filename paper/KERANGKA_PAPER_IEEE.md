# Kerangka Draf Paper IEEE — Topik A

Target: **IEEE 2 kolom, minimal 8 halaman** (rubrik menyebut 4–6 halaman untuk
kualitas "Sangat Baik"; TOR Bagian 7 menetapkan minimal 8 — penuhi 8).
Tempel isi ini ke `conference-template-a45.docx`.

**Judul usulan**
> Kapan GPU Belum Sepadan: Studi Empiris Break-Even CPU Multi-Core dan GPU
> pada FFT dan Matched Filter Sinyal I/Q

---

## Abstrak (150–200 kata)
Satu kalimat masalah → pendekatan yang dibandingkan → **tiga angka hasil
terkuat** (titik break-even N*, S(p) terbaik, dan rasio algoritmik H3) →
satu kalimat rekomendasi arsitektural. Tulis **paling akhir**.

**Kata kunci:** komputasi paralel, GPU, CuPy, Numba, FFT, matched filter,
pemrosesan sinyal RF, speedup, metrik Karp–Flatt

---

## I. Pendahuluan (~1 halaman)
- **A. Latar belakang.** Penerima RF modern memproses aliran I/Q laju tinggi;
  FFT dan matched filter adalah dua kernel intinya.
- **B. Masalah.** Memilih CPU multi-core atau GPU bukan keputusan yang jelas:
  GPU punya biaya tetap (transfer PCIe, peluncuran kernel, plan cuFFT) yang
  tidak bergantung N.
- **C. Hipotesis.** H1, H2, H3 dari Design Brief — tulis sebagai kalimat yang
  dapat difalsifikasi, bukan harapan.
- **D. Kontribusi.** Empat butir:
  1. Karakterisasi break-even CPU vs GPU untuk dua kernel pada N = 10⁴…10⁷,
     dengan waktu kernel dan transfer dipisahkan.
  2. Perbandingan dua mekanisme paralelisasi FFT (di dalam transform vs
     antar-transform) pada jumlah sampel yang sama.
  3. Demonstrasi terukur bahwa pemilihan algoritma mengalahkan paralelisasi
     pada rentang core yang realistis.
  4. **Perangkap metodologis:** `OMP_NUM_THREADS=1` — yang diminta banyak
     panduan benchmarking — diam-diam menonaktifkan `scipy.fft(workers=p)`.
- **E. Sistematika.**

## II. Metodologi dan Arsitektur (~2 halaman)
- **A. Dataset dan verifikasinya.** Sintetis berseed (seed 2026, skrip v2.0.0);
  SHA-256 di `dataset_manifest.json`; `verify` dijalankan sebelum setiap sesi.
  Nyatakan tegas: **bukan RadioML**.
- **B. Kernel dan implementasi.** Tabel 3×3 dari Design Brief §2. Jelaskan
  `fastmath=False` + akumulator `complex128` → hasil bit-identik untuk semua p.
- **C. Lingkungan.** Tabel lengkap CPU dan GPU (README §8), status GIL, versi
  pustaka dari lock file, mode daya, thermal throttling.
- **D. Protokol pengukuran.** Dua baseline; warm-up terpisah; ≥5 run;
  `perf_counter` vs CUDA Event; satu baris CSV per run.
- **E. Penguncian thread dan perangkap OMP.** Tabel 4-baris README §6, dengan
  `cpu/wall` sebagai bukti. **Ini bagian yang membedakan paper kalian.**
- **F. Kriteria kebenaran.** ε < 1e-4 per N; mengapa `np.allclose` ditolak,
  dengan angka dari `test_allclose_menolak_hasil_yang_benar`.

## III. Hasil dan Pembahasan (~3–4 halaman)

> **Formula wajib (TOR Bagian 7).** Setiap grafik dibahas dengan tiga
> pertanyaan **berurutan**. Jangan gabungkan. Penyebab harus didukung
> pengukuran, bukan dugaan.
>
> 1. **Apa polanya?** — deskripsi angka.
> 2. **Apa penyebab teknisnya, dan apa buktinya?** — sebut metrik pendukung:
>    Karp–Flatt, cpu/wall, rasio transfer, frekuensi CPU, std antar-run.
> 3. **Apa rekomendasi arsitekturalnya?** — kalimat yang bisa ditindaklanjuti.

| Gambar | Sumber | Fokus pembahasan |
|---|---|---|
| 1 | `fig_kriteria_kebenaran.png` | ε per N vs ambang; tempatkan **di awal** — tanpa ini angka performa tidak sah |
| 2 | `fig_waktu_vs_N_fft.png` | Waktu vs N log–log, FFT 1-D |
| 3 | `fig_waktu_vs_N_stft.png` | Idem, STFT ter-batch → uji H2 |
| 4 | `fig_speedup_fft.png`, `fig_speedup_stft.png` | S(p) dan E(p) vs ideal |
| 5 | `fig_karp_flatt_*.png` | e(p) naik atau tetap? vs prediksi Amdahl |
| 6 | `fig_waktu_vs_N_corr.png` | direct vs FFT vs prange → uji H3 |
| 7 | `fig_breakeven_gpu_*.png` | Titik break-even ditandai → uji H1 |
| 8 | `fig_rincian_gpu_*.png` | Porsi kernel vs H2D/D2H → jawab "komponen apa yang dominan" |

**Sub-bab yang disarankan**
- A. Validasi kriteria kebenaran
- B. Strong scaling CPU dan analisis fraksi serial
  → *e yang NAIK bersama p bukan fraksi serial tetap: itu overhead yang tumbuh.
  Bedakan keduanya secara eksplisit — ini yang dinilai pada rubrik Analisis.*
- C. Dua mekanisme paralelisasi FFT (H2)
- D. Break-even CPU vs GPU dan anatomi biaya tetap (H1)
  → *Pada N kecil, berapa persen waktu total habis di transfer? Ekstrapolasi:
  pada N berapa kernel mulai mendominasi?*
- E. Kapan paralelisme tidak menguntungkan (H3)
  → *S_absolut < 1 untuk direct paralel: butuh berapa core agar direct paralel
  menyamai FFT sekuensial? Jawab dengan ekstrapolasi dari e Karp–Flatt.*
- F. Pengaruh penguncian thread terhadap validitas pengukuran

## IV. Kesimpulan dan Keterbatasan (~0,75 halaman)
- Jawab H1, H2, H3 satu per satu dengan **angka**, bukan kata sifat.
- Rekomendasi arsitektural: "di bawah N = …, gunakan …".
- Keterbatasan dari README §9 — tulis sebagai paragraf, bukan daftar.
- Pekerjaan lanjutan: memori pinned, overlap transfer–komputasi dengan stream
  CUDA, batch multi-frame di GPU, SDR nyata.

## Pernyataan Penggunaan AI
Salin dari README §10.

## Referensi (minimal 12)
Wajib ada: sitasi dataset; dokumentasi/paper pocketfft, Numba, CuPy;
Amdahl (1967); Karp & Flatt (1990); 3–4 paper pemrosesan sinyal RF pada GPU.

---

## Catatan penulisan
- **Jangan menulis angka apa pun dari ingatan.** Semua dari
  `results/tables/scaling_semua.csv`.
- Setiap grafik butuh label sumbu **dengan satuan** dan terbaca saat dicetak
  hitam-putih — bedakan kurva dengan marker, bukan warna saja.
- Lebar gambar 1 kolom (≈3,5 inci) di IEEE. Grafik sudah dibuat pada dpi 200.
- Laporkan median **dan** std; jangan hanya mean.
- Hasil negatif bernilai sama dengan hasil positif asalkan terukur benar dan
  dijelaskan sebabnya (TOR Bagian 1).
