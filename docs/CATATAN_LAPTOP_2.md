\# Catatan pengukuran laptop 2



Pengukuran dijalankan oleh Aliyah Zahratul Salsa Dira (2411511011).

Teks disusun dengan bantuan AI (Claude) dari log di results/antar\_mesin/.



\## Kondisi pengukuran



\- Laptop: AMD Ryzen 7 7730U, 8 core fisik, 16 core logis, RAM 15,4 GB (7,4 GB di WSL2).

\- Tanggal: 26 Desember 2026. Windows pukul 21.33 WIB, WSL2 pukul 22.15 WIB.

\- Mode daya: Best performance, energy saver nonaktif, charger terhubung dari awal sampai akhir.

\- Pustaka: Python 3.13.9, NumPy 2.5.5, SciPy 1.18.1, Numba 0.68.1, sama di Windows dan WSL2.

\- Data: SHA-256 aliran sinyal sama dengan laptop 1.



\## Hasil



\- 320 run di Windows dan 320 run di WSL2. Semua lolos uji kebenaran, galat maksimum 2,4e-7.

\- FFT 1-D, N = 10^6: S(4) = 1,09 di Windows dan 2,46 di WSL2.

\- STFT, N = 10^6: S(8) = 1,01 di Windows dan 1,77 di WSL2.

\- Korelasi Numba, N = 10^7: S(8) = 4,50 di Windows dan 3,48 di WSL2.



\## Penjelasan



Paket SciPy untuk Windows dikompilasi tanpa multithreading FFT, sehingga menambah

worker tidak mempercepat scipy.fft. Di WSL2, paket yang dipakai adalah versi Linux

dan multithreading-nya aktif. Korelasi Numba tetap lebih cepat di kedua sistem

karena pembagian thread-nya dilakukan oleh Numba, bukan SciPy.

