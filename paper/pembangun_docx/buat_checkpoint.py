# -*- coding: utf-8 -*-
"""Bangun satu dokumen gabungan Checkpoint 1 (Design Brief + log baseline) dan
Checkpoint 2 (log CSV + kriteria kebenaran + Bab II dalam templat IEEE).

    python paper/pembangun_docx/buat_checkpoint.py KELUARAN.docx

Bab II diambil dari konten.py (isi yang sama dengan paper). Semua angka pada
halaman log dihitung langsung dari CSV di results/, tidak diketik.
"""
import re
import runpy
import sys
from pathlib import Path

import docx
import pandas as pd
from docx.enum.text import WD_ALIGN_PARAGRAPH as RATA
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

SINI = Path(__file__).resolve().parent
AKAR = SINI.parents[1]
HASIL = AKAR / "results"
sys.path.insert(0, str(SINI))
import konten as K  # noqa: E402

OUT = sys.argv[1]

# ------------------------------------------------------------ 1. Bab II lewat build.py
i2 = next(i for i, (j, t) in enumerate(K.ISI) if j == "h1" and t.startswith("Metodologi"))
i3 = next(i for i, (j, t) in enumerate(K.ISI) if j == "h1" and t.startswith("Hasil"))
K.ISI = K.ISI[i2:i3]
dirujuk = set(re.findall(r"\[@([A-Z]+)\]", str(K.ISI)))
K.REF = {k: v for k, v in K.REF.items() if k in dirujuk}
K.AI_ABSTRAK = None
sys.argv = ["build.py", str(AKAR / "paper" / "Paper_IEEE_Topik_A.docx"), str(HASIL / "figures"), OUT]
runpy.run_path(str(SINI / "build.py"), run_name="__main__")

d = docx.Document(OUT)
body = d.element.body


def gaya(el):
    s = el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    return s.get(qn("w:val")) if s is not None else None


# hanya Bab II yang diminta di Checkpoint 2: abstrak tidak disertakan, nomor bab tetap II
for el in list(body):
    if el.tag == qn("w:p") and gaya(el) in ("Abstract", "Keywords"):
        body.remove(el)
num = d.part.numbering_part.element
nid = d.styles.element.find(f".//{qn('w:style')}[@{qn('w:styleId')}='Heading1']//{qn('w:numId')}").get(qn("w:val"))
aid = num.find(f"{qn('w:num')}[@{qn('w:numId')}='{nid}']/{qn('w:abstractNumId')}").get(qn("w:val"))
lvl = num.find(f"{qn('w:abstractNum')}[@{qn('w:abstractNumId')}='{aid}']/{qn('w:lvl')}[@{qn('w:ilvl')}='0']")
lvl.find(qn("w:start")).set(qn("w:val"), "2")

judul_paper = next(el for el in body if gaya(el) == "papertitle")
pb = OxmlElement("w:pageBreakBefore")
judul_paper.find(qn("w:pPr")).find(qn("w:pStyle")).addnext(pb)

# ------------------------------------------------------------ 2. alat bantu halaman depan
TOKEN = re.compile(r"(\*\*.+?\*\*|`.+?`|_\{.+?\}|\^\{.+?\})")
FONT, UKURAN = "Times New Roman", 11


def isi(p, teks, ukuran, tebal=False):
    for bag in TOKEN.split(teks):
        if not bag:
            continue
        kode = bag[0] == "`"
        t = bag[2:-2] if bag[:2] == "**" else bag[1:-1] if kode else bag[2:-1] if bag[:2] in ("_{", "^{") else bag
        r = p.add_run(t)
        f = "Courier New" if kode else FONT
        r.font.name, r.font.size = f, Pt(ukuran - 1 if kode else ukuran)
        r._r.rPr.rFonts.set(qn("w:cs"), f)
        r.bold = True if (tebal or bag[:2] == "**") else None
        if bag[:2] == "_{":
            r.font.subscript = True
        elif bag[:2] == "^{":
            r.font.superscript = True


def pindah(el):
    judul_paper.addprevious(el)


