#!/usr/bin/env python3
"""Ukur satu atau beberapa folder korpus dengan metrik.py (humanizer-indonesia, MIT).

Pakai:
    python3 scripts/ukur_korpus.py --kelompok "A-pra-AI=corpus/blogspot" \
        --kelompok "M-medium=corpus/medium/ans4175" --out calibrasi/hasil-metrik.csv

Setiap --kelompok LABEL=FOLDER; LABEL bebas, FOLDER dipindai rekursif untuk *.md.
Berkas di bawah folder `_dikecualikan` dilewati. Frontmatter YAML dibuang sebelum ukur.
Keluaran: CSV per berkas dan ringkasan min/median/maks per kelompok (rentang kasar).
"""
import argparse
import csv
import glob
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metrik  # noqa: E402

KOLOM = ["rerata", "sd", "pendek_pct", "panjang_pct", "koordinasi", "konektor",
         "verba_ringan", "merupakan_per_1000", "enum_seperti", "pemadat"]
RINGKAS = ["rerata", "sd", "pendek_pct", "panjang_pct", "konektor", "verba_ringan",
           "merupakan_per_1000", "enum_seperti", "pemadat"]


def tanpa_frontmatter(teks):
    if teks.startswith("---"):
        return re.sub(r"^---.*?---\s*", "", teks, count=1, flags=re.S)
    return teks


def ukur_file(path, label):
    teks = tanpa_frontmatter(open(path, encoding="utf-8").read())
    m = metrik.ukur(teks)
    if not m:
        return None
    b = {"kelompok": label, "file": path, "tanggal": os.path.basename(path)[:10],
         "kata": m["kata"], "kalimat": m["kalimat"]}
    for k in KOLOM:
        b[k] = round(m[k], 2)
    b.update({
        "adalah": m["adalah"], "merupakan": m["merupakan"], "dash": m["dash"],
        "triplet": len(m["triplet"]), "pendek_lepas": len(m["pendek_lepas"]),
        "sangkal": m["sangkal"], "dimana": m["dimana"], "yang_mana": m["yang_mana"],
        "frasa_kosong": m["frasa_kosong"],
        "catatan": "TERLALU PENDEK UNTUK DIUKUR" if m["kalimat"] < 8 else "",
    })
    return b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kelompok", action="append", required=True, help="LABEL=FOLDER")
    ap.add_argument("--min-kata", type=int, default=150)
    ap.add_argument("--out", default="calibrasi/hasil-metrik.csv")
    a = ap.parse_args()

    hasil = []
    for k in a.kelompok:
        label, folder = k.split("=", 1)
        folder = os.path.expanduser(folder)
        files = sorted(glob.glob(f"{folder}/**/*.md", recursive=True))
        files = [f for f in files if "_dikecualikan" not in f]
        for f in files:
            h = ukur_file(f, label)
            if h and h["kata"] >= a.min_kata:
                hasil.append(h)
    if not hasil:
        sys.exit("tidak ada berkas yang cukup panjang untuk diukur")
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(hasil[0].keys()))
        w.writeheader()
        w.writerows(hasil)

    print(f"{'kelompok':28s} {'n':>3s} {'kata':>6s}", end="")
    for k in RINGKAS:
        print(f" {k[:13]:>21s}", end="")
    print()
    for label in dict.fromkeys(h["kelompok"] for h in hasil):
        rows = [h for h in hasil if h["kelompok"] == label and not h["catatan"]]
        if not rows:
            continue
        kata = sum(r["kata"] for r in rows)
        print(f"{label:28s} {len(rows):3d} {kata:6d}", end="")
        for k in RINGKAS:
            v = [r[k] for r in rows]
            print(f" {min(v):5.1f}/{statistics.median(v):5.1f}/{max(v):5.1f}", end="")
        print()
        print(f"{'':28s} {'':3s} {'':6s}  adalah={sum(r['adalah'] for r in rows)}"
              f" merupakan={sum(r['merupakan'] for r in rows)}"
              f" dash={sum(r['dash'] for r in rows)}"
              f" triplet/1000={sum(r['triplet'] for r in rows) / kata * 1000:.2f}"
              f" pendek_lepas/1000={sum(r['pendek_lepas'] for r in rows) / kata * 1000:.1f}"
              f" sangkal={sum(r['sangkal'] for r in rows)}"
              f" dimana={sum(r['dimana'] for r in rows)}"
              f" yang_mana={sum(r['yang_mana'] for r in rows)}"
              f" frasa_kosong={sum(r['frasa_kosong'] for r in rows)}")
    pendek = [h["file"] for h in hasil if h["catatan"]]
    if pendek:
        print("\nterlalu pendek untuk diukur:", ", ".join(os.path.basename(p) for p in pendek))
    print(f"\nCSV: {a.out}")


if __name__ == "__main__":
    main()
