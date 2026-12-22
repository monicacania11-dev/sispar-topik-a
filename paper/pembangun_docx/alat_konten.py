"""Muat konten.py sebagai data, ubah, lalu tulis ulang dengan format yang sama."""
from pprint import pformat
import importlib, konten as K

def muat():
    importlib.reload(K); return K

def tulis(path="konten.py"):
    out = ['# -*- coding: utf-8 -*-', '"""Isi paper (teks final). Markup: **tebal**, *miring*, `kode`, _{sub}, ^{sup}, [@KUNCI]."""', '']
    for nama in ("JUDUL", "ABSTRAK", "KATA_KUNCI", "REF", "W", "TABEL", "GAMBAR", "ISI", "KODE"):
        out += [f"{nama} = {pformat(getattr(K, nama), width=200, sort_dicts=False)}", '']
    open(path, 'w', encoding='utf-8').write('\n'.join(out))

def ganti_paragraf(awal, lama, baru):
    hit = [i for i, (j, t) in enumerate(K.ISI) if isinstance(t, str) and t.startswith(awal)]
    assert len(hit) == 1, (awal, hit)
    j, t = K.ISI[hit[0]]
    assert t.count(lama) == 1, (lama, t.count(lama))
    K.ISI[hit[0]] = (j, t.replace(lama, baru))
