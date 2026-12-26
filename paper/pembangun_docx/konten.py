# -*- coding: utf-8 -*-
"""Isi paper (teks final). Markup: **tebal**, *miring*, `kode`, _{sub}, ^{sup}, [@KUNCI]."""

JUDUL = 'Kapan GPU Belum Sepadan: Studi Empiris Break-Even CPU Multi-Core dan GPU pada FFT dan Matched Filter Sinyal I/Q'

ABSTRAK = ('Pemrosesan aliran sampel I/Q bertumpu pada FFT dan matched filter, dan pilihan antara CPU multi-core dan GPU untuk keduanya tidak selalu jelas karena GPU membawa biaya transfer data. Penelitian '
 'ini mengukur FFT 1-D, STFT ter-batch, dan matched filter pada sinyal sintetis terverifikasi berukuran 10^{4}–10^{7} sampel di dua laptop (6 dan 8 core; SciPy, Numba) dan GPU Tesla T4 (CuPy), '
 'dengan waktu kernel dan transfer diukur terpisah. Untuk FFT 1-D, GPU unggul mulai N antara 10^{4} dan 10^{5}; pada N = 10^{7} kernel cuFFT 54× lebih cepat dari CPU, tetapi waktu ujung-ke-ujung '
 'hanya 2,6× lebih cepat karena 96% waktunya habis untuk transfer memori pageable. Untuk STFT, CPU tetap lebih cepat hingga N = 10^{7} dengan transfer pageable, tetapi dengan memori pinned GPU '
 'unggul mulai N antara 10^{5} dan 10^{6}. Pada rangkaian frame RadioML 2016.10A, semua hasil korelasi lolos kriteria kebenaran dan waktu kernel GPU sama dengan pada sinyal sintetis. Di laptop '
 'utama, matched filter yang diparalelkan dengan Numba mencapai S(8) = 3,41 tetapi tetap kalah dari korelasi berbasis FFT sekuensial pada N ≥ 10^{6}; di laptop kedua, versi paralel justru menang '
 'pada N = 10^{7} (S(8) = 4,50), dan mode daya laptop juga mengubah urutan itu, sehingga pilihan antara mengganti algoritma dan menambah thread bergantung pada mesin. `scipy.fft(workers=p)` tidak '
 'bertambah cepat di Windows pada kedua laptop karena paket SciPy untuk Windows dikompilasi tanpa multithreading FFT; di laptop kedua dengan WSL2, speedup-nya mencapai 2,46×.')

KATA_KUNCI = 'komputasi paralel, GPU, CuPy, Numba, FFT, matched filter, pemrosesan sinyal RF, speedup, metrik Karp–Flatt'

REF = {'CT': 'J. W. Cooley and J. W. Tukey, “An algorithm for the machine calculation of complex Fourier series,” *Mathematics of Computation*, vol. 19, no. 90, pp. 297–301, 1965.',
 'TUR': 'G. L. Turin, “An introduction to matched filters,” *IRE Transactions on Information Theory*, vol. 6, no. 3, pp. 311–329, 1960.',
 'BASH': 'S. Bash, D. Carpman, and D. Holl, “Radar pulse compression using the NVIDIA CUDA SDK,” in *Proc. High Performance Embedded Computing Workshop (HPEC)*, MIT Lincoln Laboratory, 2008.',
 'KIM': 'J. Kim and S. S. Bhattacharyya, “Implementation of a high-throughput low-latency polyphase channelizer on GPUs,” *EURASIP Journal on Advances in Signal Processing*, vol. 2014, art. 141, '
        '2014.',
 'GUN': 'J. Gunther, H. Gunther, and T. Moon, “GPU acceleration of DSP for communication receivers,” in *Proc. 7th GNU Radio Conference*, 2017.',
 'GH': 'C. Gregg and K. Hazelwood, “Where is the data? Why you cannot debate CPU vs. GPU performance without the answer,” in *Proc. IEEE Int. Symp. Performance Analysis of Systems and Software '
       '(ISPASS)*, 2011, pp. 134–144.',
 'LEE': 'V. W. Lee et al., “Debunking the 100X GPU vs. CPU myth: an evaluation of throughput computing on CPU and GPU,” in *Proc. 37th Annual Int. Symp. Computer Architecture (ISCA)*, 2010, pp. '
        '451–460.',
 'NP': 'C. R. Harris et al., “Array programming with NumPy,” *Nature*, vol. 585, pp. 357–362, 2020.',
 'SP': 'P. Virtanen et al., “SciPy 1.0: fundamental algorithms for scientific computing in Python,” *Nature Methods*, vol. 17, pp. 261–272, 2020.',
 'FFTW': 'M. Frigo and S. G. Johnson, “The design and implementation of FFTW3,” *Proceedings of the IEEE*, vol. 93, no. 2, pp. 216–231, 2005.',
 'NB': 'S. K. Lam, A. Pitrou, and S. Seibert, “Numba: a LLVM-based Python JIT compiler,” in *Proc. 2nd Workshop on the LLVM Compiler Infrastructure in HPC (LLVM-HPC)*, 2015.',
 'CP': 'R. Okuta, Y. Unno, D. Nishino, S. Hido, and C. Loomis, “CuPy: a NumPy-compatible library for NVIDIA GPU calculations,” in *Proc. Workshop on Machine Learning Systems (LearningSys), NIPS*, '
       '2017.',
 'NV': 'NVIDIA Corporation, “NVIDIA T4 Tensor Core GPU datasheet,” 2019.',
 'DELL': 'Dell Technologies, “HPC applications performance with Turing,” Knowledge Base article 000130819.',
 'DATA': 'D. I. Putra and D. Yolanda, “download_verified_datasets.py: paket data terverifikasi Proyek Akhir Sistem Paralel,” versi 2.0.0, perangkat lunak, Desember 2026. Data sintetis Topik A, seed '
         '2026.',
 'RML': 'T. J. O’Shea and N. West, “Radio machine learning dataset generation with GNU Radio,” in *Proc. 6th GNU Radio Conference*, 2016.',
 'AMD': 'G. M. Amdahl, “Validity of the single processor approach to achieving large scale computing capabilities,” in *Proc. AFIPS Spring Joint Computer Conference*, 1967, pp. 483–485.',
 'GUS': 'J. L. Gustafson, “Reevaluating Amdahl’s law,” *Communications of the ACM*, vol. 31, no. 5, pp. 532–533, 1988.',
 'KF': 'A. H. Karp and H. P. Flatt, “Measuring parallel processor performance,” *Communications of the ACM*, vol. 33, no. 5, pp. 539–543, 1990.',
 'SPS': 'SciPy Developers, “scipy/fft/_duccfft/meson.build,” kode sumber SciPy versi 1.18.1, 2026. [Daring]. Tersedia: github.com/scipy/scipy'}

W = 4880

