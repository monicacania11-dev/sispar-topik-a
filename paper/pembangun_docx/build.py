# -*- coding: utf-8 -*-
"""Bangun paper IEEE dari template konferensi (sudah dikonversi ke OOXML transitional).

pemakaian: python build.py TEMPLATE_TRANSITIONAL.docx FOLDER_GAMBAR OUTPUT.docx
TEMPLATE boleh juga berupa paper yang sudah jadi (Paper_IEEE_Topik_A.docx): gaya dan
tata letaknya dipakai ulang, isinya dibangun kembali dari konten.py.
"""
import copy
import re
import sys
import zipfile
from pathlib import Path

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches

import konten as K

TPL, FIGDIR, OUT = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
d = docx.Document(TPL)
body = d.element.body
anak = list(body.iterchildren())


def gaya(el):  # None untuk elemen tanpa gaya
    p = el.find(qn("w:pPr"))
    s = p.find(qn("w:pStyle")) if p is not None else None
    return s.get(qn("w:val")) if s is not None else None


def teks_el(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


# True bila TEMPLATE adalah paper hasil build sebelumnya
SUDAH_JADI = any(gaya(el) == "Heading1" and teks_el(el) == "Pendahuluan" for el in anak if el.tag == qn("w:p"))
if SUDAH_JADI:  # lepaskan gambar lama agar tidak menumpuk di berkas
    for rid, rel in list(d.part.rels.items()):
        if rel.reltype.endswith("/image"):
            del d.part.rels[rid]

proto = {}
for el in anak:
    if el.tag == qn("w:p"):
        g = gaya(el)
        if SUDAH_JADI and g == "tablefootnote" and teks_el(el).startswith("Keterangan AI"):
            continue  # gaya keterangan AI sudah dimodifikasi; pakai catatan tabel yang asli
        if g and g not in proto:
            proto[g] = copy.deepcopy(el)
tbl_proto = next(el for el in anak if el.tag == qn("w:tbl"))
batas_proto = copy.deepcopy(tbl_proto.find(".//" + qn("w:tcBorders")))

# ---------------------------------------------------------------- markup -> run
TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|`.+?`|_\{.+?\}|\^\{.+?\}|\[@[A-Z]+\])")
ROMAWI = ["I","II","III","IV","V","VI","VII","VIII","IX","X","XI","XII","XIII","XIV","XV","XVI","XVII","XVIII","XIX","XX"]
NO_GBR = {k: i + 1 for i, k in enumerate([x for j, x in K.ISI if j in ("gambar", "kode")])}
NO_TBL = {k: ROMAWI[i] for i, k in enumerate([x for j, x in K.ISI if j == "tabel"])}
def rujukan(t):
    t = re.sub(r"\[#(\w+)\]", lambda m: str(NO_GBR[m.group(1)]), t)
    return re.sub(r"\[\$(\w+)\]", lambda m: NO_TBL[m.group(1)], t)

urutan_ref = []


def nomor_ref(k):
    if k not in urutan_ref:
        urutan_ref.append(k)
    return urutan_ref.index(k) + 1


def run(teks, b=False, i=False, kode=False, va=None, rpr_dasar=None):
    r = OxmlElement("w:r")
    rpr = copy.deepcopy(rpr_dasar) if rpr_dasar is not None else OxmlElement("w:rPr")
    if kode:
        f = OxmlElement("w:rFonts")
        for a in ("w:ascii", "w:hAnsi", "w:cs"):
            f.set(qn(a), "Courier New")
        rpr.append(f)
    if b:
        rpr.append(OxmlElement("w:b"))
    if i:
        rpr.append(OxmlElement("w:i"))
    if kode:
        sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "17"); rpr.append(sz)
    if va:
        v = OxmlElement("w:vertAlign"); v.set(qn("w:val"), va); rpr.append(v)
    r.append(rpr)
    t = OxmlElement("w:t"); t.text = teks
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)
    return r


def runs(teks, rpr_dasar=None, miring_dasar=False):
    out = []
    teks = rujukan(teks)
    for bag in TOKEN.split(teks):
        if not bag:
            continue
        if bag.startswith("**"):
            out += [run(x.text if hasattr(x, "text") else x, b=True, rpr_dasar=rpr_dasar)
                    for x in [bag[2:-2]]]
        elif bag.startswith("[@"):
            out.append(run(f"[{nomor_ref(bag[2:-1])}]", rpr_dasar=rpr_dasar))
        elif bag.startswith("`"):
            out.append(run(bag[1:-1], kode=True, rpr_dasar=rpr_dasar))
        elif bag.startswith("_{"):
            out.append(run(bag[2:-1], va="subscript", i=miring_dasar, rpr_dasar=rpr_dasar))
        elif bag.startswith("^{"):
            out.append(run(bag[2:-1], va="superscript", rpr_dasar=rpr_dasar))
        elif bag.startswith("*"):
            out.append(run(bag[1:-1], i=True, rpr_dasar=rpr_dasar))
        else:
            out.append(run(bag, rpr_dasar=rpr_dasar))
    return out


