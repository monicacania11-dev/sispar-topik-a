"""Uji matched filter (korelasi) pada rangkaian frame RadioML 2016.10A, CPU laptop.

PENTING: file ini mengunci thread BLAS/OpenMP SEBELUM numpy diimpor, sama
seperti bench/bench_cpu.py. Jangan memindahkan baris import.

Langkah:
  1. Letakkan RML2016.10a_dict.pkl (dari situs resmi DeepSig) di verified/topik_a/.
     JANGAN menjalankan `freeze --force`: perintah itu menghapus seluruh folder topik_a.
  2. Jalankan:
       python bench/bench_radioml.py
     Sekali jalan pertama, skrip membangun verified/topik_a/rml_stream_10M_complex64.npy
     (dipakai juga oleh notebook Colab) beserta rml_stream_info.json.

Hasil: results/radioml/cpu_radioml_<waktu>.csv, dengan skema kolom yang sama
seperti results/raw/. Sengaja TIDAK ditulis ke results/raw/ supaya grafik dan
tabel utama paper (data sintetis) tidak tercampur dengan data RadioML.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# ---- penguncian thread HARUS mendahului import numpy -------------------------
from src.env_lock import cap_numba_threads, lock_threads, verify_locked   # noqa: E402
lock_threads(1)
import os as _os                                                  # noqa: E402
LABEL_KUNCI = (f"BLAS=1; OMP_NUM_THREADS="
               f"{_os.environ.get('OMP_NUM_THREADS', 'tidak diset')}")
cap_numba_threads(max(int(v) for v in
                      (sys.argv[sys.argv.index("--p") + 1].split(",")
                       if "--p" in sys.argv else ["1", "2", "4", "8"])))
# -----------------------------------------------------------------------------

import argparse                                                 # noqa: E402
import json                                                     # noqa: E402

import numpy as np                                              # noqa: E402

from bench import harness                                       # noqa: E402
from bench.harness import PencatatCSV, info_lingkungan, ukur     # noqa: E402
from src import correctness as cc                                # noqa: E402
from src import radioml, signals                                 # noqa: E402
from src.kernels_seq import korelasi_direct, korelasi_fft        # noqa: E402

UKURAN_DEFAULT = [10_000, 100_000, 1_000_000, 10_000_000]
P_DEFAULT = [1, 2, 4, 8]


def ringkas(waktu):
    a = np.asarray(waktu, dtype=np.float64)
    return f"median {np.median(a):.4f}s  mean {a.mean():.4f}s  std {a.std(ddof=1):.4f}s"


def main():
    ap = argparse.ArgumentParser(description="Uji korelasi RadioML 2016.10A (CPU)")
    ap.add_argument("--runs", type=int, default=5, help="minimal 5 (TOR)")
    ap.add_argument("--sizes", type=lambda s: [int(x) for x in s.split(",")], default=UKURAN_DEFAULT)
    ap.add_argument("--p", type=lambda s: [int(x) for x in s.split(",")], default=P_DEFAULT)
    ap.add_argument("--data-dir", type=Path, default=None)
    args = ap.parse_args()

    d = Path(args.data_dir) if args.data_dir else signals.default_data_dir()
    info_p = d / radioml.NAMA_INFO
    if not (d / radioml.NAMA_STREAM).is_file() or not info_p.is_file():
        print("Membangun rangkaian stream RadioML (sekali saja)...")
        info = radioml.siapkan_stream(d)
    else:
        info = json.loads(info_p.read_text(encoding="utf-8"))
        if radioml.sha256_file(d / radioml.NAMA_STREAM) != info["sha256_stream"]:
            sys.exit("[GAGAL] Stream RadioML berubah sejak dibangun. Hapus rml_stream_* lalu jalankan ulang.")
    print(f"Stream RadioML: {info['n_sampel']:,} sampel, {info['jumlah_kunci']} kunci "
          f"(modulasi x SNR), SHA-256 {info['sha256_stream'][:16]}...")

    env = info_lingkungan()
    print("\nVERIFIKASI PENGUNCIAN THREAD:")
    for x in verify_locked():
        print(f"  {x}")

    ds = signals.describe_dataset(args.data_dir)
    meta = {"data_seed": ds["seed"], "data_script_version": ds["script_version"],
            "template_seed": 20261221}
    sumber = f"RadioML 2016.10A dirangkai; stream sha256 {info['sha256_stream'][:16]}"

    from src.kernels_cpu import korelasi_cpu, warmup_korelasi_cpu
    h = signals.matched_filter_template()
    jit_s = warmup_korelasi_cpu(h, threads=1)
    print(f"Kompilasi JIT Numba (dicatat terpisah): {jit_s:.3f} s")

    harness.RAW_DIR = harness.REPO / "results" / "radioml"   # pisahkan dari data utama
    with PencatatCSV("cpu_radioml", env) as csv:
        for n in args.sizes:
            x = radioml.load_stream_rml(n, d)
            print(f"\n--- N = {n:,} ---")
            ref, warm, waktu = ukur(lambda: korelasi_direct(x, h), args.runs)
            print(f"  seq  direct O(N*M)   : {ringkas(waktu)}")
            for i, w in enumerate(waktu):
                csv.catat(run_id=i, kernel="corr_rml", impl="seq_direct", n=n, p=1, threads_numba="",
                          waktu_s=w, warmup_s=warm if i == 0 else "", rel_err=0.0,
                          lolos_kebenaran=True, ambang=cc.AMBANG, thread_lock=LABEL_KUNCI,
                          catatan=f"referensi kebenaran; {sumber}", **meta)

            hasil, warm, waktu = ukur(lambda: korelasi_fft(x, h), args.runs)
            r = cc.check(ref, hasil, label=f"rml corr_fft N={n}")
            print(f"  seq  fft O(N log N)  : {ringkas(waktu)}  rel_err {r['rel_err']:.2e} "
                  f"{'LOLOS' if r['lolos'] else 'GAGAL'}")
            for i, w in enumerate(waktu):
                csv.catat(run_id=i, kernel="corr_rml", impl="seq_fft", n=n, p=1, threads_numba="",
                          waktu_s=w, warmup_s=warm if i == 0 else "", rel_err=r["rel_err"],
                          lolos_kebenaran=r["lolos"], ambang=r["ambang"], thread_lock=LABEL_KUNCI,
                          catatan=sumber, **meta)

            for p in args.p:
                hasil, warm, waktu = ukur(lambda: korelasi_cpu(x, h, p), args.runs)
                r = cc.check(ref, hasil, label=f"rml corr N={n} p={p}")
                print(f"  cpu  numba prange p={p:<2}: {ringkas(waktu)}  rel_err {r['rel_err']:.2e} "
                      f"{'LOLOS' if r['lolos'] else 'GAGAL'}")
                for i, w in enumerate(waktu):
                    csv.catat(run_id=i, kernel="corr_rml", impl="cpu_numba", n=n, p=p, threads_numba=p,
                              waktu_s=w, warmup_s=(jit_s if (i == 0 and p == args.p[0] and n == args.sizes[0]) else ""),
                              rel_err=r["rel_err"], lolos_kebenaran=r["lolos"], ambang=r["ambang"],
                              thread_lock=LABEL_KUNCI, catatan=sumber, **meta)
            del x, ref


if __name__ == "__main__":
    main()