TABEL = {'env': {'judul': 'Lingkungan Pengukuran',
         'lebar': [860, 1350, 1370, 1300],
         'kepala': ['Butir', 'Laptop 1 (CPU utama)', 'Laptop 2 (replikasi)', 'GPU (Google Colab)'],
         'isi': [['Perangkat', 'AMD Ryzen 5 7540U (Zen 4), 6 core fisik / 12 logis', 'AMD Ryzen 7 7730U, 8 core fisik / 16 logis', 'NVIDIA Tesla T4, cc 7.5, 40 SM'],
                 ['Memori', 'RAM 15,3 GB', 'RAM 15,4 GB (7,4 GB terlihat di WSL2)', 'VRAM 14,56 GB tersedia; bus 256-bit; 320,1 GB/s teoretis'],
                 ['Sistem operasi', 'Windows 11 (10.0.26300), tanpa WSL2', 'Windows 11 (10.0.26300) dan WSL2 (Linux 6.18, Ubuntu 24.04)', 'Linux 6.6 (Google Colab)'],
                 ['Python', '3.13.9, GIL aktif', '3.13.9, GIL aktif', '3.13.18, GIL aktif'],
                 ['Pustaka', 'NumPy 2.5.5, SciPy 1.18.1, Numba 0.68.1', 'NumPy 2.5.5, SciPy 1.18.1, Numba 0.68.1', 'NumPy 2.4.6, CuPy 14.0.1, CUDA runtime 13.0'],
                 ['Daya dan clock',
                  'Utama: Best performance, energy saver mati, charger tercolok; psutil 3201 MHz. Pembanding: Balanced, energy saver aktif; psutil 2489–3201 MHz',
                  'Best performance, energy saver mati, charger tercolok; psutil 2000 MHz (Windows), 1996 MHz (WSL2)',
                  'dikelola Google Colab']]},
 'impl': {'judul': 'Implementasi yang Dibandingkan',
          'lebar': [1000, 1360, 1260, 1260],
          'kepala': ['Kernel', 'Sekuensial (T_{1} absolut)', 'Paralel CPU', 'GPU'],
          'isi': [['FFT 1-D', 'numpy.fft.fft', 'scipy.fft.fft, workers = p', 'cupy.fft.fft'],
                  ['STFT, L = 1024', 'numpy.fft.fft, axis = 1', 'scipy.fft.fft, axis = 1, workers = p', 'cupy.fft.fft, axis = 1'],
                  ['Matched filter, M = 128', 'direct O(N·M) dan berbasis FFT O(N log N)', 'Numba prange, direct', 'ElementwiseKernel, direct']]},
 'be': {'judul': 'CPU Tercepat vs GPU Ujung-ke-Ujung (Median, ms; Rasio = CPU/GPU)',
        'lebar': [520, 1450, 1450, 1460],
        'kepala': ['N', 'FFT 1-D: CPU / GPU (rasio)', 'STFT: CPU / GPU (rasio)', 'Korelasi: CPU / GPU (rasio)'],
        'isi': [['10^{4}', '0,0342 / 0,166 (0,21)', '0,0204 / 0,212 (0,10)', '0,372 / 0,473 (0,79)'],
                ['10^{5}', '0,657 / 0,486 (1,35)', '0,166 / 0,488 (0,34)', '3,71 / 3,83 (0,97)'],
                ['10^{6}', '9,78 / 3,67 (2,66)', '2,86 / 7,13 (0,40)', '29,3 / 15,0 (1,95)'],
                ['10^{7}', '135 / 52,7 (2,56)', '30,0 / 50,3 (0,60)', '298 / 170 (1,75)']],
        'catatan': 'CPU tercepat dipilih dari semua implementasi dan semua p (mode Best performance); untuk korelasi: Numba p = 8 di N ≤ 10^{5}, FFT sekuensial di N ≥ 10^{6}. Rasio > 1 berarti GPU '
                   'lebih cepat.'},
 'kf': {'judul': 'Ekstrapolasi Karp–Flatt untuk Korelasi Direct Paralel',
        'lebar': [560, 760, 760, 900, 760, 1140],
        'kepala': ['N', 'e (p = 8)', 'S(∞) = 1/e', 'S_{rel} dibutuhkan', 'p^{*}', 'S_{abs} terukur p = 4 / 8'],
        'isi': [['10^{4}', '0,231', '4,32', '2,37', '4,03', '0,83 / 1,29'],
                ['10^{5}', '0,223', '4,48', '2,46', '4,23', '1,27 / 1,27'],
                ['10^{6}', '0,229', '4,37', '3,97', '33,4', '0,68 / 0,77'],
                ['10^{7}', '0,192', '5,20', '4,00', '14,1', '0,68 / 0,85']],
        'catatan': 'S_{rel} dibutuhkan = speedup relatif agar S_{abs} = 1; p^{*} dihitung dengan (3).'},
 's_fft': {'judul': 'Speedup Relatif S(p) scipy.fft(workers = p)',
           'lebar': [700, 700, 700, 700, 693, 693, 694],
           'kepala': ['N', 'FFT S(2)', 'FFT S(4)', 'FFT S(8)', 'STFT S(2)', 'STFT S(4)', 'STFT S(8)'],
           'isi': [['10^{4}', '1,059', '1,094', '1,075', '0,682', '0,696', '0,675'],
                   ['10^{5}', '1,137', '1,186', '1,050', '0,826', '0,870', '1,078'],
                   ['10^{6}', '1,046', '1,058', '1,049', '1,001', '1,118', '1,122'],
                   ['10^{7}', '0,975', '0,998', '0,989', '0,977', '1,037', '0,981']]},
 's_corr': {'judul': 'Strong Scaling Korelasi Direct dengan Numba prange',
            'lebar': [400, 220, 640, 1220, 600, 600, 600, 600],
            'kepala': ['N', 'p', 'Median (ms)', 'Rata-rata ± std (ms)', 'S_{rel}', 'E', 'e', 'S_{abs}'],
            'isi': [['10^{4}', '1', '1,14', '1,14±0,01', '1,000', '1,000', '–', '0,422'],
                    ['', '2', '0,83', '0,80±0,13', '1,376', '0,688', '0,453', '0,581'],
                    ['', '4', '0,58', '0,58±0,02', '1,960', '0,490', '0,347', '0,827'],
                    ['', '8', '0,37', '0,37±0,01', '3,055', '0,382', '0,231', '1,289'],
                    ['10^{5}', '1', '11,59', '11,58±0,07', '1,000', '1,000', '–', '0,407'],
                    ['', '2', '5,80', '5,87±0,13', '1,998', '0,999', '0,001', '0,813'],
                    ['', '4', '3,72', '4,35±0,97', '3,116', '0,779', '0,095', '1,269'],
                    ['', '8', '3,71', '3,78±0,14', '3,121', '0,390', '0,223', '1,271'],
                    ['10^{6}', '1', '116,09', '116,22±1,19', '1,000', '1,000', '–', '0,252'],
                    ['', '2', '58,78', '58,90±0,77', '1,975', '0,988', '0,013', '0,498'],
                    ['', '4', '42,99', '50,29±11,17', '2,701', '0,675', '0,160', '0,681'],
                    ['', '8', '37,78', '37,23±2,88', '3,073', '0,384', '0,229', '0,775'],
                    ['10^{7}', '1', '1192,42', '1198,81±23,20', '1,000', '1,000', '–', '0,250'],
                    ['', '2', '634,97', '625,87±21,55', '1,878', '0,939', '0,065', '0,469'],
                    ['', '4', '437,99', '429,83±23,20', '2,723', '0,681', '0,156', '0,680'],
                    ['', '8', '349,68', '357,14±17,01', '3,410', '0,426', '0,192', '0,852']],
            'catatan': 'S_{abs} dihitung terhadap korelasi berbasis FFT sekuensial, implementasi sekuensial tercepat di semua N.'},
 'gpu': {'judul': 'Rincian Waktu GPU (Median 10 Run, ms)',
         'lebar': [760, 620, 860, 860, 860, 920],
         'kepala': ['Kernel', 'N', 'H2D', 'Kernel', 'D2H', 'Total'],
         'isi': [['FFT 1-D', '10^{4}', '0,047', '0,050', '0,041', '0,166'],
                 ['', '10^{5}', '0,174', '0,056', '0,278', '0,486'],
                 ['', '10^{6}', '1,42', '0,338', '3,99', '3,67'],
                 ['', '10^{7}', '21,99', '2,51', '28,65', '52,73'],
                 ['STFT', '10^{4}', '–', '0,026', '–', '0,212'],
                 ['', '10^{5}', '–', '0,038', '–', '0,488'],
                 ['', '10^{6}', '–', '0,111', '–', '7,13'],
                 ['', '10^{7}', '–', '0,726', '–', '50,30'],
                 ['Korelasi', '10^{4}', '–', '0,362', '–', '0,473'],
                 ['', '10^{5}', '–', '2,87', '–', '3,83'],
                 ['', '10^{6}', '–', '11,67', '–', '15,01'],
                 ['', '10^{7}', '–', '115,6', '–', '169,9']],
         'catatan': 'Komponen diukur sebagai skenario terpisah. Tanda – berarti tidak diukur terpisah.'},
 'warm': {'judul': 'Biaya Pemanasan GPU pada Sesi Colab Baru (Kernel Saja, ms)',
          'lebar': [900, 700, 1700, 1580],
          'kepala': ['Kernel', 'N', 'Dua run pemanasan', 'Satu run normal (median)'],
          'isi': [['FFT 1-D', '10^{4}', '62,28', '0,064'],
                  ['', '10^{5}', '1,14', '0,078'],
                  ['', '10^{6}', '1,94', '0,325'],
                  ['', '10^{7}', '12,21', '2,549'],
                  ['STFT', '10^{4}', '175,28', '0,039'],
                  ['', '10^{5}', '0,77', '0,049'],
                  ['', '10^{6}', '3,31', '0,122'],
                  ['', '10^{7}', '8,18', '0,742'],
                  ['Korelasi', '10^{4}', '0,75', '0,346'],
                  ['', '10^{7}', '371,06', '115,82']],
          'catatan': 'Dari run GPU pertama di sesi Colab baru (results/arsip_gpu_v1/). Waktu pemanasan diukur dengan perf_counter setelah sinkronisasi dan mencakup pembuatan plan cuFFT untuk ukuran '
                     'tersebut.'},
 'omp': {'judul': 'Uji Konfigurasi Thread, FFT Ter-batch 4096 × 1024 (Median 7 Run, Mode Best Performance)',
         'lebar': [1580, 800, 800, 1700],
         'kepala': ['Konfigurasi', 'S(2)', 'S(4)', 'cpu/wall (p = 2 / p = 4)'],
         'isi': [['tanpa kunci', '1,01', '1,01', '1,39 / 1,39'],
                 ['BLAS saja', '0,99', '0,99', '1,37 / 1,37'],
                 ['`OMP_NUM_THREADS=1` saja', '1,01', '1,02', '1,40 / 1,40'],
                 ['BLAS + OMP', '1,00', '1,05', '1,31 / 1,38']],
         'catatan': 'Rasio cpu/wall pada workers = 1 sudah 1,31–1,39 di semua konfigurasi.'},
 'pmode': {'judul': 'Pengaruh Mode Daya pada CPU (Median, ms)',
           'lebar': [2080, 1000, 1000, 800],
           'kepala': ['Besaran', 'Energy saver', 'Best perf.', 'Rasio'],
           'isi': [['FFT 1-D SciPy p = 1, N = 10^{7}', '208,2', '135,0', '1,54'],
                   ['STFT SciPy p = 1, N = 10^{7}', '42,2', '31,2', '1,36'],
                   ['Korelasi FFT sekuensial, N = 10^{7}', '579,6', '297,8', '1,95'],
                   ['Korelasi Numba p = 1, N = 10^{7}', '2474,5', '1192,4', '2,08'],
                   ['Korelasi Numba p = 8, N = 10^{7}', '517,7', '349,7', '1,48'],
                   ['S(8) korelasi, N = 10^{7}', '4,78', '3,41', '–'],
                   ['S_{abs}(8) korelasi, N = 10^{7}', '1,12', '0,85', '–'],
                   ['p^{*} korelasi, N = 10^{7}', '6,6', '14,1', '–'],
                   ['Frekuensi psutil (MHz)', '2489–3201', '3201', '–']],
           'catatan': 'Rasio = waktu energy saver / waktu Best performance.'},
 'mem': {'judul': 'Tambahan Memori Puncak CPU (Kelipatan Ukuran Masukan)',
         'lebar': [700, 1100, 560, 560, 560, 560, 840],
         'kepala': ['Kernel', 'Implementasi', 'N = 10^{4}', '10^{5}', '10^{6}', '10^{7}', 'MB, N = 10^{7}'],
         'isi': [['FFT 1-D', 'NumPy', '7,68', '9,77', '9,01', '9,00', '720,1'],
                 ['', 'SciPy, p = 1', '5,32', '4,94', '3,03', '3,01', '240,6'],
                 ['', 'SciPy, p = 8', '5,63', '4,86', '3,03', '3,01', '240,7'],
                 ['STFT', 'NumPy', '5,17', '6,09', '5,01', '5,00', '400,1'],
                 ['', 'SciPy, p = 1', '3,61', '2,15', '2,02', '2,00', '160,1'],
                 ['', 'SciPy, p = 8', '3,61', '2,18', '2,01', '2,00', '160,1'],
                 ['Korelasi', 'direct sekuensial', '3,33', '3,03', '3,00', '3,00', '240,0'],
                 ['', 'FFT sekuensial', '2,97', '2,11', '2,02', '1,81', '144,9'],
                 ['', 'Numba, p = 1', '3,12', '2,01', '2,01', '2,00', '160,1'],
                 ['', 'Numba, p = 8', '3,12', '2,11', '2,01', '2,00', '160,2']],
         'catatan': 'Tambahan = RSS tertinggi selama run dikurangi RSS sesudah masukan dimuat (proses baru per skenario), dibagi ukuran masukan complex64. MB = 10^{6} byte.'},
 'rml': {'judul': 'Korelasi pada Rangkaian Frame RadioML 2016.10A (Median, ms)',
         'lebar': [560, 720, 720, 720, 720, 720, 720],
         'kepala': ['N', 'Direct seq.', 'FFT seq.', 'Numba p = 1', 'Numba p = 8', 'GPU kernel', 'GPU total'],
         'isi': [['10^{4}', '0,631', '0,341', '1,49', '0,555', '0,352', '0,461'],
                 ['10^{5}', '7,02', '7,34', '13,70', '4,10', '3,25', '3,27'],
                 ['10^{6}', '367,4', '35,92', '121,8', '37,92', '12,59', '15,01'],
                 ['10^{7}', '3038,9', '344,0', '1300,8', '353,4', '115,6', '168,7']],
         'catatan': 'CPU: 5 run setelah 1 pemanasan, laptop mode Best performance. GPU: 10 run setelah 2 pemanasan dan 5 penstabil. Sumber: results/radioml/.'},
 'pin': {'judul': 'CPU Tercepat dan GPU Ujung-ke-Ujung menurut Jenis Memori Host (Median 30 Run, ms)',
         'lebar': [760, 420, 720, 760, 760, 700, 760],
         'kepala': ['Kernel', 'N', 'CPU tercepat', 'Pageable', 'Buffer ulang', 'Pinned', 'Pinned + salin'],
         'isi': [['FFT 1-D', '10^{4}', '0,0342', '0,197', '0,191', '0,152', '0,160'],
                 ['', '10^{5}', '0,657', '0,506', '0,496', '0,234', '0,365'],
                 ['', '10^{6}', '9,782', '3,894', '3,849', '1,669', '3,021'],
                 ['', '10^{7}', '135,0', '54,48', '42,25', '15,27', '30,54'],
                 ['STFT', '10^{4}', '0,0204', '0,201', '0,191', '0,144', '0,164'],
                 ['', '10^{5}', '0,166', '0,486', '0,481', '0,226', '0,365'],
                 ['', '10^{6}', '2,856', '3,719', '3,799', '1,397', '2,766'],
                 ['', '10^{7}', '30,04', '52,49', '40,49', '13,35', '28,49'],
                 ['Korelasi', '10^{4}', '0,372', '0,308', '0,298', '0,255', '0,274'],
                 ['', '10^{5}', '3,713', '1,672', '1,700', '1,409', '1,558'],
                 ['', '10^{6}', '29,28', '15,04', '15,24', '12,84', '14,26'],
                 ['', '10^{7}', '297,8', '167,8', '155,5', '128,3', '143,6']],
         'catatan': 'CPU tercepat dari Tabel [$be] (sesi dan mesin berbeda). Pageable: array NumPy baru untuk setiap hasil. Buffer ulang: pageable, array hasil dipakai ulang. Pinned + salin: '
                    'penyalinan data ke buffer pinned ikut diukur. Sumber: results/pinned/.'},
 'mesin_s': {'judul': 'Speedup di Dua Laptop: S(2) / S(4) / S(8) Relatif dan S_{abs}(8)',
             'lebar': [820, 400, 1220, 1220, 1220],
             'kepala': ['Kernel', 'N', 'Laptop 1, Windows', 'Laptop 2, Windows', 'Laptop 2, WSL2'],
             'isi': [['FFT 1-D', '10^{6}', '1,05 / 1,06 / 1,05', '1,06 / 1,09 / 1,08', '1,56 / 2,46 / 2,43'],
                     ['', '10^{7}', '0,98 / 1,00 / 0,99', '1,02 / 1,04 / 1,04', '1,46 / 1,73 / 1,83'],
                     ['STFT', '10^{6}', '1,00 / 1,12 / 1,12', '1,01 / 0,99 / 1,01', '1,54 / 1,73 / 1,77'],
                     ['', '10^{7}', '0,98 / 1,04 / 0,98', '1,02 / 1,02 / 1,02', '1,42 / 1,57 / 1,52'],
                     ['Korelasi', '10^{6}', '1,98 / 2,70 / 3,07', '1,96 / 3,09 / 3,25', '1,78 / 2,99 / 3,11'],
                     ['', '10^{7}', '1,88 / 2,72 / 3,41', '1,83 / 3,26 / 4,50', '1,71 / 2,45 / 3,48'],
                     ['S_{abs}(8)', '10^{4}', '1,29', '0,93', '0,43'],
                     ['', '10^{5}', '1,27', '1,18', '0,77'],
                     ['', '10^{6}', '0,77', '0,98', '0,83'],
                     ['', '10^{7}', '0,85', '1,37', '0,89']],
             'catatan': 'FFT 1-D dan STFT: scipy.fft(workers = p); korelasi: Numba prange. S_{abs}(8) untuk korelasi; nilai > 1 berarti direct paralel lebih cepat dari implementasi sekuensial tercepat. Sumber: '
                        'results/tables/mesin_scaling.csv.'},
 'mesin_be': {'judul': 'Rasio Waktu CPU Tercepat terhadap GPU Ujung-ke-Ujung di Dua Laptop',
              'lebar': [820, 400, 1220, 1220, 1220],
              'kepala': ['Kernel', 'N', 'Laptop 1, Windows', 'Laptop 2, Windows', 'Laptop 2, WSL2'],
              'isi': [['FFT 1-D', '10^{4}', '0,21', '0,23', '0,24'],
                      ['', '10^{5}', '1,35', '1,88', '1,00'],
                      ['', '10^{6}', '2,66', '3,59', '1,32'],
                      ['', '10^{7}', '2,56', '2,97', '2,27'],
                      ['STFT', '10^{4}', '0,10', '0,11', '0,12'],
                      ['', '10^{5}', '0,34', '0,38', '0,44'],
                      ['', '10^{6}', '0,40', '0,50', '0,25'],
                      ['', '10^{7}', '0,60', '0,72', '0,52'],
                      ['Korelasi', '10^{4}', '0,79', '0,85', '0,97'],
                      ['', '10^{5}', '0,97', '1,03', '1,17'],
                      ['', '10^{6}', '1,95', '2,69', '2,83'],
                      ['', '10^{7}', '1,75', '1,71', '2,26']],
              'catatan': 'Rasio > 1 berarti GPU lebih cepat. Waktu GPU dari pengukuran utama (pageable), sama untuk ketiga kolom.'}}

