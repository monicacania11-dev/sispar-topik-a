"""Cek bahwa setiap angka di tabel paper cocok dengan log CSV di repositori.

Menghitung ulang angka dari CSV mentah / tabel hasil make_figures.py dan
analisis_lanjut.py, lalu membandingkannya dengan isi tabel di konten.py
(sumber teks paper). Sebuah angka dinyatakan cocok bila selisihnya tidak lebih
dari setengah satuan digit terakhir yang ditampilkan.

Pemakaian (dari akar repositori, setelah make_figures.py dan analisis_lanjut.py):
    python paper/pembangun_docx/cek_angka.py
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import konten as K  # noqa: E402

TAB, RAW = AKAR / "results" / "tables", AKAR / "results" / "raw"
gagal, dicek = [], 0


def angka(sel):
    """Ambil semua angka dari teks sel (koma desimal, tanda minus unicode)."""
    sel = sel.replace("−", "-").replace("10^{4}", "").replace("10^{5}", "").replace("10^{6}", "").replace("10^{7}", "")
    return [(float(m.replace(",", ".")), len(m.split(",")[1]) if "," in m else 0)
            for m in re.findall(r"-?\d+(?:,\d+)?", sel)]


def cocok(label, teks_sel, nilai_benar):
    global dicek
    tampil = angka(teks_sel)
    if len(tampil) != len(nilai_benar):
        gagal.append(f"{label}: jumlah angka beda, tabel '{teks_sel}' vs {nilai_benar}")
        return
    for (v, d), b in zip(tampil, nilai_benar):
        dicek += 1
        if abs(v - b) > 0.5 * 10 ** (-d) + 1e-12:
            gagal.append(f"{label}: tabel {v} vs CSV {b:.6g} (sel '{teks_sel}')")


def N(s):
    return {"10^{4}": 10**4, "10^{5}": 10**5, "10^{6}": 10**6, "10^{7}": 10**7}[s]


agg = pd.read_csv(TAB / "agregat_waktu.csv")
sc = pd.read_csv(TAB / "scaling_semua.csv")
be = pd.read_csv(TAB / "analisis_lanjut_breakeven.csv")
kf = pd.read_csv(TAB / "analisis_lanjut_ekstrapolasi_corr.csv")
_g = sorted(RAW.glob("gpu_*.csv"))
if len(_g) != 1:
    sys.exit(f"results/raw harus berisi tepat satu gpu_colab_*.csv (ditemukan {len(_g)}). "
             "Pindahkan berkas GPU lama ke results/arsip_gpu_v1/ dulu.")
gpu = pd.read_csv(_g[0])
cpu = pd.concat(pd.read_csv(f) for f in RAW.glob("cpu_*.csv"))


def med(kernel, impl, n, p=None):
    d = agg[(agg.kernel == kernel) & (agg.impl == impl) & (agg.n == n)]
    if p is not None:
        d = d[d.p == p]
    assert len(d) == 1, (kernel, impl, n, p, len(d))
    return d.iloc[0]


def skala(kernel, n, p):
    d = sc[(sc.kernel == kernel) & (sc.n == n) & (sc.p == p)]
    assert len(d) == 1, (kernel, n, p)
    return d.iloc[0]


# --- Tabel S(p) scipy.fft
for baris in K.TABEL["s_fft"]["isi"]:
    n = N(baris[0])
    for j, (k, p) in enumerate([("fft", 2), ("fft", 4), ("fft", 8), ("stft", 2), ("stft", 4), ("stft", 8)]):
        cocok(f"s_fft {k} N={n} p={p}", baris[1 + j], [skala(k, n, p).S_relatif])

# --- Tabel strong scaling korelasi
n_aktif = None
for b in K.TABEL["s_corr"]["isi"]:
    n_aktif = N(b[0]) if b[0] else n_aktif
    p = int(b[1])
    m, s = med("corr", "cpu_numba", n_aktif, p), skala("corr", n_aktif, p)
    lab = f"s_corr N={n_aktif} p={p}"
    cocok(lab + " median", b[2], [m["median"] * 1e3])
    cocok(lab + " mean±std", b[3], [m["mean"] * 1e3, m["std"] * 1e3])
    cocok(lab + " S", b[4], [s.S_relatif]); cocok(lab + " E", b[5], [s.E_relatif])
    if b[6] != "–":
        cocok(lab + " e", b[6], [s.karp_flatt])
    cocok(lab + " Sabs", b[7], [s.S_absolut])

# --- Tabel break-even
for b in K.TABEL["be"]["isi"]:
    n = N(b[0])
    for j, k in enumerate(["fft", "stft", "corr"]):
        r = be[(be.kernel == k) & (be.n == n)].iloc[0]
        cocok(f"be {k} N={n}", b[1 + j], [r.cpu_terbaik_ms, r.gpu_total_ms, r.rasio_cpu_per_gpu])

# --- Tabel perhitungan Karp-Flatt
for b in K.TABEL["kf"]["isi"]:
    n = N(b[0]); r = kf[kf.n == n].iloc[0]
    cocok(f"kf N={n} e", b[1], [r.e_pada_p_max]); cocok(f"kf N={n} Sinf", b[2], [r.S_inf_amdahl])
    cocok(f"kf N={n} Sbutuh", b[3], [r.S_relatif_dibutuhkan]); cocok(f"kf N={n} p*", b[4], [r.p_bintang_amdahl])
    cocok(f"kf N={n} Sabs p4/p8", b[5], [skala("corr", n, 4).S_absolut, skala("corr", n, 8).S_absolut])

# --- Tabel rincian GPU
gm = gpu.groupby(["kernel", "impl", "n"]).waktu_s.median() * 1e3
k_aktif = None
for b in K.TABEL["gpu"]["isi"]:
    k_aktif = {"FFT 1-D": "fft", "STFT": "stft", "Korelasi": "corr"}.get(b[0], k_aktif)
    n = N(b[1])
    for j, impl in enumerate(["gpu_h2d", "gpu_kernel", "gpu_d2h", "gpu_total"]):
        if b[2 + j] != "–":
            cocok(f"gpu {k_aktif} N={n} {impl}", b[2 + j], [gm[(k_aktif, impl, n)]])

# --- Tabel pemanasan GPU
# Biaya start dingin diambil dari run GPU pertama di sesi Colab baru (diarsipkan di results/arsip_gpu_v1/).
V1 = sorted((AKAR / "results" / "arsip_gpu_v1").glob("gpu_colab_*.csv"))
gpu_w = pd.read_csv(V1[-1]) if V1 else gpu
gm_w = gpu_w.groupby(["kernel", "impl", "n"]).waktu_s.median() * 1e3
warm = gpu_w[gpu_w.warmup_s.notna() & (gpu_w.impl == "gpu_kernel")].set_index(["kernel", "n"]).warmup_s * 1e3
for b in K.TABEL["warm"]["isi"]:
    k_aktif = {"FFT 1-D": "fft", "STFT": "stft", "Korelasi": "corr"}.get(b[0], k_aktif)
    n = N(b[1])
    cocok(f"warm {k_aktif} N={n}", b[2], [warm[(k_aktif, n)]])
    cocok(f"warm {k_aktif} N={n} median", b[3], [gm_w[(k_aktif, "gpu_kernel", n)]])

# --- Tabel uji konfigurasi thread
omp_f = sorted((AKAR / "results" / "omp").glob("uji_omp_*.csv"))
if omp_f:
    om = pd.read_csv(omp_f[-1]); om = om[om.kasus == "fft_batch"]
    nama = {"tanpa kunci": "tanpa_kunci", "BLAS saja": "blas_saja", "`OMP_NUM_THREADS=1` saja": "omp_saja", "BLAS + OMP": "semua"}
    for b in K.TABEL["omp"]["isi"]:
        d = om[om.konfigurasi == nama[b[0]]].set_index("p")
        cocok(f"omp {b[0]} S", b[1] + " " + b[2], [d.S_p[2], d.S_p[4]])
        cocok(f"omp {b[0]} cpu/wall", b[3], [d.cpu_per_wall[2], d.cpu_per_wall[4]])

# --- Tabel mode daya (butuh data pembanding)
arsip = sorted((AKAR / "results" / "arsip_energy_saver").glob("cpu_*.csv"))
if arsip:
    lama = pd.read_csv(arsip[-1]).groupby(["kernel", "impl", "n", "p"]).waktu_s.median() * 1e3
    baru = cpu.groupby(["kernel", "impl", "n", "p"]).waktu_s.median() * 1e3
    kunci = [("fft", "cpu_scipy", 10**7, 1), ("stft", "cpu_scipy", 10**7, 1), ("corr", "seq_fft", 10**7, 1),
             ("corr", "cpu_numba", 10**7, 1), ("corr", "cpu_numba", 10**7, 8)]
    for b, k in zip(K.TABEL["pmode"]["isi"][:5], kunci):
        cocok(f"pmode {k}", b[1] + " " + b[2] + " " + b[3], [lama[k], baru[k], lama[k] / baru[k]])
    s8 = lambda t: t[("corr", "cpu_numba", 10**7, 1)] / t[("corr", "cpu_numba", 10**7, 8)]
    sa = lambda t: t[("corr", "seq_fft", 10**7, 1)] / t[("corr", "cpu_numba", 10**7, 8)]
    cocok("pmode S(8)", K.TABEL["pmode"]["isi"][5][1] + " " + K.TABEL["pmode"]["isi"][5][2], [s8(lama), s8(baru)])
    cocok("pmode Sabs(8)", K.TABEL["pmode"]["isi"][6][1] + " " + K.TABEL["pmode"]["isi"][6][2], [sa(lama), sa(baru)])

# --- Tabel dan paragraf profil memori (bench/profil_memori.py)
# Berkas sumber dikunci ke run yang dikutip paper; ganti nama ini bila profil diulang.
MEM_CSV = AKAR / "results" / "memori" / "profil_memori_20261221T145045Z.csv"
if "mem" in K.TABEL:
    if not MEM_CSV.exists():
        gagal.append(f"mem: berkas {MEM_CSV.relative_to(AKAR)} tidak ditemukan")
    else:
        mm = pd.read_csv(MEM_CSV).set_index(["kernel", "impl", "p", "n"])
        rasio = lambda k, i, p, n: mm.loc[(k, i, p, n)].tambahan_per_masukan
        mb = lambda k, i, p, n: mm.loc[(k, i, p, n)].tambahan_byte / 1e6
        nama_k = {"FFT 1-D": "fft", "STFT": "stft", "Korelasi": "corr"}
        nama_i = {"NumPy": ("seq_numpy", 1), "SciPy, p = 1": ("cpu_scipy", 1), "SciPy, p = 8": ("cpu_scipy", 8),
                  "direct sekuensial": ("seq_direct", 1), "FFT sekuensial": ("seq_fft", 1),
                  "Numba, p = 1": ("cpu_numba", 1), "Numba, p = 8": ("cpu_numba", 8)}
        k_aktif = None
        for b in K.TABEL["mem"]["isi"]:
            k_aktif = nama_k.get(b[0], k_aktif); i, p = nama_i[b[1]]
            for j, n in enumerate([10**4, 10**5, 10**6, 10**7]):
                cocok(f"mem {k_aktif} {i} p={p} N={n}", b[2 + j], [rasio(k_aktif, i, p, n)])
            cocok(f"mem {k_aktif} {i} p={p} MB", b[6], [mb(k_aktif, i, p, 10**7)])
        # angka di paragraf pembahasannya
        par = [t for j, t in K.ISI if j == "p" and t.startswith("Tabel [$mem]")]
        if len(par) != 1:
            gagal.append("mem: paragraf pembahasan profil memori tidak ditemukan")
        else:
            t = par[0]
            besar = [10**6, 10**7]
            beda_p = max(abs(mb(k, i, 8, 10**7) - mb(k, i, 1, 10**7))
                         for k, i in [("fft", "cpu_scipy"), ("stft", "cpu_scipy"), ("corr", "cpu_numba")])
            kecil = [mm.loc[(k, i, p, n)].tambahan_byte / 1e6 for (k, i, p, n) in mm.index if n <= 10**5]
            # (frasa yang harus ada di paragraf, angka yang ditampilkan di frasa itu, nilai dari CSV)
            frasa = [
                ("`numpy.fft` 9,0× untuk", "9,0", [rasio("fft", "seq_numpy", 1, n) for n in besar]),
                ("dan 5,0× untuk STFT", "5,0", [rasio("stft", "seq_numpy", 1, n) for n in besar]),
                ("`scipy.fft` 3,0×", "3,0", [rasio("fft", "cpu_scipy", p, n) for p in (1, 8) for n in besar]),
                ("3,0× dan 2,0×", "2,0", [rasio("stft", "cpu_scipy", p, n) for p in (1, 8) for n in besar]),
                ("direct sekuensial 3,0×", "3,0", [rasio("corr", "seq_direct", 1, n) for n in besar]),
                ("Numba 2,0×", "2,0", [rasio("corr", "cpu_numba", p, n) for p in (1, 8) for n in besar]),
                ("FFT 1,8× pada N = 10^{7}", "1,8", [rasio("corr", "seq_fft", 1, 10**7)]),
                ("memesan 720,1 MB", "720,1", [mb("fft", "seq_numpy", 1, 10**7)]),
                ("masukan 80 MB", "80", [mm.loc[("fft", "seq_numpy", 1, 10**7)].masukan_byte / 1e6]),
                ("paling besar 0,1 MB", "0,1", [beda_p]),
                ("hanya 0,24–7,8 MB", "0,24", [min(kecil)]),
                ("hanya 0,24–7,8 MB", "7,8", [max(kecil)]),
            ]
            for f, tampil, nilai in frasa:
                if f not in t:
                    gagal.append(f"mem paragraf: frasa '{f}' tidak ada")
                    continue
                for x in nilai:
                    cocok(f"mem paragraf '{f}'", tampil, [x])

# --- Angka di teks paragraf (prosa): frasa harus ada dan angkanya cocok dengan CSV
def paragraf(awal):
    if awal == "ABSTRAK":
        return K.ABSTRAK
    hit = [t for j, t in K.ISI if isinstance(t, str) and t.startswith(awal)]
    return hit[0] if len(hit) == 1 else None


def cek_frasa(awal, frasa, tampil, nilai):
    t = paragraf(awal)
    if t is None:
        gagal.append(f"prosa: paragraf '{awal[:40]}' tidak ditemukan"); return
    if frasa not in t:
        gagal.append(f"prosa '{awal[:30]}': frasa '{frasa}' tidak ada"); return
    for x in (nilai if isinstance(nilai, (list, tuple)) else [nilai]):
        cocok(f"prosa '{frasa}'", tampil, [x])


BE = lambda k, n: be[(be.kernel == k) & (be.n == n)].iloc[0]
AN = pd.read_csv(TAB / "analisis_lanjut_anatomi_gpu.csv")
ANA = lambda k, n: AN[(AN.kernel == k) & (AN.n == n)].iloc[0]
GM = lambda k, i, n: gm[(k, i, n)]
fft_cepat = [BE("fft", n).rasio_cpu_per_gpu for n in (10**5, 10**6, 10**7)]
corr_cepat = [BE("corr", n).rasio_cpu_per_gpu for n in (10**6, 10**7)]
stft_l = [1 / BE("stft", n).rasio_cpu_per_gpu for n in (10**4, 10**5, 10**6, 10**7)]
a4 = ANA("fft", 10**4)
semua = pd.concat([cpu, gpu]); semua = semua[semua.rel_err > 0]
P85, P89, P95 = "**Pola.** Untuk FFT 1-D, GPU", "**Penyebab.** Untuk FFT 1-D, transfer", "Untuk korelasi, kernel mendominasi"
cek_frasa("ABSTRAK", "kernel cuFFT 54×", "54", BE("fft", 10**7).cpu_terbaik_ms / GM("fft", "gpu_kernel", 10**7))
cek_frasa("ABSTRAK", "hanya 2,6× lebih cepat", "2,6", BE("fft", 10**7).rasio_cpu_per_gpu)
cek_frasa("ABSTRAK", "karena 96% waktunya", "96", ANA("fft", 10**7).transfer_persen)
cek_frasa("Setiap run dicatat", "640 run untuk hasil utama (320 CPU dan 320 GPU)", "640", len(cpu) + len(gpu))
cek_frasa("Setiap run dicatat", "640 run untuk hasil utama (320 CPU dan 320 GPU)", "320", [len(cpu), len(gpu)])
cek_frasa("**Pola.** Galat relatif", "antara 1,2 × 10^{−7}", "1,2", semua.rel_err.min() * 1e7)
cek_frasa("**Pola.** Galat relatif", "dan 2,9 × 10^{−7}", "2,9", semua.rel_err.max() * 1e7)
cek_frasa(P85, "GPU 4,8× lebih lambat", "4,8", 1 / BE("fft", 10**4).rasio_cpu_per_gpu)
cek_frasa(P85, "dan 1,4–2,7× lebih cepat", "1,4", min(fft_cepat)); cek_frasa(P85, "dan 1,4–2,7× lebih cepat", "2,7", max(fft_cepat))
cek_frasa(P85, "(GPU 1,27× dan 1,03×", "1,27", 1 / BE("corr", 10**4).rasio_cpu_per_gpu)
cek_frasa(P85, "(GPU 1,27× dan 1,03×", "1,03", 1 / BE("corr", 10**5).rasio_cpu_per_gpu)
cek_frasa(P85, "GPU 1,75–1,95× lebih cepat", "1,75", min(corr_cepat)); cek_frasa(P85, "GPU 1,75–1,95× lebih cepat", "1,95", max(corr_cepat))
cek_frasa(P85, "GPU 10,4× lebih lambat", "10,4", stft_l[0]); cek_frasa(P85, "masih 1,7× lebih lambat", "1,7", stft_l[-1])
cek_frasa(P89, "mengambil 53% dari waktu total", "53", a4.transfer_persen)
cek_frasa(P89, "(63% dari jumlah", "63", (a4.gpu_h2d_ms + a4.gpu_d2h_ms) / (a4.gpu_h2d_ms + a4.gpu_d2h_ms + a4.gpu_kernel_ms) * 100)
cek_frasa(P89, "dan 96% di N", "96", ANA("fft", 10**7).transfer_persen)
cek_frasa(P89, "kernel cuFFT hanya 2,51 ms", "2,51", GM("fft", "gpu_kernel", 10**7))
cek_frasa(P89, "2,51 ms, 54× lebih cepat", "54", BE("fft", 10**7).cpu_terbaik_ms / GM("fft", "gpu_kernel", 10**7))
cek_frasa(P89, "terbaik (135 ms)", "135", BE("fft", 10**7).cpu_terbaik_ms)
cek_frasa(P89, "hanya 2,6× lebih cepat", "2,6", BE("fft", 10**7).rasio_cpu_per_gpu)
cek_frasa(P89, "hanya 3,6 GB/s", "3,6", 80e6 / (GM("fft", "gpu_h2d", 10**7) * 1e-3) / 1e9)
cek_frasa(P89, "dan 2,8 GB/s", "2,8", 80e6 / (GM("fft", "gpu_d2h", 10**7) * 1e-3) / 1e9)
st_k = [ANA("stft", n).gpu_kernel_persen for n in (10**4, 10**5, 10**6, 10**7)]
cek_frasa("Untuk STFT, transfer", "kernel hanya 1,4–12%", "1,4", min(st_k)); cek_frasa("Untuk STFT, transfer", "kernel hanya 1,4–12%", "12", max(st_k))
cek_frasa("Untuk STFT, transfer", "adalah 50,3 dan 52,7 ms", "50,3", GM("stft", "gpu_total", 10**7))
cek_frasa("Untuk STFT, transfer", "adalah 50,3 dan 52,7 ms", "52,7", GM("fft", "gpu_total", 10**7))
P93 = "Pada ukuran kecil terdapat tiga"
cek_frasa(P93, "membutuhkan 62,3 ms", "62,3", warm[("fft", 10**4)])
cek_frasa(P93, "hanya 0,064 ms", "0,064", gm_w[("fft", "gpu_kernel", 10**4)])
cek_frasa(P93, "angkanya 175 ms", "175", warm[("stft", 10**4)])
cek_frasa(P93, "berbanding 0,039 ms", "0,039", gm_w[("stft", "gpu_kernel", 10**4)])
cek_frasa(P93, "hanya 1,1–1,6 kali", "1,1", warm[("corr", 10**4)] / (2 * gm_w[("corr", "gpu_kernel", 10**4)]))
cek_frasa(P93, "hanya 1,1–1,6 kali", "1,6", warm[("corr", 10**7)] / (2 * gm_w[("corr", "gpu_kernel", 10**7)]))
cek_frasa(P93, "dari 0,050 menjadi 0,056 ms", "0,050", GM("fft", "gpu_kernel", 10**4))
cek_frasa(P93, "dari 0,050 menjadi 0,056 ms", "0,056", GM("fft", "gpu_kernel", 10**5))
cek_frasa(P93, "dari 0,026 menjadi 0,038 ms", "0,026", GM("stft", "gpu_kernel", 10**4))
cek_frasa(P93, "dari 0,026 menjadi 0,038 ms", "0,038", GM("stft", "gpu_kernel", 10**5))
cek_frasa(P93, "membutuhkan 0,047 ms", "0,047", GM("fft", "gpu_h2d", 10**4))
cek_frasa(P93, "hanya 1,70 GB/s", "1,70", 80e3 / (GM("fft", "gpu_h2d", 10**4) * 1e-3) / 1e9)
ck = [ANA("corr", n).gpu_kernel_persen for n in (10**4, 10**5, 10**6, 10**7)]
for f_, x in zip(["76% total", "75% di", "78% di", "68% di"], ck):
    cek_frasa(P95, f_, f_.split("%")[0], x)
_gf = 1.28e9 * 8 / (GM("corr", "gpu_kernel", 10**7) * 1e-3) / 1e9
cek_frasa(P95, "setara 88,6 GFLOP/s", "88,6", _gf); cek_frasa(P95, "atau 34,8% dari puncak", "34,8", _gf / 254.4 * 100)
cek_frasa(P95, "dalam 0,116 s", "0,116", GM("corr", "gpu_kernel", 10**7) / 1e3)
cek_frasa("Median digunakan karena sebagian", "median kernel 11,7 ms", "11,7", GM("corr", "gpu_kernel", 10**6))
KOND = sorted((AKAR / "results" / "gpu_tambahan").glob("gpu_kondisi_*.csv"))
if KOND:
    kd = pd.read_csv(KOND[-1]); kd = kd[kd.timestamp_utc >= gpu.timestamp_utc.min()]
    kc = kd[(kd.kernel == "corr") & (kd.n == 10**6)]
    cek_frasa("Median digunakan karena sebagian", "clock SM tercatat 735 MHz", "735", float(kc[kc.saat == "sebelum"].clock_sm_mhz.iloc[0]))
    cek_frasa("Median digunakan karena sebagian", "dan 1590 MHz sesudahnya", "1590", float(kc[kc.saat == "sesudah"].clock_sm_mhz.iloc[0]))
    cek_frasa("**Keterbatasan.**", "clock SM 585–1590 MHz", "585", float(kd.clock_sm_mhz.min()))
    cek_frasa("**Keterbatasan.**", "clock SM 585–1590 MHz", "1590", float(kd.clock_sm_mhz.max()))
else:
    gagal.append("prosa: gpu_kondisi_*.csv tidak ditemukan di results/gpu_tambahan/")
g6 = gpu[(gpu.kernel == "corr") & (gpu.impl == "gpu_kernel") & (gpu.n == 10**6)].sort_values("run_id").waktu_s.values * 1e3
cek_frasa("Median digunakan karena sebagian", "masih 25,2 dan 25,4 ms", "25,2", g6[0]); cek_frasa("Median digunakan karena sebagian", "masih 25,2 dan 25,4 ms", "25,4", g6[1])
PS = "Median digunakan karena sebagian"
cek_frasa(PS, "(median 3,99 ms)", "3,99", GM("fft", "gpu_d2h", 10**6))
cek_frasa(PS, "ujung-ke-ujung (3,67 ms)", "3,67", GM("fft", "gpu_total", 10**6))
cek_frasa(PS, "komponennya 1,56× total", "1,56", ANA("fft", 10**6).jumlah_komponen_per_total)
cek_frasa(PS, "(0,260 ms; median", "0,260", gpu[(gpu.kernel == "fft") & (gpu.impl == "gpu_kernel") & (gpu.n == 10**5)].waktu_s.max() * 1e3)
PR = "**Jawaban pertanyaan riset.**"
cek_frasa(PR, "tetap 1,7–10,4× lebih cepat", "1,7", min(stft_l))
cek_frasa(PR, "tetap 1,7–10,4× lebih cepat", "10,4", max(stft_l))
cek_frasa(PR, "FFT 1-D (53% dari total)", "53", a4.transfer_persen)
cek_frasa(PR, "matched filter (76%)", "76", ck[0])
cek_frasa(PR, "inisialisasinya lebih lama (62,3 ms)", "62,3", warm[("fft", 10**4)])

# --- Memori GPU (bagian 6b notebook)
MEMG = sorted((AKAR / "results" / "gpu_tambahan").glob("gpu_memori_*.csv"))
if MEMG:
    mg = pd.read_csv(MEMG[-1]).set_index(["kernel", "n"])
    PG = "Di GPU, memory pool"
    cek_frasa(PG, "memegang 3,0× ukuran", "3,0", [mg.loc[("fft", n)].pool_per_masukan for n in (10**5, 10**6, 10**7)])
    cek_frasa(PG, "dan 2,0× untuk STFT", "2,0", [mg.loc[(k_, n)].pool_per_masukan for k_ in ("stft", "corr") for n in (10**5, 10**6, 10**7)])
    cek_frasa(PG, "yaitu 88,9 MB", "88,9", mg.loc[("fft", 10**4)].pool_byte / 1e6)
    cek_frasa(PG, "masukan 0,08 MB", "0,08", mg.loc[("fft", 10**4)].masukan_byte / 1e6)
    cek_frasa(PG, "10^{7} (240,0 MB", "240,0", mg.loc[("fft", 10**7)].pool_byte / 1e6)
    cek_frasa(PG, "hanya 1,5% dari VRAM", "1,5", mg.loc[("fft", 10**7)].pool_byte / mg.loc[("fft", 10**7)].vram_total_byte * 100)
elif "Di GPU, memory pool" in str(K.ISI):
    gagal.append("memori GPU: results/gpu_tambahan/gpu_memori_*.csv tidak ditemukan")

# --- RadioML (results/radioml/, berkas teratas saja; arsip/ diabaikan)
RC = sorted((AKAR / "results" / "radioml").glob("cpu_radioml_*.csv"))
RG = sorted((AKAR / "results" / "radioml").glob("gpu_radioml_*.csv"))
if "rml" in K.TABEL:
    if not (RC and RG):
        gagal.append("rml: CSV RadioML di results/radioml/ tidak lengkap")
    else:
        rc, rg = pd.read_csv(RC[-1]), pd.read_csv(RG[-1])
        rcm = rc.groupby(["impl", "p", "n"]).waktu_s.median() * 1e3
        rgm = rg.groupby(["impl", "n"]).waktu_s.median() * 1e3
        for b in K.TABEL["rml"]["isi"]:
            n = N(b[0])
            for sel, nilai in zip(b[1:], [rcm[("seq_direct", 1, n)], rcm[("seq_fft", 1, n)], rcm[("cpu_numba", 1, n)],
                                          rcm[("cpu_numba", 8, n)], rgm[("gpu_kernel", n)], rgm[("gpu_total", n)]]):
                cocok(f"rml N={n}", sel, [nilai])
        PRM = "Tabel [$rml] memuat"
        lolos = bool(rc.lolos_kebenaran.all() and rg.lolos_kebenaran.all())
        if not lolos:
            gagal.append("rml: ada run RadioML yang gagal kriteria kebenaran")
        cek_frasa(PRM, "Semua skenario (200 run)", "200", len(rc) + len(rg))
        cek_frasa(PRM, "maksimum 2,4 × 10^{−7}", "2,4", max(rc.rel_err.max(), rg.rel_err.max()) * 1e7)
        cek_frasa(PRM, "adalah 115,6 ms", "115,6", rgm[("gpu_kernel", 10**7)])
        cek_frasa(PRM, "sintetis (115,6 ms)", "115,6", GM("corr", "gpu_kernel", 10**7))
        best = min(v for (i_, p_, n_), v in rcm.items() if n_ == 10**7)
        cek_frasa(PRM, "ujung-ke-ujung 2,0×", "2,0", best / rgm[("gpu_total", 10**7)])
        cek_frasa(PRM, "(FFT sekuensial, 344,0 ms)", "344,0", rcm[("seq_fft", 1, 10**7)])
        if abs(best - rcm[("seq_fft", 1, 10**7)]) > 1e-9:
            gagal.append("rml: CPU tercepat N=10^7 bukan FFT sekuensial")
        cek_frasa(PRM, "S(8) = 3,68", "3,68", rcm[("cpu_numba", 1, 10**7)] / rcm[("cpu_numba", 8, 10**7)])
        cek_frasa(PRM, "S_{abs}(8) = 0,97", "0,97", rcm[("seq_fft", 1, 10**7)] / rcm[("cpu_numba", 8, 10**7)])
        utama = cpu[cpu.kernel == "corr"].groupby(["impl", "p", "n"]).waktu_s.median() * 1e3
        r_s = (rcm / utama.reindex(rcm.index)).dropna()
        cek_frasa(PRM, "yaitu 0,7–1,9×", "0,7", r_s.min()); cek_frasa(PRM, "yaitu 0,7–1,9×", "1,9", r_s.max())

# --- Pinned vs pageable (results/pinned/): uji pertama (v1) dan uji kedua (v2, dipakai di tabel)
if "pin" in K.TABEL:
    pp = AKAR / "results" / "pinned"                       # berkas dikunci ke run yang dikutip paper
    f1, fk, f2 = (pp / x for x in ("gpu_pinned_20261225T123359Z.csv", "pinned_kondisi_20261225T123359Z.csv",
                                   "gpu_pinned_v2_20261225T125206Z.csv"))
    if not (f1.exists() and fk.exists() and f2.exists()):
        gagal.append("pinned: CSV di results/pinned/ tidak lengkap")
    else:
        v1, vk, v2 = pd.read_csv(f1), pd.read_csv(fk), pd.read_csv(f2)
        M1 = lambda i, n: v1[(v1.impl == i) & (v1.n == n)].waktu_s.median() * 1e3
        m2 = v2.groupby(["kernel", "impl", "n"]).waktu_s.median() * 1e3
        X = lambda k, i, n: m2[(k, i, n)]
        UK = (10**4, 10**5, 10**6, 10**7)
        C = lambda k, n: BE(k, n).cpu_terbaik_ms
        rs = lambda k, i: [X(k, "total_pageable", n) / X(k, "total_" + i, n) for n in UK]
        cg = lambda k, i, n: C(k, n) / X(k, "total_" + i, n)
        for b in K.TABEL["pin"]["isi"]:
            k_aktif = {"FFT 1-D": "fft", "STFT": "stft", "Korelasi": "corr"}.get(b[0], k_aktif); n = N(b[1])
            cocok(f"pin {k_aktif} N={n} cpu", b[2], [C(k_aktif, n)])
            for q, a in enumerate(["pageable", "pageable_ulang", "pinned", "pinned_salin"]):
                cocok(f"pin {k_aktif} N={n} {a}", b[3 + q], [X(k_aktif, "total_" + a, n)])
        ck2 = v2.lolos_kebenaran.dropna()
        if not (v1.lolos_kebenaran.all() and (ck2.astype(str) == "True").all()):
            gagal.append("pinned: ada run yang gagal kriteria kebenaran")
        if not all(cg("stft", "pageable", n) < 1 for n in UK) or cg("stft", "pinned", 10**5) >= 1:
            gagal.append("pinned: klaim titik impas STFT tidak sesuai CSV")
        if any(cg("fft", i, 10**4) >= 1 or cg("fft", i, 10**5) <= 1 for i in ("pageable", "pinned", "pinned_salin")):
            gagal.append("pinned: klaim titik impas FFT tidak sesuai CSV")
        med2 = v2.groupby(["kernel", "impl", "n"]).waktu_s.transform("median")
        out = v2[v2.waktu_s > 1.5 * med2]; o7 = out[out.n == 10**7]
        if len(o7) != 6 or (o7.run_id != 0).any():
            gagal.append("pinned: klaim pencilan putaran pertama tidak sesuai CSV")
        l58 = v2[v2.clock_sm_mhz == 585]
        if len(l58) != 2 or set(zip(l58.kernel, l58.n)) != {("stft", 10**7)}:
            gagal.append("pinned: klaim dua run 585 MHz tidak sesuai CSV")
        P6 = np.sort(v1[(v1.impl == "total_pinned") & (v1.n == 10**6)].waktu_s.values) * 1e3
        cl2 = v2[(v2.kernel == "corr") & (v2.impl == "total_pageable") & (v2.n == 10**5)].clock_sm_mhz
        cl1 = kd[(kd.kernel == "corr") & (kd.n == 10**5)].clock_sm_mhz
        ul = [X("fft", "d2h_pageable", n) / X("fft", "d2h_pageable_ulang", n) for n in UK[:3]]
        D7 = [X("fft", i, 10**7) for i in ("d2h_pageable", "d2h_pageable_ulang", "d2h_pinned")]
        A0, A1, A2 = "Sebagai eksperimen pengganti", "**Pola.** Pinned lebih cepat", "**Penyebab.** Untuk H2D"
        A3, A4 = "**Batasan.** Sebanyak", "**Rekomendasi.** Data sebaiknya"
        fp, sp_, cp_ = rs("fft", "pinned"), rs("stft", "pinned"), rs("corr", "pinned")
        fs, ss, cs = rs("fft", "pinned_salin"), rs("stft", "pinned_salin"), rs("corr", "pinned_salin")
        c_pg = [cg("corr", "pageable", n) for n in UK]
        f_pin = [cg("fft", "pinned", n) for n in UK[1:]]
        S1 = "dengan biaya salin menjadi 1,2–1,8×, 1,2–1,8×, dan 1,1–1,2×"
        for a, f_, x in [
            (A0, "(280 run, FFT saja)", ["280", len(v1)]), 
            
            
            (A0, "hanya 585 MHz", ["585", vk[vk.n <= 10**6].clock_sm_mhz.min(), "585", vk[vk.n <= 10**6].clock_sm_mhz.max()]),
            (A0, "30 run per skenario", ["30", v2.groupby(["kernel", "impl", "n"]).size().min(), "30", v2.groupby(["kernel", "impl", "n"]).size().max()]),
            (A0, "(2.160 run)", ["2160", len(v2)]), (A0, "semua 136 pemeriksaan", ["136", len(ck2)]),
            (A0, "maksimum 2,9 ×", ["2,9", v2.rel_err.max() * 1e7]),
            (A1, "1,3–3,6× untuk FFT", ["1,3", min(fp), "3,6", max(fp)]), (A1, "1,4–3,9× untuk STFT", ["1,4", min(sp_), "3,9", max(sp_)]),
            (A1, "1,2–1,3× untuk korelasi", ["1,2", min(cp_), "1,3", max(cp_)]),
            (A1, S1, ["1,2", min(fs), "1,8", max(fs), "1,2", min(ss), "1,8", max(ss), "1,1", min(cs), "1,2", max(cs)]),
            (A1, "pinned 2,05× dan 2,25×", ["2,05", cg("stft", "pinned", 10**6), "2,25", cg("stft", "pinned", 10**7)]),
            (A1, "hanya 1,03× dan 1,05×", ["1,03", cg("stft", "pinned_salin", 10**6), "1,05", cg("stft", "pinned_salin", 10**7)]),
            ("**Keterbatasan.**", "pada N = 10^{4} (1,21×)", ["1,21", c_pg[0]]),
            (A1, "(1,21–2,22×)", ["1,21", min(c_pg), "2,22", max(c_pg)]),
            (A2, "pinned (6,66 ms)", ["6,66", X("fft", "h2d_pinned", 10**7)]), (A2, "salin (15,2 ms)", ["15,2", X("fft", "salin_ke_pinned", 10**7)]),
            (A2, "H2D pageable 21,5 ms", ["21,5", X("fft", "h2d_pageable", 10**7)]),
            (A2, "adalah 21,9 ms", ["21,9", X("fft", "h2d_pinned", 10**7) + X("fft", "salin_ke_pinned", 10**7)]),
            (A2, "waktunya 30,5 ms", ["30,5", D7[0]]), (A2, "18,1 ms bila", ["18,1", D7[1]]), (A2, "6,14 ms dengan", ["6,14", D7[2]]),
            (A2, "jadi 51% selisihnya", ["51", (D7[0] - D7[1]) / (D7[0] - D7[2]) * 100]),
            
            (A2, "dari 3,83 ms", ["3,83", GM("corr", "gpu_total", 10**5)]), (A2, "menjadi 1,67 ms (2,3×)", ["1,67", X("corr", "total_pageable", 10**5), "2,3", GM("corr", "gpu_total", 10**5) / X("corr", "total_pageable", 10**5)]),
            (A2, "705–735 MHz", ["705", cl1.min(), "735", cl1.max()]), (A2, "1530–1590 MHz", ["1530", cl2.min(), "1590", cl2.max()]),
            (A3, "43 dari 2.160", ["43", len(out)]), 
            
            
            
            (A3, "selisih 3–5%", ["3", (cg("stft", "pinned_salin", 10**6) - 1) * 100, "5", (cg("stft", "pinned_salin", 10**7) - 1) * 100]),
            (A4, "dari 54,5 menjadi 42,3 ms", ["54,5", X("fft", "total_pageable", 10**7), "42,3", X("fft", "total_pageable_ulang", 10**7)]),
            ("**Rekomendasi arsitektural.**", "dan 2,8–8,8× pada pinned", ["2,8", min(f_pin), "8,8", max(f_pin)]),
            ("**Rekomendasi arsitektural.**", "percepatan 1,4–2,7× pada pageable", ["1,4", min(fft_cepat), "2,7", max(fft_cepat)]),
            ("Setiap run dicatat", "280 dan 2.160 run pada dua uji", ["280", len(v1), "2160", len(v2)]),
        ]:
            for t_, v_ in zip(x[::2], x[1::2]):
                cek_frasa(a, f_, t_, v_)

# --- Replikasi di laptop kedua (results/antar_mesin/), dihitung ulang dari CSV mentah
import json  # noqa: E402
AM = AKAR / "results" / "antar_mesin"
_d = {"w1": cpu}
_d.update({k: pd.read_csv(sorted((AM / f).glob("cpu_*.csv"))[-1]) for k, f in (("w2", "laptop2_windows"), ("l2", "laptop2_wsl2"))})
_o = pd.read_csv(sorted((AM / "laptop2_wsl2").glob("uji_omp_*.csv"))[-1]).set_index(["konfigurasi", "kasus", "p"])
_m = {k: d.groupby(["kernel", "impl", "n", "p"]).waktu_s.median() for k, d in _d.items()}
_par = {"fft": "cpu_scipy", "stft": "cpu_scipy", "corr": "cpu_numba"}
_U = [10**4, 10**5, 10**6, 10**7]
def mS(k, ker, n, p): return _m[k][ker, _par[ker], n, 1] / _m[k][ker, _par[ker], n, p]
def mA(k, n, p): return min(_m[k]["corr", i, n, 1] for i in ("seq_fft", "seq_direct")) / _m[k]["corr", "cpu_numba", n, p]
def mT(k, ker, n): return _m[k][ker][:, n].min()
def mR(k, ker, n): return mT(k, ker, n) / gpu[(gpu.kernel == ker) & (gpu.impl == "gpu_total") & (gpu.n == n)].waktu_s.median()
_nm = {"FFT 1-D": "fft", "STFT": "stft", "Korelasi": "corr"}
k_ = None
for b in K.TABEL["mesin_s"]["isi"]:
    k_ = b[0] or k_
    for sel_, k in zip(b[2:], ("w1", "w2", "l2")):
        cocok(f"mesin_s {k_} {b[1]} {k}", sel_, [mS(k, _nm[k_], N(b[1]), p) for p in (2, 4, 8)] if k_ in _nm else [mA(k, N(b[1]), 8)])
for b in K.TABEL["mesin_be"]["isi"]:
    k_ = b[0] or k_
    for sel_, k in zip(b[2:], ("w1", "w2", "l2")):
        cocok(f"mesin_be {k_} {b[1]} {k}", sel_, [mR(k, _nm[k_], N(b[1]))])
def best(ker, n): return max(mS("l2", ker, n, p) for p in (2, 4, 8))
def om(c, kas, p, kol="S_p"): return float(_o.loc[(c, kas, p), kol])
def kfl(k): return (1 / mS(k, "corr", 10**7, 8) - 1 / 8) / (1 - 1 / 8)
B0, B1, B2, B3 = "**Pola.** Di Windows, FFT", "Seluruh pengukuran CPU diulang", "**Pola.** Pada N ≥ 10^{6}, `scipy", "**Penyebab.** Perbedaan `scipy.fft`"
_x = _d["l2"]; _x = _x[(_x.kernel == "fft") & (_x.impl == "cpu_scipy") & (_x.n == 10**6) & (_x.p == 4)].waktu_s * 1e3
for a, f_, x in [
    ("Setiap run dicatat", "640 run CPU di laptop kedua (320 di Windows dan 320 di WSL2)", ["320", len(_d["w2"]), "320", len(_d["l2"])]),
    ("Pustaka BLAS (", "1,55 bila hanya", ["1,55", om("blas_saja", "fft_batch", 4)]), ("Pustaka BLAS (", "0,97 bila", ["0,97", om("omp_saja", "fft_batch", 4)]),
    (B0, "2,46 dan 1,83 pada", ["2,46", best("fft", 10**6), "1,83", best("fft", 10**7)]), (B0, "STFT 1,77 dan 1,57", ["1,77", best("stft", 10**6), "1,57", best("stft", 10**7)]),
    (B0, "dari 1,26 (p = 1) menjadi 2,75 (p = 4)", ["1,26", om("blas_saja", "fft_1d", 1, "cpu_per_wall"), "2,75", om("blas_saja", "fft_1d", 4, "cpu_per_wall")]),
    (B0, "FFT 1-D 1,60 dan FFT ter-batch 1,55", ["1,60", om("blas_saja", "fft_1d", 4), "1,55", om("blas_saja", "fft_batch", 4)]),
    (B0, "tetapi 1,51 dan 1,65 tanpa kunci", ["1,51", om("tanpa_kunci", "fft_1d", 4), "1,65", om("tanpa_kunci", "fft_batch", 4)]),
    (B0, "tetap 4,6× lebih cepat", ["4,6", mT("l2", "fft", 10**7) / mT("l2", "stft", 10**7)]),
    (B1, "maksimum 2,4 ×", ["2,4", max(_d[k].rel_err.max() for k in ("w2", "l2")) * 1e7]),
    (B2, "dari 156,7 menjadi 119,7 ms", ["156,7", mT("w2", "fft", 10**7) * 1e3, "119,7", mT("l2", "fft", 10**7) * 1e3]),
    (B2, "dari 36,0 menjadi 26,0 ms", ["36,0", mT("w2", "stft", 10**7) * 1e3, "26,0", mT("l2", "stft", 10**7) * 1e3]),
    (B2, "(431,6 berbanding 289,8 ms)", ["431,6", _m["l2"]["corr", "cpu_numba", 10**7, 8] * 1e3, "289,8", _m["w2"]["corr", "cpu_numba", 10**7, 8] * 1e3]),
    (B2, "adalah 0,85 di laptop 1, 1,37 di laptop 2 dengan Windows, dan 0,89", ["0,85", mA("w1", 10**7, 8), "1,37", mA("w2", 10**7, 8), "0,89", mA("l2", 10**7, 8)]),
    (B2, "nilai tertinggi 0,98", ["0,98", mA("w2", 10**6, 8)]),
    ("Titik impas lebih stabil", "korelasi 0,97–1,17", ["0,97", min(mR(k, "corr", 10**5) for k in _d), "1,17", max(mR(k, "corr", 10**5) for k in _d)]),
    (B3, "0,111, berbanding 0,192", ["0,111", kfl("w2"), "0,192", kfl("w1")]), (B3, "4,57–10,12 ms", ["4,57", _x.min(), "10,12", _x.max()]),
]:
    for t_, v_ in zip(x[::2], x[1::2]):
        cek_frasa(a, f_, t_, v_)
if not all(d.lolos_kebenaran.astype(str).str.lower().eq("true").all() for d in _d.values()):
    gagal.append("mesin: ada run yang gagal kriteria kebenaran")
if not all(max(mA(k, n, p) for p in (2, 4, 8)) > 1 for k in ("w1", "w2") for n in _U[:2]) or any(mA("l2", n, p) >= 1 for n in _U for p in (2, 4, 8)):
    gagal.append("mesin: klaim H3 pada N <= 10^5 tidak sesuai CSV")
if any(mR(k, "stft", n) >= 1 for k in _d for n in _U) or any(best(ker, n) > 1.1 for ker in ("fft", "stft") for n in _U[:2]):
    gagal.append("mesin: klaim STFT/H2 tidak sesuai CSV")
for f in AM.glob("*/info_mesin_*.json"):
    if not json.loads(f.read_text(encoding="utf-8"))["stream_sama_dengan_acuan"]:
        gagal.append(f"mesin: {f.name} memakai data berbeda")

# --- Throughput N = 10^7 (juta sampel/s)
_t = lambda ms: 10**7 / (ms / 1e3) / 1e6  # noqa: E731
for ker, c_, g_ in (("fft", "74,1", "189,7"), ("stft", "332,8", "198,8"), ("corr", "33,6", "58,9")):
    b_ = be[(be.kernel == ker) & (be.n == 10**7)].iloc[0]
    cek_frasa("Dinyatakan sebagai throughput", c_, c_, _t(b_.cpu_terbaik_ms))
    cek_frasa("Dinyatakan sebagai throughput", g_, g_, _t(b_.gpu_total_ms))

# --- Simpangan baku, efisiensi, mode daya, dan uji thread di teks (dihitung dari CSV mentah)
def _cv(d, k):
    a = d.groupby(k).waktu_s.agg(["median", "std"])
    return a["std"] / a["median"] * 100
_cc, _cg = _cv(cpu, ["kernel", "impl", "n", "p"]), _cv(gpu, ["kernel", "impl", "n"])
PS = "Median digunakan karena sebagian"
for f_, x in [
    ("di 9 dari 64 skenario CPU", ["9", (_cc > 25).sum(), "64", len(_cc)]),
    ("dan 9 dari 32 skenario GPU", ["9", (_cg > 25).sum(), "32", len(_cg)]),
    ("paling besar 6,7% (CPU) dan 11,1% (GPU)", ["6,7", _cc.xs(10**7, level="n").max(), "11,1", _cg.xs(10**7, level="n").max()]),
    ("mencapai 26% (N", ["26", _cc[("corr", "cpu_numba", 10**5, 4)], "26", _cc[("corr", "cpu_numba", 10**6, 4)]]),
]:
    for t_, v_ in zip(x[::2], x[1::2]):
        cek_frasa(PS, f_, t_, float(v_))
if (_cc[_cc > 25].reset_index().n > 10**6).any() or (_cg[_cg > 25].reset_index().n > 10**6).any():
    gagal.append("stabilitas: ada skenario N = 10^7 dengan simpangan baku > 25%")
_E = lambda n, p: mS("w1", "corr", n, p) / p  # noqa: E731
_b3 = [_E(n, 2) for n in _U[1:]]
P3B = "**Pola.** `scipy.fft(workers=p)` tidak"
cek_frasa(P3B, "E(2) = 0,94–1,00", "0,94", min(_b3)); cek_frasa(P3B, "E(2) = 0,94–1,00", "1,00", max(_b3))
_e8 = [_E(n, 8) for n in _U]
cek_frasa(P3B, "E(8) = 0,38–0,43", "0,38", min(_e8)); cek_frasa(P3B, "E(8) = 0,38–0,43", "0,43", max(_e8))
_s8 = [mS("w1", "corr", n, 8) for n in _U]
cek_frasa(P3B, "S(8) = 3,05–3,41", "3,05", min(_s8)); cek_frasa(P3B, "S(8) = 3,05–3,41", "3,41", max(_s8))
_kf = [(1 / mS("w1", k, n, p) - 1 / p) / (1 - 1 / p) for k in ("fft", "stft") for n in _U for p in (2, 4, 8)]
cek_frasa(P3B, "antara 0,76 dan 1,93", "0,76", min(_kf)); cek_frasa(P3B, "antara 0,76 dan 1,93", "1,93", max(_kf))
_r48 = [mS("w1", "corr", n, 4) / mS("w1", "corr", n, 8) * 100 for n in _U[1:]]
cek_frasa("**Rekomendasi.** Di Windows, `scipy", "80–100% dari S(8)", "80", min(_r48))
cek_frasa("**Rekomendasi.** Di Windows, `scipy", "80–100% dari S(8)", "100", max(_r48))
_np = {k: [_m["w1"][k, "seq_numpy", n, 1] / _m["w1"][k, "cpu_scipy", n, 1] for n in _U] for k in ("fft", "stft")}
P2C = "Terdapat perbedaan presisi antar-pustaka"
cek_frasa(P2C, "2,9–3,5× (FFT 1-D)", "2,9", min(_np["fft"])); cek_frasa(P2C, "2,9–3,5× (FFT 1-D)", "3,5", max(_np["fft"]))
cek_frasa(P2C, "2,7–7,3× (STFT)", "2,7", min(_np["stft"])); cek_frasa(P2C, "2,7–7,3× (STFT)", "7,3", max(_np["stft"]))
_md = pd.read_csv(sorted((AKAR / "results" / "arsip_energy_saver").glob("cpu_*.csv"))[-1]).groupby(["kernel", "impl", "n", "p"]).waktu_s.median() / _m["w1"]
_m7 = _md.xs(10**7, level="n"); _n4 = [_m7[("corr", "cpu_numba", p)] for p in (1, 2, 4)]
PMD = "**Pola.** Pada N = 10^{7}, mode Best"
cek_frasa(PMD, "semua implementasi CPU 1,3–2,1×", "1,3", _m7.min()); cek_frasa(PMD, "semua implementasi CPU 1,3–2,1×", "2,1", _m7.max())
cek_frasa(PMD, "Numba 2,05–2,08× lebih cepat", "2,05", min(_n4)); cek_frasa(PMD, "Numba 2,05–2,08× lebih cepat", "2,08", max(_n4))
cek_frasa(PMD, "hanya 1,48×", "1,48", _m7[("corr", "cpu_numba", 8)])
_oe = pd.read_csv(sorted((AKAR / "results" / "arsip_energy_saver").glob("uji_omp_*.csv"))[-1])
_ow = pd.read_csv(sorted((AKAR / "results" / "omp").glob("uji_omp_*.csv"))[-1])
POM = "Tidak ada konfigurasi yang menghasilkan"
for f_, t_, v_ in [("bervariasi (0,78–1,37)", "0,78", _oe[_oe.p > 1].S_p.min()), ("bervariasi (0,78–1,37)", "1,37", _oe[_oe.p > 1].S_p.max()),
                   ("paling tinggi 1,36", "1,36", _oe.cpu_per_wall.max())]:
    cek_frasa(POM, f_, t_, v_)
for ks, f_, a_, b_ in [("fft_batch", "0,99–1,05 untuk FFT ter-batch", "0,99", "1,05"), ("fft_1d", "0,98–1,05 untuk FFT 1-D", "0,98", "1,05")]:
    _q = _ow[(_ow.kasus == ks) & (_ow.p > 1)].S_p
    cek_frasa(POM, f_, a_, _q.min()); cek_frasa(POM, f_, b_, _q.max())

_kfv = "**Penyebab.** Berdasarkan persamaan (3)"
cek_frasa(_kfv, "sebesar 0,19–0,23", "0,19", kf.e_pada_p_max.min()); cek_frasa(_kfv, "sebesar 0,19–0,23", "0,23", kf.e_pada_p_max.max())
cek_frasa(_kfv, "= 4,32–5,20", "4,32", kf.S_inf_amdahl.min()); cek_frasa(_kfv, "= 4,32–5,20", "5,20", kf.S_inf_amdahl.max())
_ps = kf.set_index("n").p_bintang_amdahl
cek_frasa(_kfv, "p^{*} = 4,03–4,23", "4,03", _ps[10**4]); cek_frasa(_kfv, "p^{*} = 4,03–4,23", "4,23", _ps[10**5])
cek_frasa(_kfv, "menjadi 14,1–33,4 thread", "14,1", _ps[10**7]); cek_frasa(_kfv, "menjadi 14,1–33,4 thread", "33,4", _ps[10**6])
_r5 = [mR(k, "fft", 10**5) for k in _d]
cek_frasa("Titik impas lebih stabil", "rasio 1,00–1,88 pada", "1,00", min(_r5)); cek_frasa("Titik impas lebih stabil", "rasio 1,00–1,88 pada", "1,88", max(_r5))
if min(_r5) < 1 or max(mR(k, "fft", 10**4) for k in _d) >= 1:
    gagal.append("mesin: klaim titik impas FFT 10^4 < N* <= 10^5 tidak sesuai CSV")

# --- SHA-256 berkas RadioML
import json as _js  # noqa: E402
_f = AKAR / "results" / "radioml" / "rml_stream_info.json"
if not _f.is_file():
    gagal.append("RadioML: results/radioml/rml_stream_info.json belum ada (salin dari verified/topik_a/)")
else:
    _h = _js.loads(_f.read_text(encoding="utf-8-sig"))["sha256_pkl"]
    if f"{_h[:8]}…{_h[-9:]}" not in str(K.ISI):
        gagal.append("RadioML: SHA-256 di paper tidak sama dengan rml_stream_info.json")

# --- Lingkungan
v = cpu.iloc[0]
for kata in (v.numpy, v.scipy, v.numba, v.python, str(int(v.core_fisik)), str(int(v.core_logis))):
    dicek += 1
    if not any(kata in sel for bar in K.TABEL["env"]["isi"] for sel in bar):
        gagal.append(f"env: '{kata}' dari CSV tidak muncul di Tabel lingkungan")

# --- Uji transfer tambahan (results/gpu_transfer/)
_ft = sorted((AKAR / "results" / "gpu_transfer").glob("gpu_transfer_2*.csv"))
if not _ft:
    gagal.append("transfer: results/gpu_transfer/gpu_transfer_*.csv tidak ditemukan")
else:
    _tr = pd.read_csv(_ft[-1]); _tm = _tr.groupby(["kernel", "impl", "n"]).waktu_s.median() * 1e3
    if not _tr.lolos_kebenaran.all():
        gagal.append("transfer: ada run yang gagal kriteria kebenaran")
    k_ = None
    for b in K.TABEL["transfer"]["isi"]:
        k_ = b[0] or k_
        for sel_, i_ in zip(b[2:], ("gpu_h2d", "gpu_kernel", "gpu_d2h", "gpu_total")):
            cocok(f"transfer {k_} {b[1]} {i_}", sel_, [_tm[_nm[k_], i_, N(b[1])]])
    def _pt(k, n):  # porsi H2D + D2H dari jumlah ketiga komponen (%)
        h, g, d_ = (_tm[k, i, n] for i in ("gpu_h2d", "gpu_kernel", "gpu_d2h"))
        return (h + d_) / (h + g + d_) * 100
    _ps_, _pc_ = [_pt("stft", n) for n in _U], [_pt("corr", n) for n in _U]
    cek_frasa("Untuk STFT, transfer", "mencakup 74–99% dari", "74", min(_ps_)); cek_frasa("Untuk STFT, transfer", "mencakup 74–99% dari", "99", max(_ps_))
    cek_frasa(P95, "mencakup 13–32% dari", "13", min(_pc_)); cek_frasa(P95, "mencakup 13–32% dari", "32", max(_pc_))
    cek_frasa("Setiap run dicatat", "480 run pada uji transfer", "480", len(_tr))
    _ct = _cv(_tr, ["kernel", "impl", "n"])
    _fr = f"dilampaui di {(_ct > 25).sum()} dari {len(_ct)} skenario"
    cek_frasa("Median digunakan karena sebagian", _fr, str((_ct > 25).sum()), float((_ct > 25).sum()))
    _rt = lambda k, n: be[(be.kernel == k) & (be.n == n)].cpu_terbaik_ms.iloc[0] / _tm[k, "gpu_total", n]  # noqa: E731
    if not (_rt("fft", 10**4) < 1 < _rt("fft", 10**5) and _rt("corr", 10**5) < 1 < _rt("corr", 10**6) and max(_rt("stft", n) for n in _U) < 1):
        gagal.append("transfer: klaim titik impas sama tidak sesuai CSV")

print(f"Angka dicek: {dicek}")
if gagal:
    print(f"TIDAK COCOK ({len(gagal)}):")
    for g in gagal:
        print("  -", g)
    sys.exit(1)
print("SEMUA COCOK dengan CSV.")
