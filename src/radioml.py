"""Pemuatan DeepSig RadioML 2016.10A dan perangkaian frame menjadi aliran I/Q.

Sumber data: T. J. O'Shea and N. West, "Radio Machine Learning Dataset
Generation with GNU Radio," Proc. 6th GNU Radio Conference, 2016.
Lisensi dataset: CC BY-NC-SA 4.0 (lihat halaman dataset DeepSig).

Berkas RML2016.10a_dict.pkl adalah pickle. Pickle dapat menjalankan kode saat
dibuka, sehingga berkas HANYA dibuka setelah SHA-256-nya diperiksa: dibandingkan dengan manifest dosen bila
hash-nya tercatat di sana, atau dihitung dan dicatat di rml_stream_info.json.
Unduh berkas hanya dari situs resmi DeepSig.

Frame RadioML adalah potongan pendek (128 sampel) dari banyak modulasi dan
SNR. Untuk benchmark korelasi, frame dirangkai menjadi satu aliran kontinu.
Rangkaian ini BUKAN sinyal radio kontinu yang nyata; di paper tulis
"rangkaian frame RadioML 2016.10A untuk keperluan benchmark".
"""

import hashlib
import json
import pickle
from pathlib import Path

import numpy as np

NAMA_PKL = "RML2016.10a_dict.pkl"
NAMA_STREAM = "rml_stream_10M_complex64.npy"
NAMA_INFO = "rml_stream_info.json"
N_STREAM = 10_000_000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def muat_rml_terverifikasi(data_dir: Path) -> dict:
    """Buka pickle RadioML setelah identitas berkasnya diperiksa.

    Bila manifest dosen memuat hash RML2016.10a_dict.pkl (external_files), hash
    berkas WAJIB sama dengannya. Bila tidak (paket dosen tidak dibekukan ulang
    dengan --radioml), SHA-256 berkas dihitung, ditampilkan, dan dicatat di
    rml_stream_info.json, supaya berkas yang dipakai dapat diperiksa ulang.
    Dalam kedua kasus, unduh berkas HANYA dari situs resmi DeepSig.

    Catatan: `freeze --force` milik skrip dosen menghapus dan membangun ulang
    seluruh folder topik_a, termasuk berkas RadioML di dalamnya, sehingga
    sengaja tidak dipakai di sini.
    """
    data_dir = Path(data_dir)
    p = data_dir / NAMA_PKL
    if not p.is_file():
        raise SystemExit(f"[GAGAL] {p} tidak ditemukan. Letakkan RML2016.10a_dict.pkl di folder itu.")
    digest = sha256_file(p)
    mf_p = data_dir / "dataset_manifest.json"
    info = {}
    if mf_p.is_file():
        info = json.loads(mf_p.read_text(encoding="utf-8")).get("external_files", {}).get(NAMA_PKL, {})
    if info:
        if digest != info["sha256"]:
            raise SystemExit(f"[GAGAL] SHA-256 {NAMA_PKL} tidak cocok dengan manifest. Berkas TIDAK dibuka.")
        print(f"[OK] SHA-256 {NAMA_PKL} cocok dengan manifest dosen.")
    else:
        print(f"[INFO] {NAMA_PKL} tidak tercatat di manifest dosen; SHA-256 berkas: {digest}")
        print(f"       ({p.stat().st_size:,} byte). Nilai ini dicatat di {NAMA_INFO}.")
    with open(p, "rb") as f:
        rml = pickle.load(f, encoding="latin1")
    if not isinstance(rml, dict) or not all(isinstance(k, tuple) and len(k) == 2 for k in rml):
        raise SystemExit("[GAGAL] Struktur RadioML tidak dikenali (kunci harus (modulasi, SNR)).")
    return rml


def rangkai(rml: dict) -> tuple[np.ndarray, list]:
    """Rangkai semua frame menjadi aliran complex64 yang deterministik.

    Kunci (modulasi, SNR) diurutkan, lalu frame disisipkan bergiliran:
    frame ke-0 dari setiap kunci, frame ke-1 dari setiap kunci, dan seterusnya.
    Dengan begitu setiap potongan awal stream[:N] memuat campuran semua
    modulasi dan SNR, bukan hanya satu kelas.
    """
    kunci = sorted(rml.keys(), key=lambda k: (str(k[0]), int(k[1])))
    bentuk = {rml[k].shape for k in kunci}
    if len(bentuk) != 1:
        raise ValueError(f"Jumlah frame per kunci tidak seragam: {bentuk}")
    X = np.stack([np.asarray(rml[k], dtype=np.float32) for k in kunci])   # (K, F, 2, 128)
    if X.shape[2:] != (2, 128):
        raise ValueError(f"Dimensi frame bukan (2, 128): {X.shape[2:]}")
    X = X.transpose(1, 0, 2, 3)                                            # (F, K, 2, 128)
    iq = (X[:, :, 0, :] + 1j * X[:, :, 1, :]).astype(np.complex64)        # (F, K, 128)
    return np.ascontiguousarray(iq.reshape(-1)), kunci


def siapkan_stream(data_dir: Path, n: int = N_STREAM) -> dict:
    """Bangun verified/topik_a/rml_stream_10M_complex64.npy + info JSON (sekali saja)."""
    data_dir = Path(data_dir)
    rml = muat_rml_terverifikasi(data_dir)
    s, kunci = rangkai(rml)
    if s.shape[0] < n:
        raise ValueError(f"Rangkaian hanya {s.shape[0]} sampel, kurang dari {n}")
    s = np.ascontiguousarray(s[:n])
    out = data_dir / NAMA_STREAM
    np.save(out, s)
    info = {
        "sumber": NAMA_PKL,
        "sha256_pkl": sha256_file(data_dir / NAMA_PKL),
        "bytes_pkl": (data_dir / NAMA_PKL).stat().st_size,
        "jumlah_kunci": len(kunci),
        "modulasi": sorted({str(k[0]) for k in kunci}),
        "snr_db": sorted({int(k[1]) for k in kunci}),
        "frame_per_kunci": int(rml[kunci[0]].shape[0]),
        "urutan": "kunci (modulasi, SNR) diurutkan; frame disisipkan bergiliran antar kunci",
        "n_sampel": int(n),
        "dtype": "complex64",
        "sha256_stream": sha256_file(out),
        "catatan": "Rangkaian frame RadioML 2016.10A untuk keperluan benchmark, bukan sinyal kontinu nyata.",
    }
    (data_dir / NAMA_INFO).write_text(json.dumps(info, indent=2), encoding="utf-8")
    return info


def load_stream_rml(n: int, data_dir: Path) -> np.ndarray:
    """Potongan awal stream[:n] sebagai salinan kontigu di RAM."""
    p = Path(data_dir) / NAMA_STREAM
    arr = np.load(p, mmap_mode="r")
    if arr.dtype != np.complex64:
        raise TypeError(f"dtype harus complex64, bukan {arr.dtype}")
    if n > arr.shape[0]:
        raise ValueError(f"Diminta {n} sampel, stream hanya {arr.shape[0]}")
    return np.ascontiguousarray(arr[:n])