GAMBAR = {'arsitektur': ('ieee:arsitektur.png',
                'Alur eksperimen: pembangkitan dan verifikasi data, eksekusi kernel di CPU dan GPU, uji kebenaran per run, pencatatan CSV, serta agregasi menjadi tabel dan gambar.'),
 'kebenaran': ('fig_kriteria_kebenaran.png', 'Galat relatif maksimum per N untuk setiap kernel dan implementasi, dibandingkan ambang 10^{-4} (garis putus-putus).'),
 'waktu_fft': ('fig_waktu_vs_N_fft.png',
               'Waktu eksekusi FFT 1-D terhadap N (skala log–log): NumPy sekuensial, SciPy dengan p = 4, dan GPU (H2D, kernel, D2H, dan total). Batang galat menunjukkan simpangan baku.'),
 'waktu_stft': ('fig_waktu_vs_N_stft.png', 'Waktu eksekusi STFT ter-batch (frame 1024 titik) terhadap N: NumPy sekuensial, SciPy dengan p = 4, dan GPU (kernel dan total).'),
 'speedup_fft': ('fig_speedup_fft.png', 'Speedup relatif S(p) dan efisiensi E(p) FFT 1-D dengan `scipy.fft(workers=p)`. Garis putus-putus: ideal.'),
 'speedup_stft': ('fig_speedup_stft.png', 'Speedup relatif S(p) dan efisiensi E(p) STFT ter-batch dengan `scipy.fft(workers=p)`.'),
 'speedup_corr': ('fig_speedup_corr.png', 'Speedup relatif S(p) dan efisiensi E(p) korelasi direct dengan Numba `prange`.'),
 'kf_fft': ('fig_karp_flatt_fft.png', 'Kiri: metrik Karp–Flatt e(p) FFT 1-D per N. Kanan: speedup terukur pada N = 10^{7} dibandingkan prediksi Amdahl dari e pada p = 2.'),
 'kf_stft': ('fig_karp_flatt_stft.png', 'Kiri: metrik Karp–Flatt e(p) STFT ter-batch per N. Kanan: speedup terukur pada N = 10^{7} dibandingkan prediksi Amdahl dari e pada p = 2.'),
 'kf_corr': ('fig_karp_flatt_corr.png', 'Kiri: metrik Karp–Flatt e(p) korelasi direct per N. Kanan: speedup terukur pada N = 10^{7} dibandingkan prediksi Amdahl dari e pada p = 2.'),
 'be_fft': ('fig_breakeven_gpu_fft.png', 'FFT 1-D: waktu CPU (sekuensial dan p = 8) dibandingkan GPU (kernel saja dan total dengan transfer). Daerah berarsir menandai titik impas CPU–GPU.'),
 'be_stft': ('fig_breakeven_gpu_stft.png', 'STFT ter-batch: waktu CPU dibandingkan GPU. GPU total tidak memotong kurva CPU dalam rentang uji.'),
 'be_corr': ('fig_breakeven_gpu_corr.png', 'Matched filter: waktu korelasi sekuensial (direct dan FFT), Numba p = 8, dan GPU. Daerah berarsir menandai titik impas CPU–GPU.'),
 'rincian_fft': ('fig_rincian_gpu_fft.png', 'Rincian waktu GPU untuk FFT 1-D: H2D, kernel, dan D2H dalam waktu absolut (kiri) dan sebagai proporsi dari jumlah ketiga komponen (kanan).'),
 'waktu_corr': ('fig_waktu_vs_N_corr.png', 'Waktu korelasi terhadap N: direct sekuensial, berbasis FFT sekuensial, Numba p = 4, dan GPU.'),
 'mode_daya': ('fig_mode_daya.png',
               'Pengaruh mode daya pada korelasi. Kiri: waktu Numba prange pada N = 10^{7} terhadap p; garis putus-putus: korelasi berbasis FFT sekuensial. Kanan: S_{abs} terhadap p untuk N = 10^{5} '
               'dan 10^{7}.'),
 'pinned': ('fig_pinned.png', 'Rasio waktu CPU tercepat terhadap GPU ujung-ke-ujung menurut jenis memori host (median). Di atas garis titik-titik, GPU lebih cepat.'),
 'mesin': ('fig_antar_mesin.png', 'Speedup relatif S(p) pada N = 10^{7} di dua laptop. `scipy.fft` hanya scaling di WSL2; korelasi Numba scaling di ketiga lingkungan.')}