def par(teks, ukuran=UKURAN, rata=RATA.JUSTIFY, sebelum=0, sesudah=4, tebal=False, halaman_baru=False, lekat=False):
    p = d.add_paragraph()
    f = p.paragraph_format
    p.alignment, f.space_before, f.space_after, f.first_line_indent = rata, Pt(sebelum), Pt(sesudah), Pt(0)
    f.line_spacing, f.page_break_before, f.keep_with_next = 1.0, halaman_baru or None, lekat or None
    isi(p, teks, ukuran, tebal)
    pindah(p._p)


def bagian(teks, halaman_baru=False):
    par(teks, 12.5, RATA.LEFT, 0 if halaman_baru else 9, 4, True, halaman_baru, True)
    ppr = body[list(body).index(judul_paper) - 1].find(qn("w:pPr"))
    b = OxmlElement("w:pBdr"); g = OxmlElement("w:bottom")
    for a, v in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", "444444")):
        g.set(qn("w:" + a), v)
    b.append(g)
    ppr.find(qn("w:spacing")).addprevious(b)


def sub(teks):
    par(teks, UKURAN + 0.5, RATA.LEFT, 5, 2, True, lekat=True)


def tabel(lebar, kepala, baris, ukuran=9.5, kanan=()):
    t = d.add_table(rows=0, cols=len(lebar))
    t.autofit = False
    pr = t._tbl.tblPr
    w = pr.find(qn("w:tblW"))
    if w is None:
        w = OxmlElement("w:tblW"); pr.append(w)
    w.set(qn("w:w"), str(sum(lebar))); w.set(qn("w:type"), "dxa")
    bd = OxmlElement("w:tblBorders")
    for s in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:" + s)
        for a, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "777777")):
            e.set(qn("w:" + a), v)
        bd.append(e)
    lay = pr.find(qn("w:tblLayout"))
    lay.addprevious(bd) if lay is not None else pr.append(bd)
    for g, x in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), lebar):
        g.set(qn("w:w"), str(x))
    for k, br in enumerate([kepala] + baris):
        row = t.add_row()
        trpr = row._tr.get_or_add_trPr(); trpr.append(OxmlElement("w:cantSplit"))
        if k == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for j, (c, teks) in enumerate(zip(row.cells, br)):
            c.width = docx.shared.Twips(lebar[j])
            if k == 0:
                sh = OxmlElement("w:shd")
                for a, v in (("val", "clear"), ("color", "auto"), ("fill", "E6E6E6")):
                    sh.set(qn("w:" + a), v)
                c._tc.get_or_add_tcPr().append(sh)
            p = c.paragraphs[0]
            p.alignment = RATA.RIGHT if j in kanan else RATA.LEFT
            f = p.paragraph_format
            f.space_before, f.space_after, f.line_spacing, f.first_line_indent = Pt(1.5), Pt(1.5), 1.0, Pt(0)
            isi(p, teks, ukuran, tebal=(k == 0))
    pindah(t._tbl)


def koma(x, n):
    return f"{x:.{n}f}".replace(".", ",")


def ms(median, x):
    """x ditulis dengan jumlah desimal yang mengikuti besar mediannya."""
    return koma(x, 3 if median < 1 else 2 if median < 10 else 1)


def galat(e):
    if e == 0:
        return "acuan"
    m, p = f"{e:.1e}".split("e")
    return f"{m.replace('.', ',')} × 10^{{−{abs(int(p))}}}"


def ribu(n):
    return f"{n:,}".replace(",", ".")


# ------------------------------------------------------------ 3. Checkpoint 1: Design Brief
par("Checkpoint 1 dan 2: Proyek Akhir Sistem Paralel", 15, RATA.CENTER, 0, 2, True)
par("**Topik A.** Akselerasi Pemrosesan Sinyal RF (CPU Multi-Core vs. GPU)", UKURAN, RATA.CENTER, 0, 1)
par("**Kelompok 10**, Teknik Komputer, Universitas Andalas", UKURAN, RATA.CENTER, 0, 1)
par("Monica Cania (2411511003) dan Aliyah Zahratul Salsa Dira (2411511011)", UKURAN, RATA.CENTER, 0, 1)
par("Repositori: github.com/monicacania11-dev/sispar-topik-a", UKURAN, RATA.CENTER, 0, 0)