def para(gaya_id, teks="", rpr_dasar=None):
    p = copy.deepcopy(proto[gaya_id])
    for c in list(p):
        if c.tag != qn("w:pPr"):
            p.remove(c)
    for r in runs(teks, rpr_dasar):
        p.append(r)
    return p


# ---------------------------------------------------------------- tabel
def sel(teks, lebar, gaya_p, kepala=False):
    tc = OxmlElement("w:tc")
    tcpr = OxmlElement("w:tcPr")
    w = OxmlElement("w:tcW"); w.set(qn("w:w"), str(lebar)); w.set(qn("w:type"), "dxa")
    tcpr.append(w); tcpr.append(copy.deepcopy(batas_proto))
    va = OxmlElement("w:vAlign"); va.set(qn("w:val"), "center"); tcpr.append(va)
    tc.append(tcpr)
    p = OxmlElement("w:p"); ppr = OxmlElement("w:pPr")
    ps = OxmlElement("w:pStyle"); ps.set(qn("w:val"), gaya_p); ppr.append(ps)
    ppr.append(OxmlElement("w:keepNext"))
    if not kepala:
        jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "left"); ppr.append(jc)
    p.append(ppr)
    for r in runs(teks):
        p.append(r)
    tc.append(p)
    return tc


def tabel(kunci):
    T = K.TABEL[kunci]
    assert sum(T["lebar"]) <= K.W, (kunci, sum(T["lebar"]))
    hasil = [para("tablehead", T["judul"])]
    if hasil[0].find(qn("w:pPr")).find(qn("w:keepNext")) is None:
        hasil[0].find(qn("w:pPr")).insert(1, OxmlElement("w:keepNext"))
    tbl = OxmlElement("w:tbl")
    tblpr = copy.deepcopy(tbl_proto.find(qn("w:tblPr")))
    tblpr.find(qn("w:tblW")).set(qn("w:w"), str(sum(T["lebar"])))
    for lama in tblpr.findall(qn("w:tblCellMar")):
        tblpr.remove(lama)
    mar = OxmlElement("w:tblCellMar")
    for sisi in ("w:left", "w:right"):
        e = OxmlElement(sisi); e.set(qn("w:w"), "57"); e.set(qn("w:type"), "dxa"); mar.append(e)
    lay = tblpr.find(qn("w:tblLook"))
    (lay.addprevious(mar) if lay is not None else tblpr.append(mar))
    tbl.append(tblpr)
    grid = OxmlElement("w:tblGrid")
    for x in T["lebar"]:
        g = OxmlElement("w:gridCol"); g.set(qn("w:w"), str(x)); grid.append(g)
    tbl.append(grid)
    baris = [(T["kepala"], True)] + [(b, False) for b in T["isi"]]
    for isi, kepala in baris:
        tr = OxmlElement("w:tr")
        trpr = OxmlElement("w:trPr"); cs = OxmlElement("w:cantSplit"); trpr.append(cs)
        if kepala:
            th = OxmlElement("w:tblHeader"); trpr.append(th)
        tr.append(trpr)
        for teks, lebar in zip(isi, T["lebar"]):
            tr.append(sel(teks, lebar, "tablecolhead" if kepala else "tablecopy", kepala))
        tbl.append(tr)
    hasil.append(tbl)
    if T.get("catatan"):
        cat = para("tablefootnote", T["catatan"])
        npr = cat.find(qn("w:pPr")).find(qn("w:numPr"))
        if npr is not None:
            npr.getparent().remove(npr)
        ppr = cat.find(qn("w:pPr"))
        for lama in ppr.findall(qn("w:spacing")):
            ppr.remove(lama)
        sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "40"); sp.set(qn("w:after"), "140")
        ppr.find(qn("w:pStyle")).addnext(sp)
        hasil.append(cat)
    else:
        # jarak 7 pt di bawah tabel tanpa catatan, sama dengan tabel yang bercatatan
        kosong = OxmlElement("w:p"); ppr = OxmlElement("w:pPr"); sp = OxmlElement("w:spacing")
        for a, v in (("before", "0"), ("after", "0"), ("line", "140"), ("lineRule", "exact")):
            sp.set(qn("w:" + a), v)
        ppr.append(sp); kosong.append(ppr); hasil.append(kosong)
    return hasil


