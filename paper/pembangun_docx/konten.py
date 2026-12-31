# -*- coding: utf-8 -*-
"""Isi paper (teks final). Markup: **tebal**, *miring*, `kode`, _{sub}, ^{sup}, [@KUNCI]."""

JUDUL = 'Kapan GPU Belum Sepadan: Studi Empiris Break-Even CPU Multi-Core dan GPU pada FFT dan Matched Filter Sinyal I/Q'

ABSTRAK = ('Pemilihan CPU multi-core atau GPU untuk FFT dan matched filter pada sinyal I/Q bergantung pada biaya transfer data. Penelitian ini mengukur FFT 1-D, STFT, dan matched filter pada sinyal sintetis '
 'berukuran 10^{4}–10^{7} sampel di dua laptop (6 dan 8 core) dan GPU Tesla T4. Waktu komputasi dan waktu transfer GPU diukur terpisah. Untuk FFT 1-D, GPU mulai lebih cepat pada ukuran antara 10^{4} '
 'dan 10^{5} sampel. Pada 10^{7} sampel, kernel cuFFT 54× lebih cepat daripada CPU, tetapi waktu totalnya hanya 2,6× lebih cepat karena 96% waktunya digunakan untuk transfer data. Untuk STFT, CPU '
 'lebih cepat hingga 10^{7} sampel, sedangkan dengan memori CPU yang dikunci (pinned), GPU mulai lebih cepat pada ukuran antara 10^{5} dan 10^{6} sampel. Pada 10^{7} sampel, matched filter paralel '
 'dengan delapan thread mencapai 0,85 kali kecepatan algoritma berbasis FFT sekuensial di laptop pertama dan 1,37 kali di laptop kedua (Windows). Dengan demikian, pilihan antara mengganti algoritma '
 'dan menambah thread bergantung pada mesin. Fungsi `scipy.fft` tidak mengalami percepatan di Windows karena paket SciPy untuk Windows dikompilasi tanpa multithreading FFT; di WSL2, percepatannya '
 'mencapai 2,46×.')

KATA_KUNCI = 'komputasi paralel, GPU, CuPy, Numba, FFT, matched filter, pemrosesan sinyal RF, speedup, metrik Karp–Flatt'

REF = {'CT': 'J. W. Cooley and J. W. Tukey, “An algorithm for the machine calculation of complex Fourier series,” *Mathematics of Computation*, vol. 19, no. 90, pp. 297–301, 1965.',
 'TUR': 'G. L. Turin, “An introduction to matched filters,” *IRE Transactions on Information Theory*, vol. 6, no. 3, pp. 311–329, 1960.',
 'BASH': 'S. Bash, D. Carpman, and D. Holl, “Radar pulse compression using the NVIDIA CUDA SDK,” in *Proc. High Performance Embedded Computing Workshop (HPEC)*, MIT Lincoln Laboratory, 2008.',
 'KIM': 'S. C. Kim and S. S. Bhattacharyya, “Implementation of a high-throughput low-latency polyphase channelizer on GPUs,” *EURASIP Journal on Advances in Signal Processing*, vol. 2014, art. 141, '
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
                 ['Memori', 'RAM 15,3 GB', 'RAM 15,4 GB (7,4 GB di WSL2)', 'VRAM 14,56 GB tersedia; bus 256-bit; 320,1 GB/s teoretis'],
                 ['Sistem operasi', 'Windows 11 (10.0.26300), tanpa WSL2', 'Windows 11 (10.0.26300) dan WSL2 (Linux 6.18, Ubuntu 24.04)', 'Linux 6.6 (Google Colab)'],
                 ['Python', '3.13.9, GIL aktif', '3.13.9, GIL aktif', '3.13.18, GIL aktif'],
                 ['Pustaka', 'NumPy 2.5.5, SciPy 1.18.1, Numba 0.68.1', 'NumPy 2.5.5, SciPy 1.18.1, Numba 0.68.1', 'NumPy 2.4.6, CuPy 14.0.1, CUDA runtime 13.0'],
                 ['Daya dan clock',
                  'Utama: Best performance, energy saver nonaktif, charger terhubung; psutil 3201 MHz. Pembanding: Balanced, energy saver aktif; psutil 2489–3201 MHz',
                  'Best performance, energy saver nonaktif, charger terhubung; psutil 2000 MHz (Windows), 1996 MHz (WSL2)',
                  'dikelola Google Colab']]},
 'impl': {'judul': 'Implementasi yang Dibandingkan',
          'lebar': [1000, 1360, 1260, 1260],
          'kepala': ['Kernel', 'Sekuensial (T_{1} absolut)', 'Paralel CPU', 'GPU'],
          'isi': [['FFT 1-D', 'numpy.fft.fft', 'scipy.fft.fft, workers = p', 'cupy.fft.fft'],
                  ['STFT, L = 1024', 'numpy.fft.fft, axis = 1', 'scipy.fft.fft, axis = 1, workers = p', 'cupy.fft.fft, axis = 1'],
                  ['Matched filter, M = 128', 'direct O(N·M) dan berbasis FFT O(N log N)', 'Numba prange, direct', 'ElementwiseKernel, direct']]},
 'be': {'judul': 'CPU Tercepat dan GPU Ujung-ke-Ujung (Median, ms; Rasio = CPU/GPU)',
        'lebar': [520, 1450, 1450, 1460],
        'kepala': ['N', 'FFT 1-D: CPU / GPU (rasio)', 'STFT: CPU / GPU (rasio)', 'Korelasi: CPU / GPU (rasio)'],
        'isi': [['10^{4}', '0,0342 / 0,166 (0,21)', '0,0204 / 0,212 (0,10)', '0,372 / 0,473 (0,79)'],
                ['10^{5}', '0,657 / 0,486 (1,35)', '0,166 / 0,488 (0,34)', '3,71 / 3,83 (0,97)'],
                ['10^{6}', '9,78 / 3,67 (2,66)', '2,86 / 7,13 (0,40)', '29,3 / 15,0 (1,95)'],
                ['10^{7}', '135 / 52,7 (2,56)', '30,0 / 50,3 (0,60)', '298 / 170 (1,75)']],
        'catatan': 'CPU tercepat dipilih dari semua implementasi dan semua p (mode Best performance); untuk korelasi: Numba p = 8 di N ≤ 10^{5}, FFT sekuensial di N ≥ 10^{6}. Rasio > 1 berarti GPU '
                   'lebih cepat.'},
 'kf': {'judul': 'Perhitungan Karp–Flatt untuk Korelasi Direct Paralel',
        'lebar': [500, 760, 740, 1080, 700, 1100],
        'kepala': ['N', 'e (p = 8)', 'S(∞) = 1/e', 'S_{rel} dibutuhkan', 'p^{*}', 'S_{abs} terukur p = 4 / 8'],
        'isi': [['10^{4}', '0,231', '4,32', '2,37', '4,03', '0,83 / 1,29'],
                ['10^{5}', '0,223', '4,48', '2,46', '4,23', '1,27 / 1,27'],
                ['10^{6}', '0,229', '4,37', '3,97', '33,4', '0,68 / 0,77'],
                ['10^{7}', '0,192', '5,20', '4,00', '14,1', '0,68 / 0,85']],
        'catatan': 'S_{rel} dibutuhkan = speedup relatif agar S_{abs} = 1; S(∞) dan p^{*} dihitung dengan (3) dari e terukur, bukan diukur langsung.'},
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
         'catatan': 'Komponen diukur sebagai skenario terpisah. Tanda –: transfer diukur pada sesi tambahan (Tabel [$transfer]).'},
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
 'omp': {'judul': 'Uji Konfigurasi Thread pada FFT Ter-batch 4096 × 1024 (Median 7 Run, Mode Best Performance)',
         'lebar': [1580, 800, 800, 1700],
         'kepala': ['Konfigurasi', 'S(2)', 'S(4)', 'cpu/wall (p = 2 / p = 4)'],
         'isi': [['tanpa kunci', '1,01', '1,01', '1,39 / 1,39'],
                 ['BLAS saja', '0,99', '0,99', '1,37 / 1,37'],
                 ['`OMP_NUM_THREADS=1` saja', '1,01', '1,02', '1,40 / 1,40'],
                 ['BLAS + OMP', '1,00', '1,05', '1,31 / 1,38']],
         'catatan': 'Rasio cpu/wall pada workers = 1 sudah 1,31–1,39 di semua konfigurasi.'},
 'pmode': {'judul': 'Pengaruh Mode Daya pada CPU (Median, ms)',
           'lebar': [2080, 1000, 1000, 800],
           'kepala': ['Besaran', 'Energy saver', 'Best performance', 'Rasio'],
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
         'lebar': [460, 860, 860, 660, 660, 680, 700],
         'kepala': ['N', 'Direct sekuensial', 'FFT sekuensial', 'Numba p = 1', 'Numba p = 8', 'GPU kernel', 'GPU total'],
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
             'catatan': 'FFT 1-D dan STFT: scipy.fft(workers = p); korelasi: Numba prange. S_{abs}(8) untuk korelasi; nilai > 1 berarti direct paralel lebih cepat dari implementasi sekuensial '
                        'tercepat. Sumber: results/tables/mesin_scaling.csv.'},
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
              'catatan': 'Rasio > 1 berarti GPU lebih cepat. Waktu GPU dari pengukuran utama (pageable), sama untuk ketiga kolom.'},
 'istilah': {'judul': 'Istilah yang Digunakan',
             'lebar': [1420, 3460],
             'kepala': ['Istilah', 'Arti'],
             'isi': [['Kernel', 'Fungsi komputasi yang diukur: FFT 1-D, STFT, atau korelasi'],
                     ['STFT', 'FFT pada banyak potongan sinyal pendek (frame 1024 titik) sekaligus; disebut juga FFT ter-batch'],
                     ['p (worker)', 'Jumlah thread CPU yang digunakan'],
                     ['Host', 'Sisi CPU beserta memorinya (RAM)'],
                     ['H2D / D2H', 'Penyalinan data dari host ke GPU / dari GPU ke host'],
                     ['Ujung-ke-ujung (total)', 'Waktu GPU lengkap: H2D, kernel, dan D2H'],
                     ['Pageable / pinned', 'Memori host biasa / memori host yang dikunci di RAM sehingga dapat diakses langsung oleh GPU'],
                     ['N^{*}', 'Titik impas: ukuran sinyal saat GPU mulai lebih cepat daripada CPU'],
                     ['S_{rel} / S_{abs}', 'Percepatan terhadap kode paralel pada p = 1 / terhadap kode sekuensial tercepat'],
                     ['Direct', 'Korelasi yang dihitung langsung dari definisinya, tanpa FFT'],
                     ['Plan cuFFT', 'Persiapan perhitungan FFT di GPU, dibuat sekali untuk setiap ukuran'],
                     ['Pemanasan', 'Run awal yang tidak dihitung dalam hasil'],
                     ['cpu/wall', 'Waktu CPU dibagi waktu nyata; nilainya mendekati jumlah core yang aktif'],
                     ['WSL2', 'Lingkungan Linux yang berjalan di dalam Windows']]},
 'transfer': {'judul': 'Rincian Waktu Transfer STFT dan Korelasi pada Sesi Tambahan (Median 10 Run, ms)',
              'lebar': [760, 620, 860, 860, 860, 920],
              'kepala': ['Kernel', 'N', 'H2D', 'Kernel', 'D2H', 'Total'],
              'isi': [['STFT', '10^{4}', '0,039', '0,027', '0,039', '0,163'],
                      ['', '10^{5}', '0,205', '0,046', '0,297', '0,602'],
                      ['', '10^{6}', '1,42', '0,111', '3,80', '7,40'],
                      ['', '10^{7}', '22,57', '0,743', '29,10', '58,29'],
                      ['Korelasi', '10^{4}', '0,042', '0,341', '0,041', '0,454'],
                      ['', '10^{5}', '0,192', '3,18', '0,269', '5,05'],
                      ['', '10^{6}', '1,41', '17,17', '4,07', '15,50'],
                      ['', '10^{7}', '22,42', '114,8', '30,41', '165,7']],
              'catatan': 'Transfer pageable. Pada korelasi N = 10^{6}, median kernel melebihi total; clock inti GPU tercatat 615 MHz sebelum dan 1590 MHz sesudah pengukuran. Sumber: '
                         'results/gpu_transfer/.'}}