bagian("Checkpoint 1-A. Design Brief")
par("**Pertanyaan riset.** Pada ukuran sinyal berapa GPU mulai lebih cepat daripada CPU multi-core, dan komponen apa "
    "(transfer PCIe, peluncuran kernel, pembuatan plan cuFFT) yang mendominasi pada ukuran kecil?")
sub("1. Hipotesis")
par("**H1 (titik impas).** Terdapat ukuran N* sehingga untuk N < N* GPU lebih lambat daripada CPU multi-core apabila "
    "transfer H2D/D2H diperhitungkan, karena biaya tetap GPU tidak bergantung pada N.", sesudah=2)
par("**H2 (mekanisme paralelisasi FFT).** FFT 1-D panjang dan FFT ter-batch (STFT) dengan jumlah sampel yang sama "
    "menghasilkan S(p) yang berbeda. Arah perbedaannya ditentukan melalui pengukuran.", sesudah=2)
par("**H3 (batas paralelisme).** Pada matched filter, penggantian algoritma direct O(N·M) dengan algoritma berbasis FFT "
    "O(N log N) lebih menguntungkan daripada paralelisasi algoritma direct. Kriteria uji: S_{abs}(p) < 1.")
sub("2. Pendekatan yang dipilih")
tabel([2100, 2900, 2720, 2400], ["Beban kerja", "Sekuensial (T₁ absolut)", "CPU paralel", "GPU (Colab T4)"], [
    ["FFT 1-D, N = 10^{4}–10^{7}", "`numpy.fft.fft`", "`scipy.fft.fft`, workers = p", "`cupy.fft.fft`"],
    ["STFT, L = 1024", "`numpy.fft.fft`, axis = 1", "`scipy.fft.fft`, workers = p", "`cupy.fft.fft`, axis = 1"],
    ["Matched filter, M = 128", "direct dan berbasis FFT", "Numba `prange`, direct", "`ElementwiseKernel`"]])
par("Jumlah thread p = 1, 2, 4, 8 dengan minimal lima run per skenario setelah pemanasan. Median dan simpangan baku dilaporkan.",
    sebelum=4)
sub("3. Pendekatan alternatif yang dipertimbangkan dan alasan ditolak")
par("Paralelisme berbasis proses (`multiprocessing`, joblib) ditolak karena kernel Numba telah melepas GIL, sehingga proses "
    "terpisah hanya menambah biaya serialisasi 80 MB per worker. FFT buatan sendiri di Numba ditolak karena Numba tidak "
    "mendukung `np.fft` dalam mode `@njit` dan implementasi sederhana menghasilkan baseline yang tidak setara. Baseline "
    "tunggal untuk korelasi ditolak karena mencampurkan pengaruh algoritma dengan pengaruh jumlah thread. Kernel GPU dengan "
    "tiling shared memory ditolak karena algoritmanya berbeda dari versi CPU. Perkalian matriks-vektor dengan jendela "
    "bergeser ditolak karena memerlukan 10,24 GB pada N = 10^{7}. Klaster multi-node ditolak karena tidak diwajibkan untuk "
    "Topik A dan hanya menambah biaya serialisasi.")
sub("4. Rencana eksperimen")
tabel([560, 6360, 3200], ["No.", "Eksperimen", "Keluaran"], [
    ["E0", "Diagnostik mesin: core fisik/logis, penguncian BLAS, rasio cpu/wall", "tabel lingkungan"],
    ["E1", "Waktu terhadap N (log–log) untuk 3 kernel, 4 ukuran, dan 4 nilai p", "`fig_waktu_vs_N_*.png`"],
    ["E2", "Strong scaling S(p) dan E(p) dibandingkan ideal", "`fig_speedup_*.png`"],
    ["E3", "Karp–Flatt e(p) dan perbandingan dengan hukum Amdahl", "`fig_karp_flatt_*.png`"],
    ["E4", "GPU: waktu kernel, H2D, dan D2H terpisah; titik impas ditandai", "`fig_breakeven_gpu_*.png`"],
    ["E5", "Galat relatif per N terhadap ambang 10^{−4}", "`fig_kriteria_kebenaran.png`"],
    ["E6", "Pengaruh `OMP_NUM_THREADS` terhadap S(p) `scipy.fft`", "`results/omp/`"]])