ISI = [('h1', 'Pendahuluan'),
 ('h2', 'Latar Belakang'),
 ('p',
  'Penerima radio modern, terutama penerima berbasis perangkat lunak (*software-defined radio*), mengubah sinyal analog menjadi aliran sampel kompleks I/Q dengan laju jutaan sampel per detik. Dua '
  'operasi yang paling sering dijalankan terhadap aliran ini adalah transformasi Fourier cepat (FFT) untuk analisis spektrum [@CT] dan matched filter, yaitu korelasi dengan sinyal acuan, untuk '
  'deteksi dan sinkronisasi [@TUR]. Keduanya berskala dengan panjang sinyal, sehingga pada laju sampel tinggi keduanya menjadi kandidat alami untuk diparalelkan, baik di CPU multi-core maupun di '
  'GPU.'),
 ('h2', 'Penelitian Terkait'),
 ('p',
  'GPU sudah lama dipakai untuk pemrosesan sinyal radio. Bash dkk. [@BASH] membandingkan FFT 1-D dan 2-D di GPU melalui cuFFT dengan implementasi CPU multi-core berbasis FFTW, lalu memakai hasilnya '
  'untuk pulse compression radar, yaitu matched filter dalam domain frekuensi. Kim dan Bhattacharyya [@KIM] merancang channelizer polyphase berbasis GPU untuk penerima radio dengan throughput tinggi '
  'dan latensi rendah. Gunther dkk. [@GUN] mengimplementasikan filter FIR, filter multirate, osilator terkendali numerik, dan down-conversion bertingkat di GPU, serta menyimpan sinyal antara di '
  'memori GPU sehingga hanya keluaran akhir yang disalin kembali ke host.'),
 ('p',
  'Di sisi metodologi, Gregg dan Hazelwood [@GH] berargumen bahwa perbandingan performa CPU dan GPU tidak bermakna tanpa menyatakan di mana data berada dan apakah waktu transfer diperhitungkan. Lee '
  'dkk. [@LEE] menunjukkan bahwa klaim percepatan GPU yang sangat besar menyusut drastis bila kode CPU dioptimalkan dengan kesungguhan yang sama. Penelitian ini mengikuti kedua peringatan tersebut: '
  'waktu kernel dan transfer GPU diukur terpisah, dan pembanding CPU adalah implementasi tercepat yang tersedia, bukan kode sekuensial naif. Berbeda dari studi-studi di atas, penelitian ini bekerja '
  'pada tingkat pustaka Python yang umum dipakai mahasiswa dan peneliti (NumPy, SciPy, Numba, CuPy), memakai CPU kelas laptop, dan secara eksplisit membandingkan paralelisasi dengan penggantian '
  'algoritma.'),
 ('h2', 'Masalah'),
 ('p',
  'Memilih CPU multi-core atau GPU bukan keputusan yang jelas. GPU menawarkan throughput komputasi yang jauh lebih besar, tetapi data harus disalin dari memori host ke memori GPU (H2D) dan kembali '
  '(D2H) melalui PCIe, sementara biaya peluncuran kernel dan pembuatan plan cuFFT tidak bergantung pada N. Perbandingan CPU–GPU yang mengabaikan transfer dapat menghasilkan klaim percepatan yang '
  'menyesatkan. Di sisi CPU ada pertanyaan yang berbeda: apakah memparalelkan algoritma yang ada lebih menguntungkan daripada mengganti algoritmanya?'),
 ('h2', 'Hipotesis'),
 ('p', '**H1 (break-even).** Ada ukuran N^{*} sehingga untuk N < N^{*} GPU lebih lambat daripada CPU multi-core bila transfer H2D/D2H diperhitungkan.'),
 ('p',
  '**H2 (mekanisme paralelisasi FFT).** Satu FFT 1-D panjang dan FFT ter-batch (STFT) dengan jumlah sampel yang sama menunjukkan S(p) yang berbeda, karena pustaka FFT membagi pekerjaan di dalam satu '
  'transform pada kasus pertama dan antar-transform pada kasus kedua.'),
 ('p',
  '**H3 (batas paralelisme).** Untuk matched filter, mengganti algoritma direct O(N·M) menjadi berbasis FFT O(N log N) memberi perbaikan yang lebih besar daripada memparalelkan algoritma direct pada '
  'jumlah core yang realistis, yang diuji dengan S_{abs} < 1.'),
 ('h2', 'Kontribusi'),
 ('bullet', 'Karakterisasi titik impas CPU–GPU untuk tiga beban kerja pada N = 10^{4}–10^{7}, dengan waktu kernel, H2D, dan D2H diukur terpisah memakai CUDA Event.'),
 ('bullet',
  'Kuantifikasi bahwa keunggulan GPU untuk FFT dibatasi oleh bandwidth transfer memori pageable, bukan oleh komputasi, dan bahwa memecah sinyal menjadi frame (STFT) di CPU mengalahkan GPU di seluruh '
  'rentang uji selama transfernya pageable.'),
 ('bullet', 'Uji terukur trade-off algoritma versus paralelisme untuk matched filter, termasuk ekstrapolasi jumlah thread yang dibutuhkan agar paralelisme menyamai perubahan algoritma.'),
 ('bullet',
  'Protokol penguncian thread yang memisahkan pustaka BLAS dari `OMP_NUM_THREADS`, beserta uji diagnostik rasio cpu/wall di empat konfigurasi, dan identifikasi penyebab ketiadaan speedup '
  '`scipy.fft(workers=p)` di Windows: paket SciPy untuk Windows dikompilasi tanpa multithreading FFT.'),
 ('bullet',
  'Kuantifikasi pengaruh mode daya laptop: dibandingkan mode energy saver, mode Best performance mempercepat semua kernel CPU 1,4–2,1× tetapi menurunkan speedup paralel, sehingga kesimpulan '
  'algoritma versus paralelisme ikut berubah.'),
 ('bullet', 'Replikasi seluruh pengukuran CPU di laptop kedua, di Windows dan WSL2, yang menunjukkan kesimpulan mana yang bertahan dan mana yang bergantung pada mesin.'),
 ('p',
  'Bab II menjelaskan dataset, implementasi, lingkungan, dan protokol pengukuran. Bab III menyajikan hasil per hipotesis. Bab IV menyimpulkan jawaban ketiga hipotesis, rekomendasi arsitektural, dan '
  'keterbatasan.'),
 ('ai', '**Keterangan AI.** Teks Bab I (subbab A–E) didrafkan oleh AI (Claude); rujukan pustaka dihimpun dengan bantuan AI.'),
 ('h1', 'Metodologi dan Arsitektur'),
 ('h2', 'Arsitektur Eksperimen'),
 ('p',
  'Gambar [#arsitektur] merangkum alur eksperimen. Data dibangkitkan dari generator berseed yang sama di setiap mesin dan diverifikasi dengan hash sebelum dipakai. Kernel CPU dijalankan di laptop '
  'untuk p = 1, 2, 4, dan 8, lalu diulang di laptop kedua (Bab III-J), sedangkan kernel GPU dijalankan di Google Colab dengan waktu H2D, kernel, dan D2H dicatat terpisah. Setiap run lolos uji '
  'kebenaran sebelum waktunya dipakai, lalu dicatat sebagai satu baris CSV. Seluruh tabel dan gambar di paper ini dibangkitkan dari log CSV tersebut dengan satu skrip agregasi, sehingga setiap angka '
  'dapat ditelusuri ke run asalnya.'),
 ('gambar', 'arsitektur'),
 ('ai', '**Keterangan AI.** Diagram digambar oleh AI dengan skrip arsitektur.py.'),
 ('h2', 'Dataset dan Verifikasinya'),
 ('p',
  'Semua sinyal adalah data sintetis berseed (seed 2026, skrip `download_verified_datasets.py` versi 2.0.0): 15.000 frame (5 modulasi × 6 SNR) dan satu aliran kontinu 10.000.000 sampel QPSK pada SNR '
  '10 dB yang disimpan sebagai `complex64`. Data dibangkitkan dengan skrip yang disediakan pengampu mata kuliah [@DATA], dicatat dengan seed dan versi skrip, dan diperiksa dengan hash SHA-256 dalam '
  '`dataset_manifest.json` sebelum setiap sesi pengukuran. Frame berformat 2 × 128 di dalamnya sintetis, bukan RadioML. Untuk uji tambahan di Bab III-H, frame DeepSig RadioML 2016.10A [@RML] (220 '
  'kombinasi modulasi × SNR, lisensi CC BY-NC-SA 4.0) dirangkai menjadi aliran 10^{7} sampel dengan menyisipkan frame bergiliran antarkombinasi. Rangkaian ini dibuat untuk keperluan benchmark dan '
  'bukan sinyal kontinu nyata; SHA-256 berkas sumber dan rangkaiannya dicatat, dan rangkaian di Google Colab diperiksa identik dengan salinan di laptop. Aliran kontinu yang dibangkitkan ulang di '
  'Google Colab dan di laptop kedua (Windows dan WSL2) memiliki hash yang identik dengan salinan di laptop utama, sehingga semua mesin memproses sampel yang sama persis.'),
 ('h2', 'Kernel dan Implementasi'),
 ('p',
  'Tabel [$impl] merangkum implementasi yang dibandingkan. Implementasi CPU memakai NumPy [@NP], SciPy [@SP], yang mewarisi rancangan pustaka FFT seperti FFTW [@FFTW], serta Numba [@NB]; '
  'implementasi GPU memakai CuPy [@CP]. Kernel korelasi GPU ditulis eksplisit dengan satu thread per sampel keluaran, sama dengan pembagian kerja `prange` di CPU, sehingga CPU dan GPU menjalankan '
  'algoritma yang sama. Kedua kernel memakai akumulator `complex128` tanpa `fastmath`, sehingga hasilnya identik untuk semua p dan selisih antarskenario hanya mencerminkan performa.'),
 ('tabel', 'impl'),
 ('ai', '**Keterangan AI.** Tabel disusun oleh AI dari kode di repositori.'),
 ('p',
  'Gambar [#kode_cpu] dan [#kode_gpu] memperlihatkan inti kedua kernel korelasi. Struktur perulangannya identik: setiap sampel keluaran dihitung secara independen dari M sampel masukan, sehingga '
  'pekerjaan dapat dibagi tanpa sinkronisasi antar-thread. Perbedaannya hanya pada siapa yang menjalankan perulangan luar: thread CPU melalui `prange`, atau thread CUDA melalui indeks i.'),
 ('kode', 'kode_cpu'),
 ('ai', '**Keterangan AI.** Potongan dari kode repositori yang ditulis dengan bantuan AI.'),
 ('kode', 'kode_gpu'),
 ('ai', '**Keterangan AI.** Potongan dari kode repositori yang ditulis dengan bantuan AI.'),
 ('p',
  'Ada satu asimetri presisi yang perlu dinyatakan: `numpy.fft` selalu menghitung dalam `complex128`, sedangkan `scipy.fft` dan cuFFT mempertahankan `complex64`. Akibatnya `numpy.fft` 2,9–3,5× (FFT '
  '1-D) dan 2,7–7,3× (STFT) lebih lambat daripada `scipy.fft` dengan satu worker, dan selisih ini berasal dari presisi, bukan dari paralelisme. Karena itu S_{abs} FFT/STFT terhadap NumPy (1,8–7,9) '
  'tidak dibaca sebagai hasil paralelisasi, dan perbandingan CPU–GPU di Bab III-D memakai implementasi CPU tercepat (`scipy.fft`, `complex64`) agar presisinya setara.'),
 ('h2', 'Lingkungan'),
 ('p',
  'Tabel [$env] memuat spesifikasi ketiga mesin [@NV]. Perbandingan bersifat lintas mesin, yang diizinkan untuk topik ini selama spesifikasinya dilaporkan. Angka CPU dari Colab (±2 vCPU) tidak '
  'dipakai. Versi seluruh pustaka dikunci dalam `uv.lock` dan dicatat persis dalam `requirements.lock` di repositori. Seluruh hasil utama diukur dengan laptop pada mode daya Best performance, energy '
  'saver mati, dan charger tercolok. Pengukuran pertama yang dilakukan tanpa sengaja dengan energy saver aktif disimpan dan dipakai sebagai eksperimen pembanding di Bab III-F. Kecuali disebut lain, '
  '“laptop” dan “mesin CPU” berarti laptop 1. Laptop 2 dipakai untuk replikasi dengan versi Python dan pustaka CPU yang sama; kedua laptop tidak terhubung dan data keduanya tidak pernah digabung.'),
 ('tabel', 'env'),
 ('ai', '**Keterangan AI.** Isi tabel berasal dari log lingkungan yang dicatat di laptop dan Colab kelompok; tabel disusun oleh AI.'),
 ('h2', 'Protokol Pengukuran'),
 ('p',
  'Setiap skenario (kernel × implementasi × N × p) di CPU diukur lima kali setelah satu run pemanasan, dan setiap skenario GPU diukur sepuluh kali setelah dua run pemanasan dan lima run penstabil '
  'yang tidak dicatat. Waktu pemanasan dicatat terpisah, sehingga kompilasi JIT Numba dan pembuatan plan cuFFT tidak masuk statistik. Waktu CPU diukur dengan `time.perf_counter()`. Waktu GPU diukur '
  'dengan pasangan `cp.cuda.Event` dan sinkronisasi eksplisit, karena peluncuran kernel CUDA bersifat asinkron. Untuk GPU, H2D, kernel, D2H, dan total ujung-ke-ujung diukur sebagai skenario '
  'terpisah. Speedup dan efisiensi didefinisikan sebagai'),
 ('eq', 'S(p) = T_{1} / T_{p},     E(p) = S(p) / p'),
 ('p',
  'dengan dua pilihan T_{1}: relatif, yaitu implementasi paralel yang sama pada p = 1, dan absolut, yaitu implementasi sekuensial tercepat. Penelitian ini mengukur strong scaling (ukuran masalah '
  'tetap), bukan weak scaling dalam pengertian Gustafson [@GUS]. Fraksi serial diperkirakan dengan metrik Karp–Flatt [@KF]'),
 ('eq', 'e = (1/S − 1/p) / (1 − 1/p)'),
 ('p', 'dan dihubungkan dengan hukum Amdahl [@AMD]'),
 ('eq', 'S(p) = 1 / (e + (1 − e)/p)'),
 ('p',
  'Setiap run dicatat sebagai satu baris CSV beserta metadata lingkungannya: 640 run untuk hasil utama (320 CPU dan 320 GPU), ditambah 320 run CPU pembanding dalam mode energy saver, 160 run GPU '
  'versi pertama yang diarsipkan dan hanya dipakai untuk biaya start dingin, 200 run pada rangkaian RadioML, 280 dan 2.160 run pada dua uji memori pinned, serta 640 run CPU di laptop kedua (320 di '
  'Windows dan 320 di WSL2). Clock, suhu, dan daya GPU dicatat dengan nvidia-smi sebelum dan sesudah setiap kernel. Median dipakai sebagai ukuran utama; Tabel [$s_corr] memuat median serta rata-rata '
  '± simpangan baku, dan ketiga statistik itu untuk seluruh skenario tersedia di `results/tables/agregat_waktu.csv`. Waktu pemanasan dicatat terpisah untuk setiap skenario.'),
 ('h2', 'Penguncian Thread'),
 ('p',
  'Pustaka BLAS (`OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `BLIS_NUM_THREADS`) dikunci ke satu thread dan diverifikasi dengan `threadpoolctl` pada setiap sesi, agar baseline p = 1 tidak diam-diam '
  'memakai banyak core. `OMP_NUM_THREADS` sengaja tidak dikunci, karena di Linux penguncian itu menonaktifkan pool thread yang dipakai `scipy.fft(workers=p)`. Di laptop 2 dengan WSL2, S(4) FFT '
  'ter-batch 1,55 bila hanya BLAS yang dikunci dan 0,97 bila `OMP_NUM_THREADS` = 1.'),
 ('p',
  'Untuk memastikan penguncian ini tidak memengaruhi hasil di mesin CPU kami, `scipy.fft(workers=p)` diuji terpisah di empat konfigurasi: tanpa kunci, BLAS saja, OMP saja, dan keduanya. Setiap '
  'konfigurasi dijalankan di proses baru sebanyak tujuh run pada FFT 1-D 2^{22} titik dan FFT ter-batch 4096 × 1024 (Tabel [$omp]).'),
 ('tabel', 'omp'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('p',
  'Tidak ada konfigurasi yang menghasilkan percepatan: S(p) untuk FFT ter-batch 0,99–1,05 dan untuk FFT 1-D 0,98–1,05. Rasio cpu/wall memang 1,31–1,40, tetapi nilai itu sudah muncul pada workers = 1 '
  'dan tidak naik bersama p, sehingga bukan berasal dari pembagian kerja FFT. Jika dua atau empat core benar-benar bekerja, rasionya akan mendekati 2 atau 4. Uji yang sama dalam mode energy saver '
  'memberi kesimpulan identik (S(p) 0,93–1,26 dengan cpu/wall 0,78–1,29). Jadi `scipy.fft(workers=p)` tidak memakai lebih dari satu core di mesin ini, terlepas dari penguncian thread dan mode daya; '
  'penyebabnya dibahas di Bab III-B.'),
 ('h2', 'Kriteria Kebenaran'),
 ('p', 'Hasil dinyatakan benar jika'),
 ('eq', 'ε = ‖a − b‖_{2} / ‖a‖_{2} < 10^{−4}'),
 ('p',
  'yang dihitung dalam `complex128`. `np.allclose` dengan `atol` = 10^{−8} tidak dipakai karena ambang itu dikalibrasi untuk `float64`: pengujian unit menunjukkan bahwa `np.allclose` menolak hasil '
  'korelasi berbasis FFT yang benar secara matematis, padahal galat relatifnya jauh di bawah ambang. Ke-34 uji unit lolos.'),
 ('h2', 'Reproduktibilitas'),
 ('p',
  'Seluruh eksperimen CPU dapat diulang dengan satu perintah, `python bench/run_all.py`, yang menjalankan berurutan: pembangkitan dan verifikasi data, 34 uji kebenaran, benchmark untuk semua N dan '
  'p, lalu pembuatan tabel dan gambar. Skrip berhenti pada kegagalan pertama, sehingga angka dari run yang gagal tidak pernah masuk analisis. Bagian GPU dijalankan dari satu notebook Colab yang '
  'menulis CSV dengan skema kolom yang sama. Skema itu mencatat, untuk setiap run, versi pustaka, seed data, seed template, status penguncian thread, dan galat relatif. Tabel break-even dan '
  'ekstrapolasi Karp–Flatt dihitung oleh `results/analisis_lanjut.py`, uji konfigurasi thread oleh `bench/uji_omp.py`, dan uji RadioML oleh `bench/bench_radioml.py` serta bagian 8 notebook. '
  'Replikasi di laptop kedua dijalankan dengan `bench/run_mesin.py` dan dibandingkan oleh `results/bandingkan_mesin.py`. Dengan demikian setiap angka di paper ini dapat ditelusuri ke baris CSV '
  'asalnya. Kode, log CSV, dan pembangun paper tersedia di repositori github.com/monicacania11-dev/sispar-topik-a.'),
 ('h2', 'Alternatif yang Dipertimbangkan'),
 ('p', 'Beberapa pendekatan lain dipertimbangkan dan sengaja tidak dipakai, karena masing-masing akan mengaburkan pertanyaan penelitian.'),
 ('bullet',
  '**Paralelisme berbasis proses** (`multiprocessing`, joblib) untuk korelasi. Kernel Numba sudah melepas GIL, sehingga thread cukup; proses hanya menambah biaya serialisasi array 80 MB per worker '
  'dan menggandakan jejak memori.'),
 ('bullet',
  '**FFT buatan sendiri di Numba.** Numba tidak mendukung `np.fft` di mode `@njit`, dan FFT radix-2 buatan sendiri akan jauh lebih lambat dari pustaka yang sudah dioptimalkan, sehingga baseline '
  'menjadi tidak adil.'),
 ('bullet',
  '**Satu baseline sekuensial untuk korelasi.** Memakai hanya korelasi berbasis FFT atau hanya direct sebagai T_{1} akan mencampur efek perubahan algoritma dengan efek jumlah thread. Karena itu '
  'keduanya diukur, dan selisihnya menjadi bukti untuk H3.'),
 ('bullet',
  '**Kernel GPU dengan tiling shared memory** (`cupy.RawKernel`). Kernel ini kemungkinan lebih cepat, tetapi algoritmanya berbeda dari versi CPU, sehingga perbandingan berubah menjadi kernel '
  'teroptimasi melawan kernel sederhana, bukan CPU melawan GPU.'),
 ('bullet',
  '**Jendela bergeser lalu perkalian matriks-vektor di GPU.** Matriks berukuran (N − M + 1) × M membutuhkan ±10,2 GB pada N = 10^{7}, melebihi memori T4 yang tersedia, dan yang terukur adalah '
  'bandwidth memori, bukan kernel korelasi.'),
 ('bullet', '**Klaster multi-node** (Ray, Dask, MPI). Beban kerja ini muat di satu node; menambah node hanya menambah biaya serialisasi tanpa menjawab pertanyaan penelitian.'),
 ('ai',
  '**Keterangan AI.** Teks Bab II (subbab A–I) didrafkan oleh AI (Claude) berdasarkan kode repositori dan log kelompok. Kode, uji kebenaran, dan notebook yang dijelaskan di bab ini ditulis dengan '
  'bantuan AI; seluruh pengukuran dijalankan kelompok di laptop dan Google Colab.'),
 ('h1', 'Hasil dan Pembahasan'),
 ('p', 'Setiap gambar dibahas dalam tiga langkah berurutan: pola yang teramati, penyebab teknis beserta buktinya, dan rekomendasi.'),
 ('h2', 'Validasi Kebenaran'),
 ('gambar', 'kebenaran'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('p',
  '**Pola.** Galat relatif seluruh 640 run berada antara 1,2 × 10^{−7} dan 2,9 × 10^{−7}, dengan maksimum pada FFT GPU di N = 10^{7}, dan praktis datar terhadap N (Gambar [#kebenaran]). '
  '**Penyebab.** Galat sebesar ini sesuai dengan presisi `complex64` (unit pembulatan ±6 × 10^{−8}) dan tidak tumbuh terhadap N karena akumulasi dilakukan dalam `complex128`. **Rekomendasi.** Karena '
  'semua galat lebih dari 300 kali di bawah ambang, tidak ada skenario yang dibuang, dan semua angka performa berikut sah.'),
 ('h2', 'Strong Scaling CPU'),
 ('gambar', 'waktu_fft'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('gambar', 'waktu_stft'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('p',
  '**Pola.** `scipy.fft(workers=p)` tidak scaling di mesin ini. Untuk FFT 1-D, S(p) berkisar 0,98–1,19 di semua N dan p; untuk STFT 0,68–1,12, dengan nilai terendah pada N = 10^{4} yang hanya berisi '
  '9 frame (Gambar [#speedup_fft] dan [#speedup_stft]), sementara Gambar [#waktu_fft] dan [#waktu_stft] menunjukkan waktu absolutnya; selisih antara NumPy sekuensial dan SciPy p = 4 di kedua gambar '
  'itu berasal dari presisi (Bab II-C), bukan dari paralelisme. Nilai Karp–Flatt untuk kedua kernel berkisar 0,76–1,93 tanpa tren (Gambar [#kf_fft] dan [#kf_stft]). Sebaliknya, korelasi Numba '
  'scaling: S(8) = 3,06, 3,12, 3,07, dan 3,41 untuk N = 10^{4}, 10^{5}, 10^{6}, dan 10^{7}, dengan E(2) mendekati ideal (0,94–0,99 untuk N ≥ 10^{5}) dan E(8) = 0,38–0,43 (Gambar [#speedup_corr]). '
  'Angka lengkapnya ada di Tabel [$s_fft] dan [$s_corr].'),
 ('tabel', 's_fft'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('tabel', 's_corr'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('gambar', 'speedup_fft'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('gambar', 'speedup_stft'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('gambar', 'kf_fft'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('gambar', 'kf_stft'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('p',
  '**Penyebab.** Nilai e ≈ 1 bukan berarti fraksi serial yang besar; nilai itu berarti waktu eksekusi sama sekali tidak berubah terhadap p, yaitu tidak ada pekerjaan yang benar-benar dibagi. Uji di '
  'Bab II-F mengonfirmasi hal ini di dua mode daya, sehingga penyebabnya bukan penguncian thread maupun energy saver. Penyebabnya ada pada paket SciPy untuk Windows: berkas konfigurasi SciPy 1.18.1 '
  'mengaktifkan `DUCC0_NO_LOWLEVEL_THREADING` bila pustaka FFT-nya dikompilasi dengan GCC di Windows [@SPS], dan paket Windows x64 yang dipakai memang dibangun dengan GCC. Argumen `workers=p` tetap '
  'diterima, tetapi pekerjaannya tidak dibagi. Penjelasan ini didukung pengukuran di laptop 2: `scipy.fft` tetap datar di Windows, tetapi scaling di WSL2 (Bab III-J). Untuk korelasi, e naik secara '
  'konsisten terhadap p untuk N ≥ 10^{5} (misalnya 0,001, 0,095, dan 0,223 untuk p = 2, 4, dan 8 pada N = 10^{5}; Gambar [#kf_corr]), dan pada p = 8 nilainya seragam 0,19–0,23 di semua N. Pola ini '
  'menunjukkan overhead yang tumbuh bersama p. Dua faktor yang sejalan dengan data: p = 8 melebihi 6 core fisik, sehingga sebagian thread berbagi core lewat SMT (pada N = 10^{5}, S(8) = 3,12 sama '
  'dengan S(4) = 3,12); dan prosesor kelas laptop umumnya menurunkan clock boost ketika lebih banyak core aktif, sedangkan psutil di Windows hanya melaporkan 3201 MHz sehingga efek ini tidak terukur '
  'langsung. Pada N = 10^{4}, e justru turun (0,453 menjadi 0,231), karena pada ukuran ini biaya tetap pembagian kerja mendominasi.'),
 ('gambar', 'speedup_corr'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('gambar', 'kf_corr'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('p',
  '**Rekomendasi.** Di Windows, `scipy.fft` sebaiknya dijalankan dengan satu worker karena worker tambahan tidak memberi manfaat; bila FFT paralel dibutuhkan, jalankan di Linux atau WSL2. Untuk '
  'korelasi direct, p = 4–6 (core fisik) memberi sebagian besar percepatan; p = 8 hanya menambah sedikit, dan tidak sama sekali pada N = 10^{5}.'),
 ('h2', 'Dua Mekanisme Paralelisasi FFT (H2)'),
 ('p',
  '**Pola.** Di Windows, FFT 1-D dan STFT ter-batch sama-sama datar (S ≈ 1) di kedua laptop, sehingga H2 tidak dapat diuji di sana. Di laptop 2 dengan WSL2, keduanya scaling pada N ≥ 10^{6}: S '
  'terbaik FFT 1-D 2,46 dan 1,83 pada N = 10^{6} dan 10^{7}, sedangkan STFT 1,77 dan 1,57 (Tabel [$mesin_s]). Pada N ≤ 10^{5}, tidak ada yang memperoleh percepatan berarti. **Penyebab.** Rasio '
  'cpu/wall membuktikan pekerjaan benar-benar dibagi: pada uji diagnostik di WSL2, rasio FFT 1-D naik dari 1,26 (p = 1) menjadi 2,75 (p = 4). Namun S(4) jauh di bawah 4 untuk kedua mekanisme, dan '
  'data kami tidak memisahkan penyebabnya. Selisih antara kedua mekanisme juga tidak konsisten: pada uji diagnostik berukuran 2^{22} titik, S(4) FFT 1-D 1,60 dan FFT ter-batch 1,55 bila BLAS '
  'dikunci, tetapi 1,51 dan 1,65 tanpa kunci. **Rekomendasi.** H2 didukung sebagian: S(p) keduanya berbeda pada N = 10^{6} dan 10^{7}, dengan FFT 1-D lebih tinggi, tetapi selisihnya kecil di ukuran '
  'di antaranya dan hanya diuji di satu mesin. Pilihan antara FFT 1-D dan STFT sebaiknya didasarkan pada waktu absolut: di WSL2, STFT tetap 4,6× lebih cepat dari FFT 1-D pada N = 10^{7}.'),
 ('h2', 'Break-Even CPU vs GPU dan Anatomi Biaya (H1)'),
 ('tabel', 'be'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('p',
  '**Pola.** Untuk FFT 1-D, GPU 4,8× lebih lambat di N = 10^{4} dan 1,4–2,7× lebih cepat di N ≥ 10^{5}, sehingga 10^{4} < N^{*} < 10^{5} (Tabel [$be], Gambar [#be_fft]). Untuk korelasi, CPU (Numba p '
  '= 8) lebih cepat di N = 10^{4} dan 10^{5} (GPU 1,27× dan 1,03× lebih lambat), sedangkan GPU 1,75–1,95× lebih cepat di N ≥ 10^{6}, sehingga 10^{5} < N^{*} < 10^{6} (Gambar [#be_corr]). Untuk STFT, '
  'CPU lebih cepat di semua N yang diuji: GPU 10,4× lebih lambat di N = 10^{4} dan masih 1,7× lebih lambat di N = 10^{7}, sehingga N^{*} > 10^{7} (Gambar [#be_stft]).'),
 ('gambar', 'be_fft'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('gambar', 'be_stft'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('gambar', 'be_corr'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('p',
  '**Penyebab.** Untuk FFT 1-D, transfer mendominasi di semua N (Gambar [#rincian_fft], Tabel [$gpu]): H2D dan D2H mengambil 53% dari waktu total ujung-ke-ujung di N = 10^{4} (63% dari jumlah ketiga '
  'komponen yang diukur terpisah) dan 96% di N = 10^{7}. Pada N = 10^{7}, kernel cuFFT hanya 2,51 ms, sekitar 54× lebih cepat dari FFT CPU terbaik (135 ms), tetapi waktu ujung-ke-ujung hanya 2,6× '
  'lebih cepat. Bandwidth efektif transfer, dihitung dari 80 MB data (10^{7} sampel × 8 byte), hanya 3,6 GB/s untuk H2D dan 2,8 GB/s untuk D2H, jauh di bawah batas teoretis PCIe 3.0 x16 yang dipakai '
  'T4 [@NV], karena array host yang dipakai bersifat pageable dan harus disalin dulu di sisi host; pengaruhnya diuji di Bab III-I.'),
 ('gambar', 'rincian_fft'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('tabel', 'gpu'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('p',
  'Untuk STFT, transfer tidak diukur terpisah, tetapi kernel hanya 1,4–12% dari total, sehingga GPU juga terhambat transfer. Perbedaannya ada di sisi CPU: STFT 10^{7} sampel (9.765 frame × 1024 '
  'titik) dengan satu worker selesai dalam 31,2 ms, 4,3× lebih cepat dari satu FFT 1-D 10^{7} titik (135 ms), sementara di GPU keduanya hampir sama lama (50,3 dan 52,7 ms) karena sama-sama '
  'memindahkan 80 MB. Transform 1024 titik kemungkinan besar muat di cache CPU, sedangkan satu transform 10^{7} titik tidak; dugaan ini didasarkan pada ukuran data dan tidak diukur langsung dengan '
  'penghitung cache. Artinya, keunggulan GPU pada FFT 1-D lebih banyak berasal dari kelemahan CPU pada transform yang sangat panjang daripada dari kekuatan GPU itu sendiri.'),
 ('p',
  'Pertanyaan berikutnya adalah komponen mana yang mendominasi pada ukuran kecil. Ada tiga biaya yang terpisah. Pertama, pembuatan plan cuFFT, yang paling jelas terlihat pada run pertama di sesi '
  'Colab baru (Tabel [$warm]): dua run pemanasan FFT di N = 10^{4} membutuhkan 62,3 ms, sedangkan satu run normal hanya 0,064 ms; untuk STFT angkanya 175 ms berbanding 0,039 ms. Pemanasan pertama '
  'ini juga memuat inisialisasi pustaka cuFFT, sehingga run berikutnya di sesi yang sama tidak lagi menunjukkannya. Kernel korelasi tidak memakai plan, sehingga waktu pemanasannya hanya 1,1–1,6 kali '
  'dua run normal. Kedua, peluncuran kernel: waktu kernel FFT nyaris tidak berubah dari N = 10^{4} ke 10^{5} (0,050 menjadi 0,056 ms), begitu pula STFT (0,026 menjadi 0,038 ms), sehingga pada ukuran '
  'kecil waktu kernel didominasi oleh batas bawah puluhan mikrodetik, bukan oleh jumlah data. Ketiga, transfer: pada N = 10^{4}, H2D sebesar 80 kB membutuhkan 0,047 ms, setara hanya 1,70 GB/s, '
  'karena latensi transfer mendominasi. Sebagai pembanding di CPU, kompilasi JIT Numba membutuhkan 0,12 s sekali, dibandingkan 1,14 ms per run korelasi pada N = 10^{4}. Untuk aplikasi yang '
  'menjalankan FFT berulang kali pada ukuran tetap, biaya plan hanya dibayar sekali dan yang tersisa adalah latensi transfer serta peluncuran kernel; untuk pemanggilan tunggal pada ukuran kecil, '
  'biaya plan jauh lebih besar daripada seluruh komputasinya.'),
 ('tabel', 'warm'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('p',
  'Untuk korelasi, kernel mendominasi: 76% total di N = 10^{4}, 75% di 10^{5}, 78% di 10^{6}, dan 68% di 10^{7}, karena kerjanya O(N·M) sedangkan transfernya O(N). Laju komputasi kernel korelasi di '
  'N = 10^{7} setara ±89 GFLOP/s presisi ganda (1,28 × 10^{9} perkalian-tambah kompleks × 8 FLOP dalam 0,116 s), sekitar 35% dari puncak FP64 T4 sebesar 254,4 GFLOPS, yang hanya 1/32 dari kemampuan '
  'FP32-nya [@DELL]. Akumulator `complex128` yang dipilih demi hasil yang identik di semua p dengan demikian memaksa kernel berjalan di unit FP64 yang lambat. Run GPU pertama memuat anomali di N = '
  '10^{6}: median kernel korelasi (23,6 ms) lebih besar dari median total (21,4 ms). Dengan lima run penstabil, median kernel menjadi 11,7 ms, di bawah total 15,0 ms. Log nvidia-smi menunjukkan '
  'clock SM 735 MHz sebelum skenario ini dan 1590 MHz sesudahnya, dan dua run terukur pertama masih 25,2 dan 25,4 ms sebelum turun ke ±11,7 ms. Rasio waktu itu (2,2) sesuai dengan rasio clock (2,2), '
  'sehingga anomali run pertama paling mungkin disebabkan clock GPU yang belum naik saat kernel pendek diukur.'),
 ('p',
  '**Rekomendasi.** Pada pengukuran utama (transfer pageable), H1 diterima untuk ketiga kernel, dengan titik impas yang sangat berbeda: 10^{4} < N^{*} < 10^{5} untuk FFT 1-D, 10^{5} < N^{*} < 10^{6} '
  'untuk korelasi, dan N^{*} > 10^{7} untuk STFT. Sebelum memindahkan FFT ke GPU, sinyal sebaiknya dipecah dulu menjadi frame di CPU, karena cara ini memberi percepatan 4,3× tanpa biaya transfer. '
  'Untuk FFT 1-D, percepatan GPU dibatasi oleh transfer; memori pinned (Bab III-I), tumpang-tindih transfer dan komputasi lewat CUDA stream, atau menjaga data tetap di GPU antartahap, seperti pada '
  'rantai penerima FM Gunther dkk. [@GUN], dapat menggeser N^{*} ke bawah. Untuk korelasi, GPU layak mulai N ≈ 10^{6} pada sesi ini (lebih awal pada clock tinggi, Bab III-I), dan bila galat sedikit '
  'lebih besar masih dapat diterima, akumulasi FP32 dapat mempercepat kernel lebih jauh.'),
 ('h2', 'Kapan Paralelisme Tidak Menguntungkan (H3)'),
 ('gambar', 'waktu_corr'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip make_figures.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('p',
  '**Pola.** Pada p ≤ 2, korelasi direct paralel kalah dari korelasi berbasis FFT sekuensial di semua N (S_{abs} 0,25–0,81). Pada p = 8, direct paralel menang di N = 10^{4} dan 10^{5} (S_{abs} 1,29 '
  'dan 1,27), tetapi kalah di N = 10^{6} dan 10^{7} (0,77 dan 0,85), seperti terlihat pada Gambar [#waktu_corr] dan Tabel [$kf]. Pada p = 4, direct paralel hanya menang di N = 10^{5}.'),
 ('tabel', 'kf'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('p',
  '**Penyebab.** Dengan e terukur pada p = 8, persamaan (3) memberikan jumlah thread p^{*} agar direct paralel menyamai T_{1} absolut, yaitu p^{*} = (1 − e)/(1/S_{rel} − e). Karena e ≈ 0,19–0,23 di '
  'semua N, speedup relatif dibatasi S(∞) = 1/e ≈ 4,3–5,2. Pada N ≤ 10^{5}, direct paralel di p = 1 hanya 2,4–2,5× lebih lambat dari FFT sekuensial, sehingga cukup p^{*} ≈ 4 thread, dan memang '
  'S_{abs} > 1 tercapai pada p = 8. Pada N ≥ 10^{6}, keunggulan algoritmik FFT bertambah (direct 4,0× lebih lambat), sehingga speedup yang dibutuhkan mendekati batas S(∞) dan p^{*} melonjak menjadi '
  '14–33 thread, melebihi 12 core logis mesin; S_{abs} pada p = 8 memang tetap di bawah 1. Model dan pengamatan cocok untuk semua N kecuali satu detail: pada N = 10^{5}, p = 4 sudah menang meskipun '
  'p^{*} = 4,2, karena e pada p = 4 (0,095) jauh lebih kecil daripada pada p = 8 yang dipakai model. **Rekomendasi.** Di laptop 1, H3 diterima untuk N ≥ 10^{6}: perubahan algoritma unggul bahkan '
  'ketika seluruh core dipakai. Untuk N ≤ 10^{5}, H3 ditolak pada p ≥ 4–8, karena paralelisme dapat menyusul. Di laptop 2 hasilnya berbeda pada N = 10^{7} (Bab III-J). Korelasi berbasis FFT tetap '
  'menjadi pilihan bawaan yang aman; direct paralel perlu diukur dulu di mesin tujuan. Perbandingan ini sengaja mengadu paralelisme melawan perubahan algoritma; korelasi berbasis FFT yang juga '
  'diparalelkan tidak diuji dan kemungkinan mengungguli keduanya.'),
 ('h2', 'Pengaruh Mode Daya'),
 ('p',
  'Pengukuran CPU pertama dilakukan tanpa sengaja dengan energy saver Windows aktif. Data itu dipertahankan dan dibandingkan dengan pengukuran ulang dalam mode Best performance pada mesin, kode, dan '
  'data yang sama (Tabel [$pmode], Gambar [#mode_daya]).'),
 ('tabel', 'pmode'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('gambar', 'mode_daya'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip fig_mode_daya.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('p',
  '**Pola.** Mode Best performance mempercepat semua kernel CPU 1,4–2,1×, tetapi tidak merata: korelasi satu thread 2,08× lebih cepat, sedangkan delapan thread hanya 1,48× lebih cepat. Akibatnya '
  'S(8) korelasi di N = 10^{7} turun dari 4,78 menjadi 3,41, S_{abs}(8) turun dari 1,12 menjadi 0,85, dan p^{*} naik dari 6,6 menjadi 14,1 thread. Dalam mode energy saver, korelasi direct paralel '
  'mengalahkan FFT sekuensial di N ≥ 10^{5}; dalam mode Best performance, hanya di N ≤ 10^{5}. **Penyebab.** Log menunjukkan energy saver menahan clock: psutil mencatat 2489 MHz untuk seluruh run '
  'FFT dalam mode itu, di bawah clock dasar 3,2 GHz, dan 3201 MHz untuk seluruh run dalam mode Best performance. Bahwa satu thread mendapat percepatan terbesar konsisten dengan perilaku boost '
  'prosesor laptop, yang menaikkan clock paling tinggi ketika sedikit core aktif; namun psutil di Windows tidak melaporkan clock boost sebenarnya, sehingga mekanisme ini tidak terukur langsung. '
  '**Rekomendasi.** Speedup relatif bukan sifat algoritma semata, melainkan juga sifat konfigurasi daya mesin. Mode daya harus dilaporkan dan disamakan sebelum membandingkan hasil, dan klaim bahwa '
  'paralelisme dapat menyusul perubahan algoritma hanya berlaku bila baseline sekuensial diukur dalam kondisi yang sama.'),
 ('h2', 'Profil Memori'),
 ('tabel', 'mem'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('p',
  'Tabel [$mem] memuat tambahan memori puncak setiap kernel CPU, diukur dengan `bench/profil_memori.py` (log di `results/memori/`): setiap skenario dijalankan di proses baru, dan tambahan memori '
  'dihitung sebagai RSS tertinggi selama run dikurangi RSS sesudah data masukan dimuat. **Pola.** Pada N ≥ 10^{6} tambahan memori sebanding dengan ukuran masukan dengan rasio yang hampir bulat: '
  '`numpy.fft` 9,0× untuk FFT 1-D dan 5,0× untuk STFT, sedangkan `scipy.fft` 3,0× dan 2,0×; korelasi direct sekuensial 3,0×, Numba 2,0×, dan korelasi berbasis FFT 1,8× pada N = 10^{7}. Pada N = '
  '10^{7}, FFT 1-D NumPy memesan 720,1 MB di atas masukan 80 MB. Menaikkan p dari 1 ke 8 tidak menambah memori; selisihnya paling besar 0,1 MB. Pada N ≤ 10^{5} tambahannya hanya 0,24–7,8 MB, '
  'sehingga rasionya lebih peka terhadap alokasi kecil di dalam pustaka, dan pola dibaca dari N ≥ 10^{6}. **Penyebab.** Selisih NumPy dan SciPy mengikuti asimetri presisi di Bab II-C: `numpy.fft` '
  'menghitung dalam `complex128`, sehingga keluarannya saja sudah dua kali ukuran masukan `complex64`, sedangkan `scipy.fft` mempertahankan `complex64`. Sisa tambahan berasal dari buffer kerja '
  'pustaka dan tidak kami rinci lebih lanjut. Untuk Numba, tidak adanya tambahan per thread sesuai dengan Gambar [#kode_cpu]: semua thread menulis ke satu larik keluaran `complex64` dan hanya '
  'memakai akumulator skalar per iterasi. Korelasi berbasis FFT memproses sinyal per blok (overlap-save), sehingga larik antaranya berukuran blok, bukan N. **Rekomendasi.** Untuk sinyal panjang di '
  'laptop, `scipy.fft` dalam `complex64` sebaiknya dipakai karena lebih cepat sekaligus tiga kali lebih hemat memori daripada `numpy.fft`, dan memproses sinyal sebagai frame (STFT) menurunkan '
  'tambahannya lagi. Jumlah thread cukup dipilih berdasarkan waktu karena tidak memengaruhi memori. Untuk matched filter, algoritma berbasis FFT yang direkomendasikan di Bab III-E juga memakai '
  'memori paling sedikit.'),
 ('p',
  'Di GPU (bagian 6b notebook), memori yang dipegang memory pool CuPy sesudah satu run ujung-ke-ujung, termasuk salinan masukan di GPU, adalah 3,0× ukuran masukan untuk FFT 1-D dan 2,0× untuk STFT '
  'dan korelasi pada N ≥ 10^{5}. Pengecualiannya FFT 1-D di N = 10^{4}, yang memegang 88,9 MB untuk masukan 0,08 MB; penyebabnya tidak kami rinci. Pada N = 10^{7}, kebutuhan terbesar (240,0 MB untuk '
  'FFT 1-D) hanya 1,5% dari VRAM T4, sehingga memori GPU bukan pembatas dalam rentang uji.'),
 ('h2', 'Uji pada Rangkaian Frame RadioML 2016.10A'),
 ('tabel', 'rml'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('p',
  'Tabel [$rml] memuat hasil korelasi pada rangkaian frame RadioML (CPU: `bench/bench_radioml.py`; GPU: bagian 8 notebook). **Pola.** Seluruh 200 run lolos kriteria kebenaran dengan galat relatif '
  'maksimum 2,4 × 10^{−7}. Waktu kernel GPU pada N = 10^{7} adalah 115,6 ms, sama dengan pada aliran sintetis (115,6 ms), dan GPU ujung-ke-ujung 2,0× lebih cepat dari CPU tercepat (FFT sekuensial, '
  '344,0 ms). Di CPU, Numba p = 8 mencapai S(8) = 3,68 pada N = 10^{7}, tetapi tetap sedikit lebih lambat dari korelasi berbasis FFT sekuensial (S_{abs}(8) = 0,97), seperti juga pada N = 10^{4} dan '
  '10^{6}; pada N = 10^{5} justru lebih cepat (4,10 berbanding 7,34 ms). Pada N = 10^{5} pula korelasi direct sekuensial (7,02 ms) sedikit lebih cepat dari korelasi berbasis FFT sekuensial (7,34 '
  'ms), berbeda dari aliran sintetis, tempat korelasi berbasis FFT selalu menjadi implementasi sekuensial tercepat. **Penyebab.** Kernel korelasi melakukan jumlah operasi yang sama untuk sampel apa '
  'pun, sehingga waktu GPU tidak bergantung pada isi sinyal. Waktu CPU RadioML diukur dalam sesi yang berbeda dari pengukuran utama dan berkisar 0,7–1,9× waktu sintetis tanpa pola yang konsisten, '
  'sehingga waktu CPU hanya dibandingkan di dalam sesi yang sama. **Rekomendasi.** Kebenaran kernel dan waktu kernel GPU tidak bergantung pada data sintetis. Urutan implementasi CPU pada N = 10^{5} '
  'berbeda dari aliran sintetis; karena waktu CPU RadioML diukur di sesi lain, perbedaan ini belum dapat dipisahkan dari variasi antarsesi, sehingga perbandingan waktu CPU sebaiknya selalu dilakukan '
  'dalam satu sesi pengukuran.'),
 ('h2', 'Pinned vs Pageable'),
 ('p',
  'Sebagai eksperimen pengganti Iso-Core, karena Topik A tidak memakai klaster, pengaruh memori host pinned (`cupyx.empty_pinned`) terhadap pageable (array NumPy biasa) diuji di sesi Colab '
  'tersendiri. Uji pertama (280 run, FFT saja) tidak stabil: pada N = 10^{6}, run total pinned terbagi menjadi lima run ±1,64 ms, empat run 2,32–2,35 ms, dan satu run 4,28 ms, median total pageable '
  '(7,59 ms) 2,1× sesi utama, dan clock SM tercatat hanya 585 MHz di semua N ≤ 10^{6}. Karena itu uji diulang dengan protokol yang diperbaiki (`notebooks/uji_pinned_v2.py`): urutan skenario diacak '
  'di setiap putaran, 30 run per skenario, GPU diberi beban ±5 ms sebelum setiap run, clock dicatat sesudah setiap run, dan STFT serta korelasi ikut diuji. Angka berikut berasal dari uji kedua '
  '(2.160 run); data uji pertama tetap disimpan di `results/pinned/`. Kebenaran dicek pada run pertama dan terakhir setiap skenario GPU, dan semua 136 pemeriksaan lolos dengan galat relatif maksimum '
  '2,9 × 10^{−7}.'),
 ('tabel', 'pin'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('p',
  '**Pola.** Pinned lebih cepat dari pageable untuk ketiga kernel di semua N (Tabel [$pin]). Tanpa biaya salin percepatannya 1,3–3,6× untuk FFT 1-D, 1,4–3,9× untuk STFT, dan 1,2–1,3× untuk korelasi; '
  'dengan biaya salin menjadi 1,2–1,8×, 1,2–1,8×, dan 1,1–1,2×. Dibandingkan CPU tercepat (Gambar [#pinned]), titik impas FFT 1-D tetap di 10^{4} < N^{*} < 10^{5}. Untuk STFT, GPU dengan pageable '
  'tetap kalah di semua N, tetapi dengan pinned 2,05× dan 2,25× lebih cepat dari CPU di N = 10^{6} dan 10^{7}, sehingga 10^{5} < N^{*} < 10^{6}; bila data harus disalin dulu, keduanya praktis setara '
  '(1,03× dan 1,05×). Untuk korelasi, GPU sudah lebih cepat di semua N bahkan dengan pageable (1,21–2,22×), sehingga titik impasnya, bila ada, berada di bawah 10^{4}.'),
 ('gambar', 'pinned'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip analisis_pinned.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('p',
  '**Penyebab.** Untuk H2D, selisihnya terutama biaya salin di host. CuPy 14.0.1 menyalin array biasa ke buffer pinned internal sebelum mengirimnya, sedangkan array yang sudah pinned langsung '
  'dikirim. Pada N = 10^{7}, H2D pinned (6,66 ms) ditambah biaya salin (15,2 ms) memang hampir sama dengan H2D pageable (21,5 ms). Untuk D2H di N = 10^{7}, waktunya 30,5 ms bila array hasil selalu '
  'baru, 18,1 ms bila array pageable dipakai ulang, dan 6,14 ms dengan pinned; jadi 51% selisihnya berasal dari pembuatan array baru, bukan dari jenis memori. Pada N ≤ 10^{6}, pemakaian ulang array '
  'hampir tidak berpengaruh (1,01–1,07×). Pergeseran korelasi tidak berasal dari pinned, melainkan paling mungkin dari clock: di N = 10^{5}, total pageable turun dari 3,83 ms di sesi utama menjadi '
  '1,67 ms (2,3×), sejalan dengan clock SM yang naik dari 705–735 MHz menjadi 1530–1590 MHz.'),
 ('p',
  '**Hasil yang perlu dibaca hati-hati.** Pertama, 43 dari 2.160 run lebih lama dari 1,5× median skenarionya, dan di N = 10^{7} keenamnya terjadi pada putaran pertama (misalnya 292,6 ms untuk satu '
  'run korelasi dengan median 155,5 ms). Semua run tetap dipakai; median dipilih karena tidak peka terhadap pencilan. Kedua, dua run STFT di N = 10^{7} masih tercatat pada clock 585 MHz. Ketiga, '
  'biaya salin di N = 10^{6} (1,37 ms) dua kali uji pertama (0,66 ms), kemungkinan karena urutan acak membuat data tidak lagi berada di cache. Keempat, waktu CPU berasal dari mesin dan sesi lain, '
  'sehingga selisih 3–5% pada STFT dengan salin tidak dapat dianggap keunggulan GPU.'),
 ('p',
  '**Rekomendasi.** Tulis data langsung ke buffer pinned sejak akuisisi dan pakai ulang buffer hasil. Dengan cara itu, STFT panjang (N ≥ 10^{6}) layak dipindahkan ke GPU; bila data berada di array '
  'biasa, STFT tetap lebih baik di CPU atau setara. Bila pinned tidak dapat dipakai, pemakaian ulang array hasil saja sudah menurunkan total FFT 1-D di N = 10^{7} dari 54,5 menjadi 42,3 ms. Clock '
  'GPU harus dilaporkan dan dinaikkan sebelum pengukuran, karena kernel pendek pada clock rendah dapat menggeser titik impas.'),
 ('ai',
  '**Keterangan AI.** Teks subbab ini didrafkan dan protokol uji kedua dirancang oleh AI (Claude); penjelasan jalur transfer CuPy dibaca AI dari kode sumber CuPy 14.0.1. Pengukuran dijalankan '
  'kelompok di Google Colab.'),
 ('h2', 'Replikasi di Laptop Kedua'),
 ('p',
  'Seluruh pengukuran CPU diulang di laptop 2 dengan kode, data, dan versi pustaka yang sama, di Windows lalu di WSL2 (masing-masing 320 run). Semua run lolos kriteria kebenaran dengan galat relatif '
  'maksimum 2,4 × 10^{−7}. Pengaruh perangkat keras dibaca dari dua kolom Windows, sedangkan pengaruh sistem operasi dari dua kolom laptop 2.'),
 ('tabel', 'mesin_s'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('gambar', 'mesin'),
 ('ai', '**Keterangan AI.** Grafik dibuat oleh skrip bandingkan_mesin.py (ditulis dengan bantuan AI) dari CSV kelompok; AI tidak membuat atau mengubah datanya.'),
 ('p',
  '**Pola.** `scipy.fft` datar di Windows pada kedua laptop untuk N ≥ 10^{6}, tetapi scaling di WSL2 (Tabel [$mesin_s], Gambar [#mesin]). Dibandingkan Windows di laptop yang sama, waktu CPU tercepat '
  'pada N = 10^{7} turun dari 156,7 menjadi 119,7 ms untuk FFT 1-D dan dari 36,0 menjadi 26,0 ms untuk STFT. Korelasi Numba sebaliknya: pada p = 8 dan N = 10^{7}, WSL2 lebih lambat (431,6 berbanding '
  '289,8 ms). Untuk H3, S_{abs}(8) pada N = 10^{7} adalah 0,85 di laptop 1, 1,37 di laptop 2 dengan Windows, dan 0,89 dengan WSL2; pada N = 10^{6} ketiganya di bawah 1, meski di laptop 2 dengan '
  'Windows nyaris impas (0,98). Pada N ≤ 10^{5}, direct paralel menang di Windows bila p dipilih tepat, tetapi kalah di WSL2 pada semua p.'),
 ('tabel', 'mesin_be'),
 ('ai', '**Keterangan AI.** Angka dihitung dari CSV kelompok oleh skrip yang ditulis dengan bantuan AI dan dicek dengan cek_angka.py; tata letak tabel disusun oleh AI.'),
 ('p',
  'Titik impas lebih stabil (Tabel [$mesin_be]). STFT di CPU tetap lebih cepat dari GPU pageable di semua lingkungan. FFT 1-D berpindah ke GPU di sekitar N = 10^{5}, dengan WSL2 tepat impas di '
  'ukuran itu (1,00). Korelasi hampir impas pada N = 10^{5} (0,97–1,17) dan jelas lebih cepat di GPU mulai N = 10^{6}.'),
 ('p',
  '**Penyebab.** Perbedaan `scipy.fft` antara Windows dan WSL2 sesuai dengan cara paketnya dikompilasi (Bab III-B). Pada H3, laptop 2 memiliki 8 core fisik, sehingga p = 8 tidak perlu berbagi core '
  'lewat SMT seperti di laptop 1 (6 core); ini sejalan dengan e pada p = 8 yang lebih rendah, 0,111 berbanding 0,192. Korelasi yang lebih lambat di WSL2 tidak kami rinci penyebabnya. '
  '**Rekomendasi.** Kesimpulan tentang STFT dan titik impas FFT 1-D dapat dipakai di kedua laptop, sedangkan H3 pada N = 10^{7} tidak boleh digeneralisasi dari satu mesin. Hasil ini berasal dari '
  'satu sesi per lingkungan, dan beberapa skenario memuat run lambat (misalnya FFT 1-D p = 4 di WSL2 pada N = 10^{6}: 4,57–10,12 ms), sehingga selisih kecil tidak ditafsirkan.'),
 ('ai',
  '**Keterangan AI.** Teks subbab ini didrafkan dan skrip replikasinya ditulis oleh AI (Claude); penyebab di paket SciPy ditelusuri AI dari kode sumber dan paket SciPy 1.18.1. Pengukuran dijalankan '
  'kelompok di laptop kedua.'),
 ('h2', 'Stabilitas Pengukuran'),
 ('p',
  'Sebagian besar skenario memiliki simpangan baku yang kecil relatif terhadap mediannya, tetapi beberapa titik perlu dibaca hati-hati. Pertama, korelasi CPU p = 4 di N = 10^{5} dan 10^{6} memuat '
  'run lambat: rata-ratanya jauh di atas median (4,35 berbanding 3,72 ms dan 50,29 berbanding 42,99 ms) dengan simpangan baku 26% dari median, sehingga median dipakai sebagai ukuran utama. Kedua, '
  'dua run pertama kernel korelasi GPU di N = 10^{6} masih berjalan pada clock rendah, seperti dibahas di Bab III-D. Ketiga, D2H FFT di N = 10^{6} yang diukur terpisah (median 3,99 ms) lebih lama '
  'dari total ujung-ke-ujung (3,67 ms), sehingga jumlah komponennya 1,56× total; penyebabnya belum teridentifikasi, dan anatomi biaya di ukuran ini dibaca dari waktu total. Keempat, beberapa '
  'skenario GPU memuat satu run pencilan, misalnya kernel FFT N = 10^{5} (0,260 ms di antara run ±0,056 ms). Pencilan tunggal ini tidak menggeser kesimpulan, tetapi simpangan bakunya dilaporkan apa '
  'adanya. Uji cpu/wall di Bab II-F juga penting bagi validitas: tanpa uji itu, ketiadaan speedup `scipy.fft` di Windows tidak dapat dibedakan dari kesalahan konfigurasi.'),
 ('ai',
  '**Keterangan AI.** Teks pembahasan Bab III (subbab A–K) didrafkan oleh AI (Claude) dari hasil pengukuran kelompok. Tidak ada data dari AI: setiap angka diambil dari CSV kelompok dan dicek '
  'otomatis dengan cek_angka.py.'),
 ('h1', 'Kesimpulan dan Keterbatasan'),
 ('p',
  '**Jawaban hipotesis.** H1 diterima untuk ketiga kernel dengan titik impas yang berbeda: 10^{4} < N^{*} < 10^{5} untuk FFT 1-D, 10^{5} < N^{*} < 10^{6} untuk matched filter, dan N^{*} > 10^{7} '
  'untuk STFT ter-batch, yang di CPU tetap 1,7–10,4× lebih cepat dari GPU. H2 didukung sebagian: di Windows kedua mekanisme paralelisasi FFT tidak aktif, sedangkan di WSL2 S terbaik FFT 1-D (2,46 '
  'dan 1,83 pada N = 10^{6} dan 10^{7}) melebihi STFT (1,77 dan 1,57), dengan selisih yang tidak konsisten di ukuran lain. Di laptop 1, H3 diterima untuk N ≥ 10^{6}, di mana model Amdahl–Karp–Flatt '
  'memprediksi 14–33 thread untuk menyamai korelasi berbasis FFT sekuensial, dan ditolak untuk N ≤ 10^{5}, di mana paralelisme menyusul pada p ≥ 4–8. Titik impas itu bukan sifat kernel semata: '
  'dengan memori pinned, N^{*} STFT turun ke antara 10^{5} dan 10^{6}, dan pada clock GPU tinggi korelasi di GPU sudah lebih cepat mulai N = 10^{4} (Bab III-I). Kesimpulan H3 bergantung pada mesin '
  'dan mode daya: di laptop 2 dengan Windows, direct paralel menang pada N = 10^{7} (S_{abs}(8) = 1,37), dan dengan energy saver aktif di laptop 1, paralelisme tampak menyusul di N ≥ 10^{5}.'),
 ('p',
  '**Rekomendasi arsitektural.** Pertama, untuk analisis spektrum, proses sinyal sebagai frame-frame pendek (STFT) di CPU lebih dulu: cara ini 4,3× lebih cepat dari satu FFT panjang dan, dalam '
  'rentang uji, tetap lebih cepat dari GPU selama transfernya pageable; bila data dapat ditulis langsung ke buffer pinned, STFT di GPU lebih cepat mulai N ≈ 10^{6}. Bila satu FFT panjang memang '
  'dibutuhkan, GPU lebih cepat mulai N ≈ 10^{5}, tetapi selama data harus bolak-balik lewat memori pageable, percepatannya terbatas ±2–3×; dengan pinned tanpa salin, percepatannya 2,8–8,8×. Kedua, '
  'untuk matched filter, pilih algoritma berbasis FFT lebih dulu; paralelisasi algoritma direct baru layak bila pengukuran di mesin tujuan menunjukkan S_{abs} > 1, dan GPU layak mulai N ≈ 10^{6}, '
  'atau lebih awal bila clock-nya sudah tinggi. Ketiga, jalankan `scipy.fft(workers=p)` di Linux atau WSL2 bila FFT paralel di CPU dibutuhkan. Keempat, sebelum mempercayai angka speedup, verifikasi '
  'bahwa paralelisme benar-benar terjadi melalui rasio cpu/wall, dan laporkan serta samakan mode daya mesin, karena keduanya dapat mengubah kesimpulan.'),
 ('p',
  '**Keterbatasan.** Pengukuran CPU dan GPU dilakukan di mesin berbeda (laptop Windows dan Google Colab), sehingga perbedaan sistem operasi dan bus ikut memengaruhi hasil. Pengukuran GPU utama '
  'memakai memori pageable dan sebagian berjalan pada clock rendah, sehingga titik impas STFT dan korelasinya berlaku untuk kondisi itu; uji pinned membandingkan GPU dengan waktu CPU dari sesi lain. '
  'T4 di Colab dipakai bersama pengguna lain dan clock-nya tidak dikendalikan; nvidia-smi mencatat clock SM 585–1590 MHz selama pengukuran, sehingga kernel pendek dapat terukur pada clock rendah. '
  'Sinyal utama sintetis; frame RadioML 2016.10A hanya dipakai sebagai rangkaian untuk benchmark korelasi, tangkapan SDR nyata belum diuji, waktu CPU RadioML diukur dalam sesi berbeda dari '
  'pengukuran utama, dan hash berkas frame sintetis berbeda antara kedua mesin, meski aliran kontinu yang dipakai benchmark identik. Replikasi di laptop kedua hanya mencakup kernel CPU pada data '
  'sintetis, satu sesi per lingkungan; profil memori, RadioML, dan mode daya tidak diulang. H2 hanya diuji di satu mesin dengan WSL2, yang menjalankan Linux di atas virtualisasi, bukan Linux native. '
  'Mode daya pada pengukuran pembanding (energy saver) dibaca setelah pengukuran, bukan direkam otomatis. psutil di Windows tidak melaporkan clock boost sebenarnya, sehingga efek boost dan ada '
  'tidaknya thermal throttling tidak dapat dipastikan. Pengukuran utama dijalankan di Windows, berbeda dari lingkungan Linux yang disarankan; hanya laptop kedua yang juga diukur di WSL2.'),
 ('p',
  '**Pekerjaan lanjutan.** Pengukuran ulang hasil utama pada clock GPU tinggi; tumpang-tindih transfer–komputasi lewat CUDA stream; batch banyak frame per transfer di GPU; korelasi berbasis FFT di '
  'GPU; akumulasi FP32 beserta analisis galatnya; pengujian H2 di Linux native pada lebih banyak ukuran; dan sinyal SDR nyata.'),
 ('ai', '**Keterangan AI.** Teks Bab IV didrafkan oleh AI (Claude) dari hasil Bab III.'),
 ('h5', 'Pernyataan Penggunaan AI'),
 ('p',
  'Alat AI (Claude) dipakai untuk menyusun kerangka repositori, menulis harness pengukuran, uji kebenaran, notebook Colab, dan skrip grafik, menyusun draf teks paper, serta menyunting bahasa. '
  'Keterangan di bawah abstrak, setiap bab, tabel, gambar, dan potongan kode menyebutkan bagian yang dibantu AI; rincian per berkas ada di `AI_USAGE.md` pada repositori. Seluruh angka hasil '
  'eksperimen berasal dari log CSV yang dibangkitkan di mesin kelompok dan diverifikasi ulang terhadap log tersebut; tidak ada angka yang dibuat atau diubah oleh AI. Setiap anggota bertanggung jawab '
  'memahami dan mampu menjelaskan seluruh kode dan hasil.')]

KODE = {'kode_cpu': (['@njit(parallel=True, fastmath=False, cache=True)',
               'def _korelasi_prange(x, hc, out_len, m):',
               '    y = np.empty(out_len, dtype=np.complex64)',
               '    for n in prange(out_len):',
               '        acc = np.complex128(0.0)',
               '        for k in range(m):',
               '            acc += np.complex128(x[n + k]) * np.complex128(hc[k])',
               '        y[n] = np.complex64(acc)',
               '    return y'],
              'Inti kernel korelasi CPU (Numba). Iterasi n dibagi ke p thread oleh prange; hc adalah konjugat template.'),
 'kode_gpu': (['complex<double> acc = complex<double>(0.0, 0.0);',
               'for (int k = 0; k < m; ++k) {',
               '  complex<double> xv(x[i + k].real(), x[i + k].imag());',
               '  complex<double> hv(hc[k].real(), hc[k].imag());',
               '  acc += xv * hv;',
               '}',
               'y[i] = complex<float>((float)acc.real(), (float)acc.imag());'],
              'Badan cp.ElementwiseKernel korelasi GPU. Satu thread CUDA menghitung satu sampel keluaran y[i], sama dengan satu iterasi prange di CPU.')}

PENULIS = [{'nama': 'Monica Cania', 'nim': '2411511003', 'prodi': 'Teknik Komputer', 'universitas': 'Universitas Andalas', 'kota': 'Padang', 'email': ''}, {'nama': 'Aliyah Zahratul Salsa Dira', 'nim': '2411511011', 'prodi': 'Teknik Komputer', 'universitas': 'Universitas Andalas', 'kota': 'Padang', 'email': ''}]

AI_ABSTRAK = '**Keterangan AI.** Abstrak didrafkan oleh AI (Claude); angkanya diambil dari CSV kelompok dan dicek dengan cek_angka.py.'