# ---------------------------------------------------------------- gambar
def gambar(kunci):
    berkas, keterangan = K.GAMBAR[kunci]
    f = (Path(__file__).parent / berkas[5:]) if berkas.startswith("ieee:") else FIGDIR / berkas
    if not f.exists():
        raise SystemExit(f"gambar hilang: {f}")
    p = d.add_paragraph()
    p.alignment = 1
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = docx.shared.Pt(6)
    p.paragraph_format.space_after = docx.shared.Pt(0)
    p.add_run().add_picture(str(f), width=Inches(getattr(K, "LEBAR_GAMBAR", {}).get(kunci, 3.3)))
    el = p._p
    el.getparent().remove(el)
    return [el, para("figurecaption", keterangan)]


def kode(kunci):
    baris, keterangan = K.KODE[kunci]
    hasil = []
    for k, teks in enumerate(baris):
        p = OxmlElement("w:p"); ppr = OxmlElement("w:pPr")
        sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "60" if k == 0 else "0"); sp.set(qn("w:after"), "0"); sp.set(qn("w:line"), "200"); sp.set(qn("w:lineRule"), "exact")
        ppr.append(OxmlElement("w:keepNext")); ppr.append(sp)
        ind = OxmlElement("w:ind"); ind.set(qn("w:left"), "120"); ppr.append(ind)
        jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "left"); ppr.append(jc)
        p.append(ppr)
        rpr = OxmlElement("w:rPr"); f = OxmlElement("w:rFonts")
        for a in ("w:ascii", "w:hAnsi", "w:cs"):
            f.set(qn(a), "Courier New")
        rpr.append(f); sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "14"); rpr.append(sz)
        r = OxmlElement("w:r"); r.append(rpr)
        t = OxmlElement("w:t"); t.text = teks; t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        r.append(t); p.append(r); hasil.append(p)
    hasil.append(para("figurecaption", keterangan))
    return hasil


# ---------------------------------------------------------------- keterangan bantuan AI
def catatan_ai(teks):
    """Paragraf kecil rata kiri-kanan di bawah bab/tabel/gambar: bagian mana yang dibantu AI."""
    p = para("tablefootnote", teks)
    ppr = p.find(qn("w:pPr"))
    gaya = ppr.find(qn("w:pStyle"))
    for c in list(ppr):
        ppr.remove(c)
    ppr.append(gaya)
    npr = OxmlElement("w:numPr"); nid = OxmlElement("w:numId"); nid.set(qn("w:val"), "0"); npr.append(nid); ppr.append(npr)
    sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "40"); sp.set(qn("w:after"), "120"); ppr.append(sp)
    ind = OxmlElement("w:ind"); ind.set(qn("w:left"), "0"); ind.set(qn("w:hanging"), "0"); ind.set(qn("w:firstLine"), "0"); ppr.append(ind)
    jc = OxmlElement("w:jc"); jc.set(qn("w:val"), "both"); ppr.append(jc)
    for r in p.iter(qn("w:r")):
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            rpr = OxmlElement("w:rPr"); r.insert(0, rpr)
        if rpr.find(qn("w:i")) is None:
            rpr.append(OxmlElement("w:i"))
    return p


# ---------------------------------------------------------------- persamaan
n_eq = [0]


def persamaan(teks):
    n_eq[0] += 1
    p = copy.deepcopy(proto["equation"])
    for c in list(p):
        if c.tag != qn("w:pPr"):
            p.remove(c)
    tab = lambda: (lambda r: (r.append(OxmlElement("w:tab")), r)[1])(OxmlElement("w:r"))
    p.append(tab())
    tnr = OxmlElement("w:rPr"); f = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        f.set(qn(a), "Times New Roman")
    tnr.append(f)
    for r in runs(teks, rpr_dasar=tnr):
        p.append(r)
    p.append(tab())
    p.append(run(f"({n_eq[0]})"))
    return p


# ---------------------------------------------------------------- judul dan penulis
def isi_ulang(el, potongan):
    """potongan: list (teks, miring) dipisah baris baru."""
    r0 = el.find(".//" + qn("w:r"))
    rpr0 = r0.find(qn("w:rPr")) if r0 is not None else None
    for c in list(el):
        if c.tag != qn("w:pPr"):
            el.remove(c)
    for k, (teks, miring) in enumerate(potongan):
        if k:
            br = OxmlElement("w:r"); br.append(OxmlElement("w:br")); el.append(br)
        el.append(run(teks, i=miring, rpr_dasar=rpr0))