par("Di luar rencana awal, dilakukan juga uji memori pinned (pengganti Iso-Core), uji frame RadioML 2016.10A, dan "
    "pengulangan pengukuran CPU di laptop kedua.", sebelum=4, sesudah=0)

# ------------------------------------------------------------ 4. log baseline dan log CSV
f_cpu = sorted((HASIL / "raw").glob("cpu_*.csv"))
f_gpu = sorted((HASIL / "raw").glob("gpu_colab_*.csv"))
assert len(f_cpu) == 1 and len(f_gpu) == 1
cpu = pd.read_csv(f_cpu[0])
U = [10**4, 10**5, 10**6, 10**7]


def baris_baseline(nama, peran, kernel, impl):
    x = cpu[(cpu.kernel == kernel) & (cpu.impl == impl) & (cpu.p == 1)]
    sel = []
    for n in U:
        w = x[x.n == n].waktu_s * 1e3
        assert len(w) >= 5
        sel.append(f"{ms(w.median(), w.median())} ± {ms(w.median(), w.std())}")
    return [nama, peran] + sel + [galat(x.rel_err.max())]


v = cpu.iloc[0]
bagian("Checkpoint 1-B. Log baseline", halaman_baru=True)
par(f"Baseline diukur di laptop 1 (AMD Ryzen 5 7540U, {int(v.core_fisik)} core fisik/{int(v.core_logis)} logis, RAM "
    f"{koma(v.ram_gb, 1)} GB, Windows 11, Python {v.python}) dengan BLAS dikunci pada satu thread. Tabel memuat median ± simpangan "
    f"baku dalam milidetik dari lima run. Waktu pemanasan dicatat terpisah pada kolom `warmup_s`, dan rata-rata setiap skenario tersedia di "
    f"`results/tables/agregat_waktu.csv`. Sumber: `results/raw/{f_cpu[0].name}`.")
tabel([1900, 1500, 1300, 1300, 1400, 1520, 1200],
      ["Implementasi", "Peran", "N = 10^{4}", "N = 10^{5}", "N = 10^{6}", "N = 10^{7}", "Galat maks."], [
    baris_baseline("FFT 1-D, NumPy", "T₁ absolut", "fft", "seq_numpy"),
    baris_baseline("FFT 1-D, SciPy p = 1", "T₁ relatif", "fft", "cpu_scipy"),
    baris_baseline("STFT, NumPy", "T₁ absolut", "stft", "seq_numpy"),
    baris_baseline("STFT, SciPy p = 1", "T₁ relatif", "stft", "cpu_scipy"),
    baris_baseline("Korelasi direct", "acuan kebenaran", "corr", "seq_direct"),
    baris_baseline("Korelasi berbasis FFT", "T₁ absolut", "corr", "seq_fft"),
    baris_baseline("Korelasi Numba p = 1", "T₁ relatif", "corr", "cpu_numba")], 9, kanan=(2, 3, 4, 5, 6))

bagian("Checkpoint 2-A. Log CSV mentah dan kriteria kebenaran")
tes = (HASIL / "bukti_tes.txt").read_text(encoding="utf-8-sig")
n_tes = int(re.search(r"(\d+) passed", tes).group(1))
assert "failed" not in tes
par(f"Kriteria kebenaran Topik A adalah galat relatif ‖a − b‖/‖a‖ < 10^{{−4}}. Seluruh {n_tes} uji pada `tests/` lulus "
    "(`results/bukti_tes.txt`). Kebenaran diperiksa pada keluaran setiap skenario, yaitu kombinasi kernel, implementasi, N, dan p, "
    "terhadap implementasi acuan. Skenario acuan dan skenario transfer data saja tidak dihitung dalam kolom Skenario diperiksa.")