GAMBAR = {'arsitektur': ('ieee:arsitektur.png',
                'Alur eksperimen: pembangkitan dan verifikasi data, eksekusi kernel di CPU dan GPU, uji kebenaran per skenario, pencatatan CSV, serta agregasi menjadi tabel dan gambar.'),
 'kebenaran': ('fig_kriteria_kebenaran.png', 'Galat relatif maksimum per N untuk setiap kernel dan implementasi, dibandingkan ambang 10^{-4} (garis putus-putus).'),
 'speedup_fft': ('fig_speedup_fft.png', 'Speedup relatif S(p) dan efisiensi E(p) FFT 1-D dengan `scipy.fft(workers=p)`. Garis putus-putus: ideal.'),
 'speedup_stft': ('fig_speedup_stft.png', 'Speedup relatif S(p) dan efisiensi E(p) STFT ter-batch dengan `scipy.fft(workers=p)`.'),
 'speedup_corr': ('fig_speedup_corr.png', 'Speedup relatif S(p) dan efisiensi E(p) korelasi direct dengan Numba `prange`.'),
 'kf_fft': ('fig_karp_flatt_fft.png', 'Kiri: metrik Karp–Flatt e(p) FFT 1-D per N. Kanan: speedup terukur pada N = 10^{7} dibandingkan hukum Amdahl yang dihitung dari e pada p = 2.'),
 'kf_stft': ('fig_karp_flatt_stft.png', 'Kiri: metrik Karp–Flatt e(p) STFT ter-batch per N. Kanan: speedup terukur pada N = 10^{7} dibandingkan hukum Amdahl yang dihitung dari e pada p = 2.'),
 'kf_corr': ('fig_karp_flatt_corr.png', 'Kiri: metrik Karp–Flatt e(p) korelasi direct per N. Kanan: speedup terukur pada N = 10^{7} dibandingkan hukum Amdahl yang dihitung dari e pada p = 2.'),
 'be_fft': ('fig_breakeven_gpu_fft.png', 'Waktu FFT 1-D terhadap N (skala log–log): CPU (sekuensial dan p = 8) dan GPU (kernel saja dan total dengan transfer). Daerah berarsir menandai titik impas.'),
 'be_stft': ('fig_breakeven_gpu_stft.png', 'Waktu STFT terhadap N (skala log–log): CPU dan GPU. Waktu total GPU tidak memotong kurva CPU dalam rentang uji.'),
 'be_corr': ('fig_breakeven_gpu_corr.png', 'Waktu korelasi terhadap N (skala log–log): sekuensial (direct dan berbasis FFT), Numba p = 8, dan GPU. Daerah berarsir menandai titik impas.'),
 'rincian_fft': ('fig_rincian_gpu_fft.png', 'Rincian waktu GPU untuk FFT 1-D: H2D, kernel, dan D2H dalam waktu absolut (kiri) dan sebagai proporsi dari jumlah ketiga komponen (kanan).'),
 'mode_daya': ('fig_mode_daya.png',
               'Pengaruh mode daya pada korelasi. Kiri: waktu Numba prange pada N = 10^{7} terhadap p; garis putus-putus: korelasi berbasis FFT sekuensial. Kanan: S_{abs} terhadap p untuk N = 10^{5} '
               'dan 10^{7}.'),
 'pinned': ('fig_pinned.png', 'Rasio waktu CPU tercepat terhadap GPU ujung-ke-ujung menurut jenis memori host (median). Di atas garis titik-titik, GPU lebih cepat.'),
 'mesin': ('fig_antar_mesin.png', 'Speedup relatif S(p) pada N = 10^{7} di dua laptop. `scipy.fft` hanya mengalami percepatan di WSL2.')}