isi_ulang(anak[0], [(K.JUDUL, False)])
if SUDAH_JADI:
    if gaya(anak[1]) == gaya(anak[2]) == "Author" and not (teks_el(anak[1]) + teks_el(anak[2])).strip():
        body.remove(anak[1])  # cukup satu baris kosong antara judul dan penulis
    blok_penulis = [el for el in anak if gaya(el) == "Author" and teks_el(el).strip()]
    assert len(blok_penulis) == 2
else:
    isi_ulang(anak[1], [("", False)])
    blok_penulis = [anak[i] for i in (4, 6)]
    for i in (5, 7, 8, 9):
        body.remove(anak[i])
# section blok penulis: 3 kolom -> 2 kolom
for el in anak[9:14]:
    sp = el.find(".//" + qn("w:sectPr"))
    if sp is not None and sp.find(qn("w:cols")) is not None and sp.find(qn("w:cols")).get(qn("w:num")) == "3":
        sp.find(qn("w:cols")).set(qn("w:num"), "2")
        break
gaya_penulis = blok_penulis[0].find(qn("w:pPr")).find(qn("w:pStyle")).get(qn("w:val"))
for k, el in enumerate(blok_penulis, start=1):
    ppr = el.find(qn("w:pPr"))
    ps = ppr.find(qn("w:pStyle"))
    if ps is None:
        ps = OxmlElement("w:pStyle"); ppr.insert(0, ps)
    ps.set(qn("w:val"), gaya_penulis)
    for r in el.iter(qn("w:rPr")):
        for c in list(r):
            if c.tag in (qn("w:sz"), qn("w:szCs"), qn("w:i"), qn("w:iCs")):
                r.remove(c)
    pn = (getattr(K, "PENULIS", None) or [{}] * 2)[k - 1]
    baris = [(pn.get("nama", f"[Nama Anggota {k}]"), False)]
    if pn.get("nim"):
        baris.append((f"NIM {pn['nim']}", False))
    baris += [(pn.get("prodi", "[Program Studi]"), True), (pn.get("universitas", "[Universitas]"), True),
              (pn.get("kota", "[Kota]") + ", Indonesia", False)]
    if pn.get("email", "[email]"):  # email kosong = baris email tidak ditampilkan
        baris.append((pn.get("email", "[email]"), False))
    isi_ulang(el, baris)
    # spasi kedua penulis disamakan supaya nama sejajar di Word
    for lama in ppr.findall(qn("w:spacing")):
        ppr.remove(lama)
    sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "0"); sp.set(qn("w:beforeAutospacing"), "0"); sp.set(qn("w:after"), "40"); sp.set(qn("w:afterAutospacing"), "0")
    ps.addnext(sp)
    if k > 1:
        cb = OxmlElement("w:r"); br = OxmlElement("w:br"); br.set(qn("w:type"), "column"); cb.append(br)
        el.find(qn("w:pPr")).addnext(cb)

if SUDAH_JADI:
    abstrak = next(el for el in anak if gaya(el) == "Abstract")
    kata_kunci = next(el for el in anak if gaya(el) == "Keywords")
else:
    abstrak, kata_kunci = anak[14], anak[15]
mulai = anak.index(kata_kunci) + 1
r0 = abstrak.find(".//" + qn("w:r")).find(qn("w:rPr"))
for c in list(abstrak):
    if c.tag != qn("w:pPr"):
        abstrak.remove(c)
abstrak.append(run("Abstrak", i=True, rpr_dasar=r0))
abstrak.append(run("—", rpr_dasar=r0))
for r in runs(K.ABSTRAK, rpr_dasar=r0):
    abstrak.append(r)
r0 = kata_kunci.find(".//" + qn("w:r")).find(qn("w:rPr"))
for c in list(kata_kunci):
    if c.tag != qn("w:pPr"):
        kata_kunci.remove(c)
kata_kunci.append(run("Kata kunci", i=True, rpr_dasar=r0))
kata_kunci.append(run("—" + K.KATA_KUNCI, rpr_dasar=r0))

# ---------------------------------------------------------------- hapus isi contoh, sisipkan isi baru
jangkar = next(el for el in anak[mulai:] if el.find(".//" + qn("w:sectPr")) is not None)
for el in anak[mulai:anak.index(jangkar)]:
    body.remove(el)

if getattr(K, "AI_ABSTRAK", None):
    kata_kunci.addnext(catatan_ai(K.AI_ABSTRAK))