LOG = [("Hasil utama CPU, laptop 1", "raw/cpu_*.csv"), ("Hasil utama GPU, Colab T4", "raw/gpu_colab_*.csv"),
       ("Replikasi CPU, laptop 2 Windows", "antar_mesin/laptop2_windows/cpu_*.csv"),
       ("Replikasi CPU, laptop 2 WSL2", "antar_mesin/laptop2_wsl2/cpu_*.csv"),
       ("Pembanding mode energy saver", "arsip_energy_saver/cpu_*.csv"),
       ("GPU run pertama (start dingin)", "arsip_gpu_v1/gpu_colab_*.csv"),
       ("Frame RadioML 2016.10A", "radioml/[cg]pu_radioml_*.csv"),
       ("Memori pinned dan pageable", "pinned/gpu_pinned_*.csv")]
br, total, diperiksa = [], 0, 0
for nama, pola in LOG:
    x = pd.concat(pd.read_csv(f) for f in sorted(HASIL.glob(pola)))
    cek = x[x.rel_err > 0]  # 0 = acuan atau transfer data saja
    assert cek.lolos_kebenaran.astype(str).str.lower().eq("true").all() and cek.rel_err.max() < 1e-4, nama
    skenario = sum(len(y.groupby(["kernel", "impl", "n"] + (["p"] if "p" in y else [])))
                   for y in (cek_f[cek_f.rel_err > 0] for cek_f in map(pd.read_csv, sorted(HASIL.glob(pola)))))
    total += len(x); diperiksa += skenario
    br.append([nama, "`results/" + pola.split("/[")[0].rsplit("/", 1)[0] + "/`" if "[" not in pola else "`results/radioml/`",
               ribu(len(x)), f"{skenario} / {skenario}", galat(cek.rel_err.max())])
br.append(["**Jumlah**", "", f"**{ribu(total)}**", f"**{ribu(diperiksa)} / {ribu(diperiksa)}**", ""])
tabel([3200, 3120, 900, 1700, 1200], ["Pengukuran", "Lokasi", "Run", "Skenario lolos / diperiksa", "Galat maks."], br, 9, kanan=(2, 3, 4))

bagian("Kelengkapan terhadap TOR")
tabel([1000, 3500, 900, 4720], ["Bagian", "Ketentuan TOR", "Status", "Bukti"], [
    ["CP 1", "Hipotesis", "Ada", "Design Brief butir 1"],
    ["CP 1", "Pendekatan dan alternatif yang ditolak", "Ada", "Design Brief butir 2 dan 3"],
    ["CP 1", "Rencana eksperimen", "Ada", "Design Brief butir 4"],
    ["CP 1", "Log baseline", "Ada", "Checkpoint 1-B"],
    ["CP 2", "Log CSV mentah", "Ada", f"Checkpoint 2-A, {ribu(total)} run"],
    ["CP 2", "Kode lolos kriteria kebenaran", "Ada", f"`src/`, `tests/`, {n_tes} uji lulus"],
    ["CP 2", "Bab II dalam templat IEEE", "Ada", "Checkpoint 2-B, halaman berikutnya"]], 9)
par("**Checkpoint 2-B** dimulai pada halaman berikutnya. Rujukan ke Bab III di dalamnya mengacu pada makalah lengkap, "
    "`paper/Paper_IEEE_Topik_A.pdf`.", sebelum=6)
par("**Pernyataan penggunaan AI.** Draf Design Brief dan Bab II serta kode disusun dengan bantuan AI (Claude). Seluruh data berasal "
    "dari pengukuran kelompok. Rinciannya tersedia di `AI_USAGE.md`.")

d.core_properties.title = "Checkpoint 1 dan 2: Proyek Akhir Sistem Paralel, Topik A, Kelompok 10"
d.save(OUT)
print("total run:", total, "| tes:", n_tes, "->", OUT)
