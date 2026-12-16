#!/usr/bin/env python3
"""Measure one or more corpus folders with metrik.py (from humanizer-indonesia, MIT; upstream filename kept).

Usage:
    python3 scripts/measure_corpus.py --group "A-pre-AI=corpus/blogspot" \
        --group "M-medium=corpus/medium/ans4175" --out calibrasi/hasil-metrik.csv

Each --group is LABEL=FOLDER; LABEL is free text, FOLDER is scanned recursively for *.md.
Files under a folder named `_excluded` (or `_dikecualikan`) are skipped. YAML frontmatter is removed before measuring.
Output: one CSV row per file and a min/median/max summary per group (the raw material for a band).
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

COLUMNS = ["rerata", "sd", "pendek_pct", "panjang_pct", "koordinasi", "konektor",
           "verba_ringan", "merupakan_per_1000", "enum_seperti", "pemadat"]
SUMMARY = ["rerata", "sd", "pendek_pct", "panjang_pct", "konektor", "verba_ringan",
           "merupakan_per_1000", "enum_seperti", "pemadat"]
EXCLUDED_DIRS = ("_excluded", "_dikecualikan")


def strip_frontmatter(text):
    if text.startswith("---"):
        return re.sub(r"^---.*?---\s*", "", text, count=1, flags=re.S)
    return text


def measure_file(path, label):
    text = strip_frontmatter(open(path, encoding="utf-8").read())
    m = metrik.ukur(text)
    if not m:
        return None
    row = {"group": label, "file": path, "date": os.path.basename(path)[:10],
           "kata": m["kata"], "kalimat": m["kalimat"]}
    for k in COLUMNS:
        row[k] = round(m[k], 2)
    row.update({
        "adalah": m["adalah"], "merupakan": m["merupakan"], "dash": m["dash"],
        "triplet": len(m["triplet"]), "pendek_lepas": len(m["pendek_lepas"]),
        "sangkal": m["sangkal"], "dimana": m["dimana"], "yang_mana": m["yang_mana"],
        "frasa_kosong": m["frasa_kosong"],
        "note": "TOO SHORT TO MEASURE" if m["kalimat"] < 8 else "",
    })
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", action="append", required=True, help="LABEL=FOLDER (repeatable)")
    ap.add_argument("--min-words", type=int, default=150)
    ap.add_argument("--out", default="calibrasi/hasil-metrik.csv")
    a = ap.parse_args()

    rows = []
    for g in a.group:
        label, folder = g.split("=", 1)
        folder = os.path.expanduser(folder)
        files = sorted(glob.glob(f"{folder}/**/*.md", recursive=True))
        files = [f for f in files if not any(d in f for d in EXCLUDED_DIRS)]
        for f in files:
            r = measure_file(f, label)
            if r and r["kata"] >= a.min_words:
                rows.append(r)
    if not rows:
        sys.exit("no file is long enough to measure")
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"{'group':28s} {'n':>3s} {'kata':>6s}", end="")
    for k in SUMMARY:
        print(f" {k[:13]:>21s}", end="")
    print()
    for label in dict.fromkeys(r["group"] for r in rows):
        grp = [r for r in rows if r["group"] == label and not r["note"]]
        if not grp:
            continue
        kata = sum(r["kata"] for r in grp)
        print(f"{label:28s} {len(grp):3d} {kata:6d}", end="")
        for k in SUMMARY:
            v = [r[k] for r in grp]
            print(f" {min(v):5.1f}/{statistics.median(v):5.1f}/{max(v):5.1f}", end="")
        print()
        print(f"{'':28s} {'':3s} {'':6s}  adalah={sum(r['adalah'] for r in grp)}"
              f" merupakan={sum(r['merupakan'] for r in grp)}"
              f" dash={sum(r['dash'] for r in grp)}"
              f" triplet/1000={sum(r['triplet'] for r in grp) / kata * 1000:.2f}"
              f" pendek_lepas/1000={sum(r['pendek_lepas'] for r in grp) / kata * 1000:.1f}"
              f" sangkal={sum(r['sangkal'] for r in grp)}"
              f" dimana={sum(r['dimana'] for r in grp)}"
              f" yang_mana={sum(r['yang_mana'] for r in grp)}"
              f" frasa_kosong={sum(r['frasa_kosong'] for r in grp)}")
    short = [r["file"] for r in rows if r["note"]]
    if short:
        print("\ntoo short to measure:", ", ".join(os.path.basename(p) for p in short))
    print(f"\nCSV: {a.out}")


if __name__ == "__main__":
    main()