ISI = [('h1', 'Pendahuluan'),
 ('h2', 'Latar Belakang'),
 ('p',
  'Penerima radio berbasis perangkat lunak (*software-defined radio*) mengubah sinyal radio menjadi aliran sampel kompleks I/Q. Setiap sampel memuat komponen sefase (I) dan kuadratur (Q), sehingga '
  'amplitudo dan fase sinyal dapat diolah secara digital. Dua operasi utama terhadap aliran tersebut adalah transformasi Fourier cepat (FFT) untuk analisis spektrum [@CT] dan matched filter untuk '
  'deteksi dan sinkronisasi [@TUR]. Matched filter dihitung sebagai korelasi antara sinyal dan sinyal acuan, sehingga dalam makalah ini istilah korelasi merujuk pada matched filter.'),
 ('p',
  'Laju sampel dapat mencapai jutaan sampel per detik, dan beban kedua operasi bertambah seiring panjang sinyal. Keduanya dapat diparalelkan pada CPU multi-core maupun GPU. Namun, GPU memiliki '
  'memori terpisah, sehingga data harus dikirim sebelum diproses dan hasilnya harus dikembalikan. Dengan demikian, jumlah unit komputasi yang lebih banyak tidak selalu menghasilkan waktu total yang '
  'lebih singkat.'),
 ('h2', 'Penelitian Terkait'),
 ('p',
  'Bash dkk. [@BASH] membandingkan cuFFT dengan FFTW [@FFTW] multi-core dan menerapkannya pada *pulse compression* pada radar. Kim dan Bhattacharyya [@KIM] merancang pemisah kanal (*polyphase '
  'channelizer*) berbasis GPU dengan throughput tinggi dan latensi rendah. Gunther dkk. [@GUN] mengimplementasikan rangkaian pemrosesan penerima radio di GPU dan menyimpan hasil antara di memori '
  'GPU, sehingga hanya keluaran akhir yang disalin kembali ke memori CPU.'),
 ('p',
  'Dari segi metodologi, Gregg dan Hazelwood [@GH] menyatakan bahwa perbandingan CPU dan GPU harus menyebutkan lokasi data dan perlakuan terhadap waktu transfer. Lee dkk. [@LEE] menunjukkan bahwa '
  'keunggulan GPU menyusut apabila kode CPU dioptimalkan secara setara. Penelitian ini menerapkan kedua prinsip tersebut pada pustaka Python (NumPy, SciPy, Numba, CuPy) dan CPU laptop, serta '
  'membandingkan paralelisasi dengan penggantian algoritma.'),
 ('h2', 'Masalah'),
 ('p',
  'GPU memiliki kemampuan komputasi yang tinggi, tetapi data harus disalin dari memori CPU (host) ke memori GPU dan sebaliknya melalui jalur PCIe. Selain itu, peluncuran kernel dan pembuatan plan '
  'cuFFT menimbulkan biaya yang hampir tidak bergantung pada ukuran sinyal N. Oleh karena itu, penelitian ini menjawab pertanyaan berikut: pada ukuran sinyal berapa GPU mulai lebih cepat daripada '
  'CPU multi-core, dan komponen biaya apa yang mendominasi pada ukuran kecil? Pada sisi CPU, diuji pula apakah paralelisasi algoritma lebih menguntungkan daripada penggantian algoritma.'),
 ('h2', 'Hipotesis'),
 ('p', '**H1 (titik impas).** Terdapat ukuran sinyal N^{*}, yaitu titik impas, sehingga untuk N < N^{*} GPU lebih lambat daripada CPU multi-core apabila waktu transfer diperhitungkan.'),
 ('p',
  '**H2 (mekanisme paralelisasi FFT).** Percepatan S(p) pada FFT 1-D dan STFT berbeda meskipun jumlah sampelnya sama, karena pada FFT 1-D pekerjaan dibagi di dalam satu transformasi panjang, '
  'sedangkan pada STFT pekerjaan dibagi antartransformasi pendek.'),
 ('p',
  '**H3 (batas paralelisme).** Pada matched filter, penggantian algoritma direct O(N·M) dengan algoritma berbasis FFT O(N log N) lebih menguntungkan daripada paralelisasi algoritma direct dengan p ≤ '
  '8 thread (S_{abs} < 1).'),
 ('h2', 'Kontribusi'),
 ('bullet', 'Penentuan titik impas CPU–GPU untuk tiga beban kerja pada N = 10^{4}–10^{7}.'),
 ('bullet', 'Pengukuran pengaruh jenis memori host (pageable dan pinned) terhadap keunggulan GPU.'),
 ('bullet', 'Perbandingan antara penggantian algoritma dan paralelisasi pada matched filter.'),
 ('bullet', 'Identifikasi penyebab `scipy.fft` tidak mengalami percepatan di Windows.'),
 ('bullet', 'Pengujian ulang kesimpulan pada mode daya, laptop, dan sistem operasi yang berbeda.'),
 ('h1', 'Metodologi dan Arsitektur'),
 ('h2', 'Arsitektur Eksperimen'),
 ('p',
  'Alur eksperimen disajikan pada Gambar [#arsitektur]. Data dibangkitkan oleh generator dan seed yang sama di setiap mesin, kemudian diverifikasi dengan hash. Kernel CPU dijalankan di laptop dengan '
  'p = 1, 2, 4, dan 8 thread, kemudian diulang di laptop kedua (Bab III-J). Kernel GPU dijalankan di Google Colab. Keluaran setiap skenario diuji kebenarannya, hasil pengukuran dicatat dalam CSV, '
  'dan seluruh tabel serta grafik dibuat dari CSV tersebut. Istilah yang digunakan dijelaskan pada Tabel [$istilah].'),
 ('gambar', 'arsitektur'),
 ('h2', 'Dataset dan Verifikasinya'),
 ('p',
  'Data utama berupa sinyal sintetis yang dibangkitkan dengan seed 2026 oleh `download_verified_datasets.py` versi 2.0.0 dari pengampu mata kuliah [@DATA], terdiri atas 15.000 frame (5 modulasi × 6 '
  'SNR) dan satu aliran kontinu 10.000.000 sampel QPSK dengan SNR 10 dB dalam format `complex64`. Berkas diverifikasi dengan SHA-256 terhadap `dataset_manifest.json`. Nilai hash aliran kontinu '
  'identik di kedua laptop, WSL2, dan Google Colab, sehingga semua mesin memproses sampel yang sama.'),
 ('p',
  'Uji tambahan (Bab III-H) menggunakan frame DeepSig RadioML 2016.10A [@RML] (220 kombinasi modulasi × SNR, lisensi CC BY-NC-SA 4.0) yang dirangkai menjadi aliran 10^{7} sampel. Aliran ini '
  'merupakan rangkaian untuk keperluan benchmark dan bukan sinyal kontinu nyata. SHA-256 berkas aslinya adalah `b29ccc25…3b3096e8c`; nilai lengkapnya tersedia di '
  '`results/radioml/rml_stream_info.json`.'),
 ('tabel', 'istilah'),
 ('h2', 'Kernel dan Implementasi'),
 ('p',
  'Implementasi yang dibandingkan disajikan pada Tabel [$impl]. Implementasi CPU menggunakan NumPy [@NP], SciPy [@SP], dan Numba [@NB], sedangkan implementasi GPU menggunakan CuPy [@CP]. Kernel '
  'korelasi paralel di CPU dan GPU menerapkan algoritma yang sama dan menjumlahkan dalam presisi ganda (`complex128`). Di CPU, hasilnya identik untuk semua p.'),
 ('tabel', 'impl'),
 ('p',
  'Inti kedua kernel korelasi ditunjukkan pada Gambar [#kode_cpu] dan [#kode_gpu]. Setiap sampel keluaran dihitung secara independen dari M sampel masukan, sehingga pekerjaan dapat dibagi tanpa '
  'sinkronisasi antar-thread. Perulangan luar dijalankan oleh thread CPU melalui `prange` atau oleh thread CUDA melalui indeks i.'),
 ('p',
  'Terdapat perbedaan presisi antar-pustaka: `numpy.fft` menghitung dalam `complex128` lalu membulatkan keluarannya ke `complex64`, sedangkan `scipy.fft` dan cuFFT menghitung dalam `complex64`. '
  'Karena perbedaan presisi dan implementasi tersebut, `numpy.fft` 2,9–3,5× (FFT 1-D) dan 2,7–7,3× (STFT) lebih lambat daripada `scipy.fft` dengan satu worker. Oleh karena itu, percepatan SciPy '
  'terhadap NumPy (1,8–7,9×) tidak ditafsirkan sebagai hasil paralelisasi, dan perbandingan CPU–GPU menggunakan implementasi CPU tercepat (`scipy.fft`).'),
 ('kode', 'kode_cpu'),
 ('kode', 'kode_gpu'),
 ('h2', 'Lingkungan'),
 ('p',
  'Spesifikasi mesin disajikan pada Tabel [$env] [@NV]. CPU dan GPU berada pada mesin yang berbeda, dan CPU Colab tidak digunakan dalam pengukuran. Versi pustaka dikunci dalam `uv.lock`. Hasil utama '
  'diukur di laptop 1 dengan mode Best performance, energy saver nonaktif, dan charger terhubung; istilah “laptop” tanpa keterangan merujuk pada laptop 1. Laptop 2 digunakan untuk replikasi, dan '
  'data kedua laptop tidak digabungkan.'),
 ('h2', 'Protokol Pengukuran'),
 ('p',
  'Setiap skenario CPU diukur lima kali setelah satu run pemanasan. Setiap skenario GPU diukur sepuluh kali setelah dua run pemanasan dan lima run penstabil, yaitu run tambahan agar clock GPU '
  'stabil. Waktu pemanasan mencakup kompilasi Numba dan pembuatan plan cuFFT serta dicatat terpisah. Waktu CPU diukur dengan `time.perf_counter()`, sedangkan waktu GPU diukur dengan `cp.cuda.Event` '
  'dan sinkronisasi eksplisit. Waktu H2D, kernel, D2H, dan total diukur sebagai skenario terpisah. Untuk STFT dan korelasi, waktu H2D dan D2H diukur dalam sesi Colab tambahan dengan protokol yang '
  'sama. Speedup (percepatan) dan efisiensi didefinisikan sebagai'),
 ('eq', 'S(p) = T_{1} / T_{p},     E(p) = S(p) / p'),
 ('p',
  'dengan T_{p} waktu eksekusi pada p thread. T_{1} relatif adalah waktu kode paralel pada p = 1, sedangkan T_{1} absolut adalah waktu kode sekuensial tercepat. S(p) tanpa keterangan berarti speedup '
  'relatif. Ukuran masalah dibuat tetap ketika p bertambah (strong scaling), berbeda dari weak scaling menurut Gustafson [@GUS]. Fraksi serial e, yaitu bagian pekerjaan yang secara efektif tidak '
  'terparalelkan, dihitung dengan metrik Karp–Flatt [@KF]'),
 ('eq', 'e = (1/S − 1/p) / (1 − 1/p)'),
 ('p', 'dan dibandingkan dengan hukum Amdahl [@AMD]'),
 ('eq', 'S(p) = 1 / (e + (1 − e)/p)'),
 ('p',
  'Setiap run dicatat dalam CSV beserta metadata lingkungannya, kecuali uji konfigurasi thread (Bab II-F) yang hanya menyimpan median. Rinciannya adalah 640 run untuk hasil utama (320 CPU dan 320 '
  'GPU), 320 run CPU dalam mode energy saver, 160 run GPU pertama untuk analisis biaya pemanasan, 200 run RadioML, 280 dan 2.160 run pada dua uji memori pinned, 480 run pada uji transfer tambahan, '
  'serta 640 run CPU di laptop kedua (320 di Windows dan 320 di WSL2). Median digunakan sebagai ukuran utama; rata-rata ± simpangan baku untuk seluruh skenario tersedia di '
  '`results/tables/agregat_waktu.csv`.'),
 ('tabel', 'env'),
 ('h2', 'Penguncian Thread'),
 ('p',
  'Pustaka BLAS (`OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `BLIS_NUM_THREADS`) dikunci pada satu thread agar baseline sekuensial tidak menggunakan banyak core. Penguncian tersebut diverifikasi '
  'dengan `threadpoolctl`. `OMP_NUM_THREADS` tidak dikunci karena penguncian tersebut menonaktifkan paralelisme `scipy.fft(workers=p)` di Linux: di laptop 2 dengan WSL2, S(4) FFT ter-batch sebesar '
  '1,55 bila hanya BLAS yang dikunci dan 0,97 bila `OMP_NUM_THREADS` = 1.'),
 ('p', 'Pengaruh penguncian di laptop 1 diuji pada empat konfigurasi, masing-masing sebanyak tujuh run dalam proses baru, dengan FFT 1-D 2^{22} titik dan FFT ter-batch 4096 × 1024 (Tabel [$omp]).'),
 ('tabel', 'omp'),
 ('p',
  'Tidak ada konfigurasi yang menghasilkan percepatan: S(p) sebesar 0,99–1,05 untuk FFT ter-batch dan 0,98–1,05 untuk FFT 1-D. Rasio cpu/wall sebesar 1,31–1,40 telah muncul pada workers = 1 dan '
  'tidak meningkat bersama p. Dalam mode energy saver, S(p) lebih bervariasi (0,78–1,37), tetapi rasio cpu/wall paling tinggi 1,36. Dengan demikian, `scipy.fft(workers=p)` tidak menambah jumlah core '
  'yang aktif di laptop 1; penyebabnya dibahas pada Bab III-B.'),
 ('h2', 'Kriteria Kebenaran'),
 ('p', 'Hasil dinyatakan benar jika'),
 ('eq', 'ε = ‖a − b‖_{2} / ‖a‖_{2} < 10^{−4}'),
 ('p',
  'dengan a keluaran implementasi sekuensial acuan (`numpy.fft` untuk FFT 1-D dan STFT, korelasi direct untuk matched filter) dan b keluaran yang diuji; norma dihitung dalam `complex128`. '
  '`np.allclose` dengan toleransi bawaan tidak digunakan karena ambangnya ditujukan untuk `float64` dan menolak hasil korelasi berbasis FFT yang benar. Pemeriksaan dilakukan pada keluaran run '
  'terakhir setiap skenario, dan hasilnya dicatat pada semua baris CSV skenario tersebut. Seluruh 34 uji unit lolos.'),
 ('h2', 'Reproduktibilitas'),
 ('p',
  'Benchmark utama CPU diulang dengan satu perintah, `python bench/run_all.py`, yang mencakup verifikasi data, uji kebenaran, pengukuran, serta pembuatan seluruh tabel dan gambar dari CSV resmi. '
  'Skrip berhenti apabila terjadi kegagalan. Uji tambahan CPU dijalankan dengan skrip terpisah yang tercantum di README. Eksperimen GPU dijalankan dari satu notebook Colab, sedangkan replikasi di '
  'laptop kedua dijalankan dengan `bench/run_mesin.py`. Kode, log CSV, dan pembangun makalah tersedia di github.com/monicacania11-dev/sispar-topik-a.'),
 ('h2', 'Alternatif yang Dipertimbangkan'),
 ('p', 'Pendekatan berikut dipertimbangkan tetapi tidak digunakan.'),
 ('bullet',
  '**Paralelisme berbasis proses** (`multiprocessing`, joblib). Kernel Numba tidak terhambat oleh GIL (kunci interpreter Python), sehingga proses terpisah hanya menambah biaya penyalinan data 80 MB '
  'per proses.'),
 ('bullet', '**FFT buatan sendiri di Numba.** Numba tidak mendukung `np.fft` dalam mode `@njit`, dan implementasi sederhana tidak setara dengan pustaka yang telah dioptimalkan.'),
 ('bullet', '**Kernel GPU dengan pembagian blok di shared memory.** Algoritmanya berbeda dari versi CPU, sehingga perbandingan arsitektur menjadi tidak setara.'),
 ('bullet', '**Perkalian matriks-vektor dengan jendela bergeser di GPU.** Matriks yang dibentuk memerlukan 10,24 GB pada N = 10^{7}.'),
 ('bullet', '**Klaster multi-node** (Ray, Dask, MPI). Beban kerja dapat ditampung oleh satu mesin, sehingga klaster hanya menambah biaya komunikasi.'),
 ('h1', 'Hasil dan Pembahasan'),
 ('p', 'Setiap hasil dibahas menurut tiga hal: pola, penyebab teknis beserta buktinya, dan rekomendasi.'),
 ('h2', 'Validasi Kebenaran'),
 ('gambar', 'kebenaran'),
 ('p',
  '**Pola.** Galat relatif semua skenario pada hasil utama berada antara 1,2 × 10^{−7} dan 2,9 × 10^{−7} dan tidak bertambah terhadap N (Gambar [#kebenaran]). **Penyebab.** Nilai tersebut sesuai '
  'dengan presisi `complex64` (galat pembulatan 5,96 × 10^{−8}), dan kernel korelasi paralel mengakumulasi dalam `complex128`. **Rekomendasi.** Seluruh skenario layak dianalisis karena galatnya '
  'lebih dari 300 kali di bawah ambang.'),
 ('h2', 'Strong Scaling CPU'),
 ('p',
  '**Pola.** `scipy.fft(workers=p)` tidak mengalami percepatan. S(p) sebesar 0,98–1,19 untuk FFT 1-D dan 0,68–1,12 untuk STFT (Tabel [$s_fft], Gambar [#speedup_fft] dan [#speedup_stft]). Selisih '
  'antara NumPy dan SciPy pada Gambar [#be_fft] dan [#be_stft] berasal dari perbedaan presisi dan implementasi pustaka (Bab II-C), bukan dari paralelisme. Nilai Karp–Flatt kedua kernel berada antara '
  '0,76 dan 1,93 tanpa tren (Gambar [#kf_fft] dan [#kf_stft]). Sebaliknya, korelasi Numba mencapai S(8) = 3,05–3,41, dengan E(2) = 0,94–1,00 untuk N ≥ 10^{5} dan E(8) = 0,38–0,43 (Tabel [$s_corr], '
  'Gambar [#speedup_corr]).'),
 ('tabel', 's_fft'),
 ('tabel', 's_corr'),
 ('gambar', 'speedup_fft'),
 ('gambar', 'speedup_stft'),
 ('gambar', 'kf_fft'),
 ('p',
  '**Penyebab.** Nilai e sebesar 0,76–1,93 tanpa tren menunjukkan bahwa pekerjaan FFT tidak dibagi. Berkas konfigurasi SciPy 1.18.1 mengaktifkan `DUCC0_NO_LOWLEVEL_THREADING` apabila pustaka FFT '
  'dikompilasi dengan GCC di Windows [@SPS], dan paket Windows x64 yang digunakan dibangun dengan GCC. Argumen `workers=p` diterima, tetapi tidak berpengaruh. Hasil di laptop 2 menunjukkan pengaruh '
  'paket tersebut: `scipy.fft` tidak mengalami percepatan di Windows, tetapi mengalami percepatan di WSL2 (Bab III-J). Untuk korelasi dengan N ≥ 10^{5}, e meningkat terhadap p, misalnya 0,001, '
  '0,095, dan 0,223 untuk p = 2, 4, dan 8 pada N = 10^{5} (Gambar [#kf_corr]), yang menunjukkan biaya tambahan (overhead) paralelisasi yang meningkat bersama p. Pada p = 8, jumlah thread melebihi 6 '
  'core fisik laptop 1. Pengaruh kenaikan clock otomatis (clock boost) tidak diukur karena psutil di Windows tidak melaporkannya.'),
 ('gambar', 'kf_stft'),
 ('gambar', 'speedup_corr'),
 ('gambar', 'kf_corr'),
 ('p',
  '**Rekomendasi.** Di Windows, `scipy.fft` cukup dijalankan dengan satu worker; FFT paralel sebaiknya dijalankan di Linux atau WSL2. Untuk korelasi direct di laptop 1 dengan N ≥ 10^{5}, p = 4 sudah '
  'memberikan 80–100% dari S(8).'),
 ('h2', 'Dua Mekanisme Paralelisasi FFT (H2)'),
 ('p',
  '**Pola.** Di Windows, FFT 1-D dan STFT tidak mengalami percepatan di kedua laptop, sehingga H2 tidak dapat diuji. Di laptop 2 dengan WSL2, keduanya mengalami percepatan pada N ≥ 10^{6}: S terbaik '
  'FFT 1-D sebesar 2,46 dan 1,83 pada N = 10^{6} dan 10^{7}, sedangkan STFT 1,77 dan 1,57 (Tabel [$mesin_s]). **Penyebab.** Pekerjaan terbukti dibagi: pada uji diagnostik di WSL2, rasio cpu/wall FFT '
  '1-D naik dari 1,26 (p = 1) menjadi 2,75 (p = 4). Namun, selisih kedua mekanisme tidak konsisten. Pada ukuran 2^{22} titik, S(4) FFT 1-D 1,60 dan FFT ter-batch 1,55 bila BLAS dikunci, tetapi 1,51 '
  'dan 1,65 tanpa kunci. **Rekomendasi.** H2 didukung sebagian dan hanya diuji di satu mesin. Pemilihan metode sebaiknya didasarkan pada kebutuhan resolusi frekuensi dan waktu eksekusi, bukan pada '
  'S(p); di WSL2, STFT tetap 4,6× lebih cepat daripada FFT 1-D pada N = 10^{7}.'),
 ('h2', 'Titik Impas CPU–GPU dan Anatomi Biaya (H1)'),
 ('tabel', 'be'),
 ('p',
  '**Pola.** Untuk FFT 1-D, GPU 4,8× lebih lambat pada N = 10^{4} dan 1,4–2,7× lebih cepat pada N ≥ 10^{5}, sehingga 10^{4} < N^{*} < 10^{5} (Tabel [$be], Gambar [#be_fft]). Untuk korelasi, CPU '
  'lebih cepat pada N ≤ 10^{5} (GPU 1,27× dan 1,03× lebih lambat), sedangkan GPU 1,75–1,95× lebih cepat pada N ≥ 10^{6}, sehingga 10^{5} < N^{*} < 10^{6} (Gambar [#be_corr]). Untuk STFT, CPU lebih '
  'cepat pada seluruh rentang uji: GPU 10,4× lebih lambat pada N = 10^{4} dan masih 1,7× lebih lambat pada N = 10^{7} (Gambar [#be_stft]).'),
 ('gambar', 'be_fft'),
 ('p',
  '**Penyebab.** Untuk FFT 1-D, transfer merupakan komponen terbesar pada semua N (Gambar [#rincian_fft], Tabel [$gpu]). H2D dan D2H mengambil 53% dari waktu total pada N = 10^{4} (63% dari jumlah '
  'ketiga komponen) dan 96% di N = 10^{7}. Pada N = 10^{7}, kernel cuFFT hanya 2,51 ms, 54× lebih cepat daripada FFT CPU terbaik (135 ms), tetapi waktu ujung-ke-ujung hanya 2,6× lebih cepat. Laju '
  'transfer efektif hanya 3,6 GB/s untuk H2D dan 2,8 GB/s untuk D2H, di bawah batas teoretis PCIe 3.0 x16 [@NV], karena array host bersifat pageable (Bab III-I).'),
 ('gambar', 'be_stft'),
 ('gambar', 'be_corr'),
 ('gambar', 'rincian_fft'),
 ('tabel', 'gpu'),
 ('p',
  'Untuk STFT, transfer juga merupakan komponen terbesar: pada pengukuran utama, kernel hanya 1,4–12% dari total, dan pada sesi tambahan, H2D dan D2H mencakup 74–99% dari jumlah ketiga komponen '
  '(Tabel [$transfer]). Waktu GPU untuk STFT dan FFT 1-D pada N = 10^{7} adalah 50,3 dan 52,7 ms, dengan jumlah data yang dipindahkan hampir sama, yaitu sekitar 80 MB per arah. Perbedaannya terletak '
  'pada CPU: STFT selesai dalam 31,2 ms dengan satu worker, 4,3× lebih cepat daripada FFT 1-D (135 ms). Pengaruh cache tidak diukur.'),
 ('tabel', 'transfer'),
 ('p',
  'Pada ukuran kecil terdapat tiga biaya tetap utama. Pertama, pembuatan plan cuFFT: pada sesi Colab baru, dua run pemanasan FFT pada N = 10^{4} membutuhkan 62,3 ms, sedangkan satu run normal hanya '
  '0,064 ms; untuk STFT angkanya 175 ms berbanding 0,039 ms (Tabel [$warm]). Nilai tersebut mencakup inisialisasi pustaka. Korelasi tidak menggunakan plan, sehingga waktu pemanasannya hanya 1,1–1,6 '
  'kali dua run normal. Kedua, peluncuran kernel: dari N = 10^{4} ke 10^{5}, data bertambah 10×, sedangkan waktu kernel hanya naik dari 0,050 menjadi 0,056 ms untuk FFT dan dari 0,026 menjadi 0,038 '
  'ms untuk STFT. Ketiga, latensi transfer: H2D 80 kB membutuhkan 0,047 ms, atau setara hanya 1,70 GB/s. Biaya plan hanya dibayar sekali untuk ukuran yang tetap, sedangkan dua biaya lainnya muncul '
  'pada setiap pemanggilan.'),
 ('p',
  'Untuk korelasi, kernel mendominasi: 76% total pada N = 10^{4}, 75% di 10^{5}, 78% di 10^{6}, dan 68% di 10^{7}, karena komputasinya O(N·M) sedangkan transfernya O(N). Pada sesi tambahan, H2D dan '
  'D2H hanya mencakup 13–32% dari jumlah ketiga komponen. Laju komputasi pada N = 10^{7} setara 88,6 GFLOP/s presisi ganda (1,28 × 10^{9} perkalian-tambah kompleks × 8 FLOP dalam 0,116 s), atau '
  '34,8% dari puncak FP64 T4 sebesar 254,4 GFLOPS [@DELL]. Penjumlahan dalam `complex128` menggunakan unit presisi ganda (FP64), yang kecepatannya di T4 hanya 1/32 dari presisi tunggal (FP32).'),
 ('tabel', 'warm'),
 ('p',
  'Dinyatakan sebagai throughput, yaitu jumlah sampel yang diproses per detik, pada N = 10^{7}, CPU tercepat memproses 74,1, 332,8, dan 33,6 juta sampel/s untuk FFT 1-D, STFT, dan korelasi, '
  'sedangkan GPU ujung-ke-ujung memproses 189,7, 198,8, dan 58,9 juta sampel/s. Berdasarkan pengukuran tersebut, FFT 1-D dan STFT di GPU dibatasi oleh transfer data (*communication-bound*), '
  'sedangkan korelasi dibatasi oleh komputasi (*compute-bound*).'),
 ('p',
  '**Rekomendasi.** Pada transfer pageable, H1 diterima untuk FFT 1-D dan korelasi. Untuk STFT, titik impas tidak teramati hingga N = 10^{7}. Waktu total GPU pada sesi tambahan menghasilkan rentang '
  'titik impas yang sama untuk ketiga kernel. Apabila resolusi frekuensi 1024 titik mencukupi, STFT di CPU lebih disarankan; STFT tidak menggantikan FFT 1-D panjang karena keluarannya berbeda. Untuk '
  'FFT 1-D, waktu transfer dikurangi dengan memori pinned (Bab III-I). Pelaksanaan transfer dan komputasi secara bersamaan serta penyimpanan hasil antara di GPU [@GUN] tidak diuji. Untuk korelasi, '
  'GPU disarankan pada N ≥ 10^{6}.'),
 ('h2', 'Kapan Paralelisme Tidak Menguntungkan (H3)'),
 ('p',
  '**Pola.** Pada p ≤ 2, korelasi direct paralel lebih lambat daripada korelasi berbasis FFT sekuensial pada semua N (S_{abs} 0,25–0,81). Pada p = 8, direct paralel lebih cepat pada N = 10^{4} dan '
  '10^{5} (S_{abs} 1,29 dan 1,27), tetapi lebih lambat pada N = 10^{6} dan 10^{7} (0,77 dan 0,85), sebagaimana ditunjukkan pada Gambar [#be_corr] dan Tabel [$kf].'),
 ('tabel', 'kf'),
 ('p',
  '**Penyebab.** Berdasarkan persamaan (3), jumlah thread agar direct paralel menyamai T_{1} absolut adalah p^{*} = (1 − e)/(1/S_{rel} − e). Dengan e terukur sebesar 0,19–0,23, speedup relatif tidak '
  'dapat melebihi S(∞) = 1/e = 4,32–5,20. Pada N ≤ 10^{5}, direct pada p = 1 hanya 2,4–2,5× lebih lambat daripada FFT sekuensial, sehingga p^{*} = 4,03–4,23. Pada N ≥ 10^{6}, direct 4,0× lebih '
  'lambat, sehingga p^{*} meningkat menjadi 14,1–33,4 thread dan melebihi 12 core logis. **Rekomendasi.** Di laptop 1, H3 diterima untuk N ≥ 10^{6} dan ditolak untuk N ≤ 10^{5} pada p = 8. Hasil di '
  'laptop 2 berbeda pada N = 10^{7} (Bab III-J). Korelasi berbasis FFT disarankan sebagai pilihan awal, sedangkan direct paralel perlu diuji di mesin tujuan. Korelasi berbasis FFT yang diparalelkan '
  'tidak diuji.'),
 ('h2', 'Pengaruh Mode Daya'),
 ('p',
  'Pengukuran CPU pertama berlangsung ketika energy saver aktif tanpa disengaja. Data tersebut dibandingkan dengan pengukuran ulang dalam mode Best performance pada mesin, kode, dan data yang sama '
  '(Tabel [$pmode], Gambar [#mode_daya]).'),
 ('p',
  '**Pola.** Pada N = 10^{7}, mode Best performance mempercepat semua implementasi CPU 1,3–2,1×, tetapi tidak merata: korelasi Numba 2,05–2,08× lebih cepat pada p ≤ 4, sedangkan pada p = 8 hanya '
  '1,48×. Akibatnya, S(8) turun dari 4,78 menjadi 3,41, S_{abs}(8) turun dari 1,12 menjadi 0,85, dan p^{*} naik dari 6,6 menjadi 14,1 thread. **Penyebab.** Energy saver membatasi clock CPU: psutil '
  'mencatat 2489 MHz pada seluruh run FFT, dibandingkan 3201 MHz dalam mode Best performance. Penyebab perbedaan antara p ≤ 4 dan p = 8 tidak diukur. **Rekomendasi.** Mode daya harus dilaporkan dan '
  'disamakan sebelum hasil dibandingkan.'),
 ('tabel', 'pmode'),
 ('gambar', 'mode_daya'),
 ('h2', 'Profil Memori'),
 ('p',
  'Tabel [$mem] memuat tambahan memori puncak setiap kernel CPU, yaitu selisih memori fisik proses (RSS) tertinggi selama run dan RSS setelah masukan dimuat. Setiap skenario diukur dalam proses '
  'baru. **Pola.** Pada N ≥ 10^{6}, tambahan memori sebanding dengan ukuran masukan: `numpy.fft` 9,0× untuk FFT 1-D dan 5,0× untuk STFT, `scipy.fft` 3,0× dan 2,0×, korelasi direct sekuensial 3,0×, '
  'Numba 2,0×, dan korelasi berbasis FFT 1,8× pada N = 10^{7}. Pada N = 10^{7}, FFT 1-D NumPy memesan 720,1 MB untuk masukan 80 MB. Kenaikan p dari 1 ke 8 mengubah memori paling besar 0,1 MB. Pada N '
  '≤ 10^{5}, tambahannya hanya 0,24–7,8 MB. **Penyebab.** `numpy.fft` menghitung dalam `complex128`, sedangkan `scipy.fft` mempertahankan `complex64`. Pada Numba, semua thread menulis ke satu larik '
  'keluaran. Korelasi berbasis FFT memproses sinyal per blok (overlap-save). **Rekomendasi.** `scipy.fft` dalam `complex64` disarankan untuk sinyal panjang, dan jumlah thread dapat dipilih '
  'berdasarkan waktu karena tidak memengaruhi memori.'),
 ('tabel', 'mem'),
 ('p',
  'Di GPU, memory pool CuPy (memori yang dicadangkan pustaka) memegang 3,0× ukuran masukan untuk FFT 1-D dan 2,0× untuk STFT dan korelasi pada N ≥ 10^{5}. FFT 1-D pada N = 10^{4} merupakan '
  'pengecualian, yaitu 88,9 MB untuk masukan 0,08 MB; penyebabnya tidak diukur. Kebutuhan terbesar pada N = 10^{7} (240,0 MB) hanya 1,5% dari VRAM T4, sehingga memori GPU bukan pembatas.'),
 ('h2', 'Uji pada Rangkaian Frame RadioML 2016.10A'),
 ('tabel', 'rml'),
 ('p',
  'Tabel [$rml] memuat hasil korelasi pada rangkaian frame RadioML. **Pola.** Semua skenario (200 run) lolos kriteria kebenaran dengan galat relatif maksimum 2,4 × 10^{−7}. Waktu kernel GPU pada N = '
  '10^{7} adalah 115,6 ms, sama dengan pada aliran sintetis (115,6 ms), dan GPU ujung-ke-ujung 2,0× lebih cepat daripada CPU tercepat (FFT sekuensial, 344,0 ms). Pada N = 10^{7}, Numba mencapai S(8) '
  '= 3,68, tetapi lebih lambat daripada korelasi berbasis FFT sekuensial (S_{abs}(8) = 0,97). Pada N = 10^{5}, urutan implementasi CPU berbeda dari aliran sintetis. **Penyebab.** Jumlah operasi '
  'kernel tidak bergantung pada nilai sampel, sehingga waktu GPU tidak berubah. Waktu CPU diukur dalam sesi yang berbeda, yaitu 0,7–1,9× waktu sintetis, sehingga pengaruh data tidak dapat dipisahkan '
  'dari variasi antarsesi. **Rekomendasi.** Perbandingan waktu CPU sebaiknya dilakukan dalam satu sesi pengukuran. Dua log lain di `results/radioml/` (run CPU pertama dan pembanding sintetis, '
  'masing-masing 120 run) tidak digunakan dalam tabel.'),
 ('h2', 'Perbandingan Memori Pinned dan Pageable'),
 ('p',
  'Sebagai eksperimen pengganti Iso-Core, yaitu uji yang memerlukan klaster, memori host pinned (`cupyx.empty_pinned`) dibandingkan dengan pageable (array NumPy) dalam sesi Colab tersendiri. Uji '
  'pertama (280 run, FFT saja) tidak stabil, dan clock inti GPU (SM) pada N ≤ 10^{6} hanya 585 MHz. Uji kedua (2.160 run) menggunakan urutan skenario acak, 30 run per skenario, beban GPU minimal 5 '
  'ms sebelum setiap run, dan pencatatan clock, serta mencakup STFT dan korelasi. Hasil berikut berasal dari uji kedua, sedangkan data uji pertama tetap disimpan. Uji kedua lolos pada semua 136 '
  'pemeriksaan kebenaran dengan galat relatif maksimum 2,9 × 10^{−7}.'),
 ('tabel', 'pin'),
 ('p',
  '**Pola.** Pinned lebih cepat daripada pageable untuk ketiga kernel pada semua N (Tabel [$pin], Gambar [#pinned]). Apabila data sudah berada di memori pinned, percepatannya 1,3–3,6× untuk FFT 1-D, '
  '1,4–3,9× untuk STFT, dan 1,2–1,3× untuk korelasi; dengan biaya salin menjadi 1,2–1,8×, 1,2–1,8×, dan 1,1–1,2×. Titik impas FFT 1-D tetap berada pada 10^{4} < N^{*} < 10^{5}. Untuk STFT, GPU '
  'dengan pinned 2,05× dan 2,25× lebih cepat daripada CPU pada N = 10^{6} dan 10^{7}, sehingga 10^{5} < N^{*} < 10^{6}; apabila data harus disalin terlebih dahulu, rasionya hanya 1,03× dan 1,05×. '
  'Untuk korelasi, GPU lebih cepat pada semua N, termasuk dengan pageable (1,21–2,22×).'),
 ('p',
  '**Penyebab.** Untuk H2D, CuPy 14.0.1 menyalin array pageable ke buffer pinned internal sebelum pengiriman. Pada N = 10^{7}, jumlah waktu H2D pinned (6,66 ms) dan biaya salin (15,2 ms) adalah 21,9 '
  'ms, sedangkan waktu H2D pageable 21,5 ms. Untuk D2H pada N = 10^{7}, waktunya 30,5 ms bila array hasil selalu baru, 18,1 ms bila array pageable digunakan ulang, dan 6,14 ms dengan pinned; jadi '
  '51% selisihnya berasal dari pembuatan array baru. Pergeseran titik impas korelasi dibandingkan pengukuran utama terjadi bersamaan dengan perubahan clock: pada N = 10^{5}, total pageable turun '
  'dari 3,83 ms di sesi utama menjadi 1,67 ms (2,3×), sedangkan clock SM naik dari 705–735 MHz menjadi 1530–1590 MHz.'),
 ('p',
  '**Batasan.** Sebanyak 43 dari 2.160 run lebih lama dari 1,5× median skenarionya; seluruhnya tetap digunakan. Waktu CPU berasal dari mesin dan sesi lain, sehingga selisih 3–5% pada STFT dengan '
  'biaya salin tidak ditafsirkan sebagai keunggulan GPU.'),
 ('p',
  '**Rekomendasi.** Data sebaiknya ditulis langsung ke buffer pinned sejak akuisisi sinyal, dan buffer hasil digunakan ulang. Dengan cara tersebut, STFT pada N ≥ 10^{6} layak dijalankan di GPU. '
  'Apabila pinned tidak dapat digunakan, pemakaian ulang array hasil menurunkan waktu total FFT 1-D pada N = 10^{7} dari 54,5 menjadi 42,3 ms.'),
 ('gambar', 'pinned'),
 ('h2', 'Replikasi di Laptop Kedua'),
 ('p',
  'Seluruh pengukuran CPU diulang di laptop 2 dengan kode, data, dan versi pustaka yang sama, di Windows dan WSL2 (masing-masing 320 run). Semua skenario lolos kriteria kebenaran dengan galat '
  'relatif maksimum 2,4 × 10^{−7}. Pengaruh perangkat keras dinilai dari kedua kolom Windows, sedangkan pengaruh sistem operasi dinilai dari kedua kolom laptop 2.'),
 ('tabel', 'mesin_s'),
 ('gambar', 'mesin'),
 ('p',
  '**Pola.** Pada N ≥ 10^{6}, `scipy.fft` tidak mengalami percepatan di Windows pada kedua laptop, tetapi mengalami percepatan di WSL2 (Tabel [$mesin_s], Gambar [#mesin]). Dibandingkan dengan '
  'Windows di laptop yang sama, waktu CPU tercepat pada N = 10^{7} turun dari 156,7 menjadi 119,7 ms untuk FFT 1-D dan dari 36,0 menjadi 26,0 ms untuk STFT. Sebaliknya, korelasi Numba pada p = 8 '
  'lebih lambat di WSL2 (431,6 berbanding 289,8 ms). Untuk H3, S_{abs}(8) pada N = 10^{7} adalah 0,85 di laptop 1, 1,37 di laptop 2 dengan Windows, dan 0,89 dengan WSL2. Pada N = 10^{6}, ketiganya '
  'di bawah 1, dengan nilai tertinggi 0,98 di laptop 2 dengan Windows.'),
 ('tabel', 'mesin_be'),
 ('p',
  'Titik impas lebih stabil antarmesin daripada H3 (Tabel [$mesin_be]). STFT di CPU selalu lebih cepat daripada GPU pageable. Titik impas FFT 1-D berada pada 10^{4} < N^{*} ≤ 10^{5} di ketiga '
  'lingkungan (rasio 1,00–1,88 pada N = 10^{5}). Untuk korelasi, CPU dan GPU hampir setara pada N yang sama (rasio korelasi 0,97–1,17).'),
 ('p',
  '**Penyebab.** Perbedaan `scipy.fft` antara Windows dan WSL2 berasal dari konfigurasi kompilasi paketnya (Bab III-B). Pada H3, laptop 2 memiliki 8 core fisik, sehingga p = 8 tidak melebihi jumlah '
  'core fisiknya; e terukur pada p = 8 adalah 0,111, berbanding 0,192 di laptop 1. Penyebab korelasi lebih lambat di WSL2 tidak diukur. **Rekomendasi.** Kesimpulan mengenai STFT dan titik impas FFT '
  '1-D berlaku di kedua laptop, sedangkan H3 pada N = 10^{7} tidak dapat digeneralisasi dari satu mesin. Beberapa skenario memuat run lambat (contoh: FFT 1-D p = 4 di WSL2 pada N = 10^{6}: '
  '4,57–10,12 ms), sehingga selisih di bawah sebaran antar-run tidak ditafsirkan.'),
 ('h2', 'Stabilitas Pengukuran'),
 ('p',
  'Median digunakan karena sebagian skenario memuat run lambat. Simpangan baku melebihi 25% dari median di 9 dari 64 skenario CPU dan 9 dari 32 skenario GPU, seluruhnya pada N ≤ 10^{6}; pada N = '
  '10^{7}, nilainya paling besar 6,7% (CPU) dan 11,1% (GPU). Pada sesi transfer tambahan, batas tersebut dilampaui di 18 dari 48 skenario, juga pada N ≤ 10^{6}. Terdapat empat hal yang perlu dicatat '
  'pada pengukuran utama. Pertama, simpangan baku korelasi CPU dengan p = 4 mencapai 26% (N = 10^{5} dan 10^{6}). Kedua, dua run pertama kernel korelasi GPU pada N = 10^{6} masih 25,2 dan 25,4 ms, '
  'sedangkan median kernel 11,7 ms; clock SM tercatat 735 MHz sebelum dan 1590 MHz sesudahnya. Ketiga, D2H FFT pada N = 10^{6} (median 3,99 ms) melebihi total ujung-ke-ujung (3,67 ms), sehingga '
  'jumlah komponennya 1,56× total; penyebabnya tidak diukur. Keempat, kernel FFT GPU pada N = 10^{5} memuat satu pencilan (0,260 ms; median 0,056 ms).'),
 ('h1', 'Kesimpulan dan Keterbatasan'),
 ('p',
  '**Jawaban pertanyaan riset.** Dengan memori pageable, GPU mulai lebih cepat daripada CPU multi-core pada 10^{4} < N^{*} < 10^{5} untuk FFT 1-D dan 10^{5} < N^{*} < 10^{6} untuk matched filter. '
  'Untuk STFT, CPU tetap 1,7–10,4× lebih cepat hingga N = 10^{7}, sehingga titik impas tidak teramati. Pada N = 10^{4}, komponen terbesar waktu GPU adalah transfer untuk FFT 1-D (53% dari total) dan '
  'kernel untuk matched filter (76%). Pembuatan plan cuFFT beserta inisialisasinya lebih lama (62,3 ms), tetapi hanya sekali untuk setiap ukuran.'),
 ('p',
  '**Jawaban hipotesis.** H1 diterima untuk FFT 1-D dan matched filter; untuk STFT, titik impas hanya teramati dengan memori pinned (10^{5} < N^{*} < 10^{6}). H2 didukung sebagian: di WSL2, S '
  'terbaik FFT 1-D melebihi STFT pada N = 10^{6} dan 10^{7}, tetapi selisihnya tidak konsisten pada ukuran lain; di Windows, H2 tidak dapat diuji. H3 bergantung pada mesin dan mode daya: pada p = 8, '
  'H3 diterima di laptop 1 untuk N ≥ 10^{6} dan ditolak untuk N ≤ 10^{5}, sedangkan di laptop 2 dengan Windows, direct paralel lebih cepat pada N = 10^{7} (S_{abs}(8) = 1,37).'),
 ('p',
  '**Batas manfaat paralelisme.** Paralelisme tidak menguntungkan apabila biaya transfer melebihi penghematan komputasi (STFT dengan pageable), algoritma sekuensial lebih cepat daripada direct '
  'delapan thread (matched filter di laptop 1, N ≥ 10^{6}), atau pustaka tidak menjalankan multithreading (`scipy.fft` di Windows).'),
 ('p',
  '**Rekomendasi arsitektural.** (1) STFT disarankan di CPU apabila transfer bersifat pageable, dan di GPU pada N ≥ 10^{6} apabila data ditulis langsung ke buffer pinned. (2) Satu FFT panjang '
  'disarankan di GPU pada N ≥ 10^{5}, dengan percepatan 1,4–2,7× pada pageable dan 2,8–8,8× pada pinned tanpa biaya salin. (3) Untuk matched filter, algoritma berbasis FFT disarankan sebagai pilihan '
  'awal, dan GPU pada N ≥ 10^{6}. (4) FFT paralel dengan SciPy sebaiknya dijalankan di Linux atau WSL2.'),
 ('p',
  '**Keterbatasan.** (1) CPU dan GPU diukur di mesin dan sistem operasi yang berbeda. (2) GPU Colab digunakan bersama pengguna lain dengan clock SM 585–1590 MHz; pada sesi dengan clock lebih tinggi, '
  'GPU sudah lebih cepat untuk matched filter pada N = 10^{4} (1,21×), sehingga N^{*} berbeda antarsesi. (3) Uji pinned memakai waktu CPU dari sesi lain. (4) Sinyal utama bersifat sintetis. (5) '
  'Replikasi di laptop 2 hanya mencakup kernel CPU, satu sesi per lingkungan, dan WSL2 berjalan di atas virtualisasi. (6) psutil di Windows tidak melaporkan clock boost; thermal throttling tidak '
  'diukur. (7) Status mode daya pada data pembanding diperiksa setelah pengukuran selesai. (8) Transfer STFT dan korelasi diukur pada sesi yang berbeda dari pengukuran utama. (9) Uji konfigurasi '
  'thread hanya menyimpan median, bukan setiap run.'),
 ('p', '**Pekerjaan lanjutan.** Penelitian selanjutnya mencakup clock GPU yang stabil, korelasi berbasis FFT di GPU, pengujian H2 di Linux native, dan sinyal SDR nyata.'),
 ('h5', 'Pernyataan Penggunaan AI'),
 ('p',
  'Gagasan, penjelasan, dan penyuntingan kalimat berasal dari penulis. Semua data diukur penulis di dua laptop dan Google Colab dan tercatat pada log CSV; tidak ada angka yang dibuat atau diubah '
  'oleh AI. Alat AI (Claude) digunakan untuk membantu menulis kode yang tidak disediakan dosen dan Gambar [#arsitektur], menyusun dan menyempurnakan teks makalah berdasarkan gagasan, penjelasan, dan '
  'data penulis, serta menghimpun pustaka. AI juga merancang uji pinned kedua, uji transfer tambahan, dan replikasi di laptop kedua serta menelusuri kode sumber CuPy dan SciPy. Rincian: '
  '`AI_USAGE.md`.')]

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

LEBAR_GAMBAR = {'be_fft': 2.75,
 'be_stft': 2.75,
 'be_corr': 2.75,
 'pinned': 2.6,
 'kebenaran': 2.8,
 'arsitektur': 3.0,
 'speedup_fft': 3.0,
 'speedup_stft': 3.0,
 'speedup_corr': 3.0,
 'kf_fft': 3.0,
 'kf_stft': 3.0,
 'kf_corr': 3.0,
 'rincian_fft': 3.0,
 'mode_daya': 3.0,
 'mesin': 3.0}

PENULIS = [{'nama': 'Monica Cania', 'nim': '2411511003', 'prodi': 'Teknik Komputer', 'universitas': 'Universitas Andalas', 'kota': 'Padang', 'email': ''},
 {'nama': 'Aliyah Zahratul Salsa Dira', 'nim': '2411511011', 'prodi': 'Teknik Komputer', 'universitas': 'Universitas Andalas', 'kota': 'Padang', 'email': ''}]

AI_ABSTRAK = None