blok = []
for jenis, data in K.ISI:
    if jenis == "h1":
        blok.append(para("Heading1", data))
    elif jenis == "h2":
        blok.append(para("Heading2", data))
    elif jenis == "h5":
        blok.append(para("Heading5", data))
        if blok[-1].find(qn("w:pPr")).find(qn("w:keepNext")) is None:  # judul tidak terpisah dari isinya
            blok[-1].find(qn("w:pPr")).find(qn("w:pStyle")).addnext(OxmlElement("w:keepNext"))
    elif jenis == "p":
        blok.append(para("BodyText", data))
    elif jenis == "bullet":
        blok.append(para("bulletlist", data))
    elif jenis == "eq":
        blok.append(persamaan(data))
    elif jenis == "tabel":
        blok += tabel(data)
    elif jenis == "gambar":
        blok += gambar(data)
    elif jenis == "kode":
        blok += kode(data)
    elif jenis == "ai":
        blok.append(catatan_ai(data))
    else:
        raise ValueError(jenis)

# referensi dalam urutan sitasi pertama
blok.append(para("Heading5", "Referensi"))
_ppr = blok[-1].find(qn("w:pPr"))
if _ppr.find(qn("w:keepNext")) is None:
    _ppr.find(qn("w:pStyle")).addnext(OxmlElement("w:keepNext"))
belum = [k for k in K.REF if k not in urutan_ref]
assert not belum, f"referensi tidak dikutip: {belum}"
for k in urutan_ref:
    blok.append(para("references", K.REF[k]))

for el in blok:
    jangkar.addprevious(el)

# paragraf kosong di section terakhir diperkecil agar tidak memicu halaman kosong
for el in list(jangkar.itersiblings()):
    if el.tag == qn("w:p") and not SUDAH_JADI:
        ppr = el.find(qn("w:pPr"))
        for lama in ppr.findall(qn("w:rPr")):
            ppr.remove(lama)
        sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "0"); sp.set(qn("w:after"), "0"); sp.set(qn("w:line"), "20"); sp.set(qn("w:lineRule"), "exact")
        ppr.append(sp)
        rpr = OxmlElement("w:rPr"); sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "2"); rpr.append(sz); ppr.append(rpr)

# margin atas 54 pt seperti bagian isi templat IEEE A4, sama di semua bagian supaya Word dan PDF konsisten
for sp in body.iter(qn("w:sectPr")):
    sp.find(qn("w:pgMar")).set(qn("w:top"), "1080")

# metadata berkas: buang isian bawaan templat (judul contoh, penulis IEEE), lalu isi dengan data paper
_pkg = d.part.package
for _rid, _rel in list(_pkg.rels.items()):
    if _rel.reltype.endswith("/core-properties"):
        _pkg.rels.pop(_rid)
cp_ = d.core_properties
cp_.title = K.JUDUL
cp_.author = cp_.last_modified_by = "Monica Cania; Aliyah Zahratul Salsa Dira"
cp_.subject = "Proyek Akhir Sistem Paralel, Topik A, Kelompok 10"
cp_.keywords = K.KATA_KUNCI
cp_.comments = ""

d.save(OUT)

# ---------------------------------------------------------------- pasca-proses: label Indonesia, footer kosong
tmp = OUT + ".tmp"
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == "word/numbering.xml":
            s = data.decode("utf-8")
            s = s.replace('w:val="Fig. %1."', 'w:val="Gambar %1."').replace('w:val="TABLE %1. "', 'w:val="TABEL %1. "')
            # jarak setelah nomor gambar/tabel: satu spasi, bukan tab (supaya sama untuk nomor 1-9 dan 10 ke atas)
            def _suff(m):
                lvl = re.sub(r'<w:suff [^>]*/>', "", m.group(0))
                return lvl.replace("<w:lvlText", '<w:suff w:val="space"/><w:lvlText', 1)
            s = re.sub(r'<w:lvl [^>]*>(?:(?!</w:lvl>).)*?w:val="(?:Gambar|TABEL) %1\.[^"]*"(?:(?!</w:lvl>).)*</w:lvl>', _suff, s, flags=re.S)
            data = s.encode("utf-8")
        if item.filename.startswith("word/footer"):
            s = data.decode("utf-8")
            s = re.sub(r"(<w:t(?: [^>]*)?>)[^<]*(</w:t>)", r"\1\2", s)
            data = s.encode("utf-8")
        zout.writestr(item, data)
Path(tmp).replace(OUT)
print("referensi:", len(urutan_ref), "| persamaan:", n_eq[0], "->", OUT)
