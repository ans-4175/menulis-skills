#!/usr/bin/env python3
"""Hitung yang berulang di satu kumpulan tulisan satu penulis. Hanya mencacah; tidak menilai bagus atau buruk.

    python3 cek_kumpulan.py kumpulan.md            satu berkas, tiap puisi diawali "# Judul"
    python3 cek_kumpulan.py folder/                satu tulisan per berkas .md atau .txt
    python3 cek_kumpulan.py folder/ --jenis esai   prosa: per kalimat, bukan per larik
    python3 cek_kumpulan.py kumpulan.md --kata batu,kompas,garam    sudah dipakai di mana saja?
    python3 cek_kumpulan.py kumpulan.md --puisi "judul"             satu puisi terhadap sisanya
    python3 cek_kumpulan.py kumpulan.md --peta peta.csv             cacah peta yang diisi pembaca, satu baris per puisi
    --json hasil.json menyimpan semuanya
"""
import argparse
import csv
import glob
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

KATA_TUGAS = set("""
ada adalah agar akan aku anda antara apa apakah atas atau bagai bagaimana bagi bahkan bahwa bawah begitu begini belakang
beberapa belum berapa biar bisa boleh buat bukan cuma cukup dalam dan dapat dari dekat demi dengan depan di dia diri dulu
engkau entah hanya harus hingga ia ialah ini itu iya jadi jangan jika juga justru kalau kami kamu kan kapan karena kau
ke kenapa kepada ketika kita lagi lah lain lalu lebih luar maka mana masih mau melainkan memang mengapa menjadi mereka
meski mungkin nanti namun oleh o oh pada paling para pernah per pun saat saja saling sama sambil sampai sang satu saya
sebab sebagai sebelah sebelum sebuah sebutir sedang sedangkan segala sehabis sejak sekali sekadar sekitar selalu seluruh
semua sementara semoga seorang seperti serta serupa sesuatu sesudah setelah seolah seakan setiap sekian si siapa sini situ sana
suatu sudah supaya tak tanpa tapi telah tentang tentu terhadap terlalu tetap tetapi tiap tidak tiba untuk yang dua tiga
dimana seberapa adanya sebagian bagian
""".split())
PENUTUR = {
    "aku": r"\b(aku|saya|gue|gua)\b",
    "kau": r"\b(kau|kamu|engkau|lo)\b",
    "kita/kami": r"\b(kita|kami)\b",
    "kutipan": r"[“”\"]",
}
PEMBANDING = r"\b(seperti|bagai|bagaikan|ibarat|laksana|serupa|umpama|bak|seolah|seakan|seolah-olah|seakan-akan)\b"
SANGKAL = r"\b(tidak|tak|tanpa|bukan|belum|jangan|nir\w+)\b"
# Kata yang menurut Joko Pinurbo terlalu sering muncul di puisi Indonesia. Bukan daftar larangan.
DIKSI_RAMAI = ["hujan", "senja", "malam", "sepi", "bulan"]


def baca(path):
    path = os.path.expanduser(path)
    if os.path.isdir(path):
        berkas = sorted(glob.glob(f"{path}/**/*.md", recursive=True) + glob.glob(f"{path}/**/*.txt", recursive=True))
        puisi = []
        for f in berkas:
            mentah = open(f, encoding="utf-8").read()
            depan = re.match(r"\A---\n(.*?)\n---\n", mentah, re.S)
            t = mentah[depan.end():] if depan else mentah
            j = re.search(r'(?m)^title:\s*"?(.+?)"?\s*$', depan.group(1)) if depan else None
            m = re.match(r"\s*#\s+(.+)\n", t)
            judul = m.group(1) if m else j.group(1) if j else os.path.splitext(os.path.basename(f))[0]
            puisi.append((judul.strip(), t[m.end():] if m else t))
        return puisi
    t = re.sub(r"\A---\n.*?\n---\n", "", open(path, encoding="utf-8").read(), flags=re.S)
    bagian = re.split(r"(?m)^#\s+(.+)$", t)
    return [(bagian[i].strip(), bagian[i + 1]) for i in range(1, len(bagian) - 1, 2)]


def larik(teks):
    """Larik berisi kata. Nomor bagian (i, ii, 1.) dan baris persembahan (—buat ...) tidak dihitung."""
    ls = [re.sub(r"[*_>]", "", b).strip() for b in teks.split("\n") if re.search(r"\w", b)]
    return [l for l in ls if not re.fullmatch(r"[ivx]+\.?|\d+\.?", l, re.I) and not re.match(r"[—–-]+\s*(buat|untuk|kepada|bagi)\b", l, re.I)]


def ujung(l, akhir):
    """Puisi berbentuk paragraf: pakai kalimat pertama atau terakhir, bukan seluruh paragraf."""
    if len(l.split()) <= 15:
        return l
    k = [x for x in re.split(r"(?<=[.?!…])\s+", l) if re.search(r"\w", x)]
    return k[-1] if akhir else k[0]


def kata(teks):
    return re.findall(r"[a-zà-ÿ]+(?:-[a-zà-ÿ]+)*", teks.lower())


def dasar(w, kosakata):
    """Bentuk dasar kasar: kata ulang jadi satu, klitik dilepas hanya bila sisanya ada di kumpulan."""
    bagian = w.split("-")
    if len(bagian) == 2 and (bagian[0] == bagian[1] or bagian[1].startswith(bagian[0])):
        w = bagian[0]
    n = len(w) // 2
    if len(w) >= 6 and len(w) % 2 == 0 and w[:n] == w[n:]:
        w = w[:n]
    for akhir in ("nya", "ku", "mu", "kah", "lah"):
        if w.endswith(akhir) and len(w) - len(akhir) >= 3 and w[:-len(akhir)] in kosakata:
            return w[:-len(akhir)]
    return w


def hitung(puisi):
    kosakata = {w for _, t in puisi for w in kata(t)}
    di_puisi, cacah = defaultdict(list), Counter()
    frasa = defaultdict(set)
    data = []
    for judul, teks in puisi:
        ls = larik(teks)
        isi = [dasar(w, kosakata) for w in kata(teks)]
        c = Counter(w for w in isi if w not in KATA_TUGAS and len(w) > 2)
        for w, n in c.items():
            di_puisi[w].append(judul)
            cacah[w] += n
        for l in ls:
            ws = kata(l)
            for n in (2, 3, 4):
                for i in range(len(ws) - n + 1):
                    g = ws[i:i + n]
                    if sum(x not in KATA_TUGAS for x in g) >= (1 if n > 2 else 2):
                        frasa[" ".join(g)].add(judul)
        awal = Counter(" ".join(kata(l)[:2]) for l in ls if len(kata(l)) >= 2)
        data.append({
            "judul": judul, "larik": len(ls), "kata": len(kata(teks)),
            "kata_per_larik": round(len(kata(teks)) / max(len(ls), 1), 1),
            "pembuka": ujung(ls[0], False) if ls else "", "penutup": ujung(ls[-1], True) if ls else "",
            "penutup_kata": len(kata(ujung(ls[-1], True))) if ls else 0,
            "pembanding": [l for l in ls if re.search(PEMBANDING, l.lower())],
            "penutur": [k for k, p in PENUTUR.items() if re.search(p, teks.lower())],
            "sangkal": len(re.findall(SANGKAL, teks.lower())),
            "tanya": teks.count("?"), "seruan_o": len(re.findall(r"(?mi)^\W*o+h?,", teks)),
            "larik_berawalan_sama": {k: v for k, v in awal.items() if v >= 3},
            "larik_diulang": {k: v for k, v in Counter(l.lower() for l in ls).items() if v >= 2},
        })
    return data, di_puisi, cacah, frasa


def ringkas_frasa(frasa, minimal=2):
    """Buang potongan frasa yang seluruhnya tercakup frasa lebih panjang di tulisan yang sama."""
    f = {k: v for k, v in frasa.items() if len(v) >= minimal}
    return {k: v for k, v in f.items() if not any(k != o and f" {k} " in f" {o} " and f[o] == v for o in f)}


def kalimat(teks):
    """Kalimat prosa. Baris yang terpotong lebar halaman disambung; paragraf dipisah baris kosong."""
    ks = []
    for p in re.split(r"\n\s*\n", teks):
        p = re.sub(r"\s+", " ", re.sub(r"[*_>#]", "", p)).strip()
        ks += [k.strip() for k in re.split(r"(?<=[.?!…])[\"”’')]*\s+", p) if re.search(r"\w", k)]
    return ks


def potong(t, n=170):
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"


def laporan_prosa(tulisan, batas_kata):
    N = len(tulisan)
    kosakata = {w for _, t in tulisan for w in kata(t)}
    di, cacah, awal, frasa = defaultdict(list), Counter(), defaultdict(list), defaultdict(set)
    data = []
    for judul, teks in tulisan:
        ks, ws = kalimat(teks), kata(teks)
        for w, n in Counter(dasar(w, kosakata) for w in ws).items():
            if w not in KATA_TUGAS and len(w) > 2:
                di[w].append(judul)
                cacah[w] += n
        for k in ks:
            w = kata(k)
            if len(w) >= 3:
                awal[" ".join(w[:2])].append(judul)
            for n in (3, 4, 5):
                for i in range(len(w) - n + 1):
                    if any(x not in KATA_TUGAS for x in w[i:i + n]):
                        frasa[" ".join(w[i:i + n])].add(judul)
        per = 1000 / max(len(ws), 1)
        data.append({"judul": judul, "kata": len(ws), "kalimat": len(ks),
                     "paragraf": len([p for p in re.split(r"\n\s*\n", teks) if re.search(r"\w", p)]),
                     "tanya": round(sum(k.endswith("?") for k in ks) * per, 1),
                     "penutur": [k for k, p in PENUTUR.items() if re.search(p, teks.lower())],
                     "pembuka": ks[:1], "penutup": ks[-2:]})
    print(f"{N} tulisan, {sum(d['kata'] for d in data)} kata. Median {statistics.median(d['kata'] for d in data):g} kata, {statistics.median(d['paragraf'] for d in data):g} paragraf.")
    print("Angka di bawah hanya cacah. Berulang bisa berarti ciri, bisa berarti monoton; penulis yang memutuskan.\n")
    batas = batas_kata or max(3, round(N * 0.4))
    urut = sorted(di.items(), key=lambda kv: (-len(kv[1]), -cacah[kv[0]]))
    print(f"KATA ISI di {batas} tulisan atau lebih (paling banyak 40)")
    print("  " + ", ".join(f"{w} {len(j)}" for w, j in [x for x in urut if len(x[1]) >= batas][:40]))
    print("\nFRASA yang sama di tiga tulisan atau lebih, atau empat kata ke atas di dua tulisan (paling banyak 40)")
    sama = {f: j for f, j in ringkas_frasa(frasa).items()
            if len(j) >= 3 or sum(x not in KATA_TUGAS for x in f.split()) >= 2 and len(f.split()) >= 4}
    for f, j in sorted(sama.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:40]:
        print(f"  {f!r} {len(j)}: {'; '.join(sorted(j))}")
    print("\nAWAL KALIMAT yang sama di empat tulisan atau lebih (paling banyak 20)")
    for w, j in sorted(awal.items(), key=lambda kv: -len(set(kv[1])))[:20]:
        if len(set(j)) >= 4:
            print(f"  {w!r}: {len(set(j))} tulisan, {len(j)}x")
    print("\nPEMBUKA DAN PENUTUP")
    for d in data:
        print(f"  {d['judul']} ({d['kata']} kata, {d['paragraf']} paragraf, tanya {d['tanya']} per 1.000 kata)")
        print(f"      buka : {potong(' '.join(d['pembuka']))}\n      tutup: {potong(' '.join(d['penutup']), 240)}")
    print("\nSIAPA YANG DISEBUT")
    for k in PENUTUR:
        j = [d["judul"] for d in data if k in d["penutur"]]
        print(f"  {k:10s} {len(j):2d} dari {N}")
    return data


def cacah_peta(path, judul):
    """Peta diisi pembaca: kolom pertama judul, kolom lain satu nilai per puisi. Di sini hanya dicacah."""
    with open(os.path.expanduser(path), encoding="utf-8") as fh:
        baris = list(csv.DictReader(fh))
    kolom = list(baris[0]) if baris else []
    ada = [b[kolom[0]].strip() for b in baris] if kolom else []
    masalah = [f"belum dipetakan: {j}" for j in judul if j not in ada]
    masalah += [f"judul tidak ada di kumpulan: {j}" for j in ada if j not in judul]
    masalah += [f"judul dobel: {j}" for j, n in Counter(ada).items() if n > 1]
    masalah += [f"kosong: {b[kolom[0]]} / {k}" for b in baris for k in kolom[1:] if not (b[k] or "").strip()]
    if masalah or not kolom:
        sys.exit("peta belum lengkap\n  " + "\n  ".join(masalah or ["berkas kosong"]))
    print(f"PETA {len(baris)} tulisan. Nilainya hasil pembacaan, bukan hitungan kata; penulis boleh mengoreksi.")
    for k in kolom[1:]:
        isi = defaultdict(list)
        for b in baris:
            isi[b[k].strip().lower()].append(b[kolom[0]].strip())
        print(f"\n{k.upper()}")
        for v, j in sorted(isi.items(), key=lambda kv: -len(kv[1])):
            print(f"  {v:28s} {len(j):2d} dari {len(baris)}   {'; '.join(j)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sumber")
    ap.add_argument("--jenis", choices=["puisi", "esai"], default="puisi")
    ap.add_argument("--kata", help="daftar kata dipisah koma")
    ap.add_argument("--puisi", help="judul (atau potongannya) yang dibandingkan dengan sisanya")
    ap.add_argument("--peta", help="CSV: judul, lalu satu kolom per sisi yang dipetakan")
    ap.add_argument("--min", type=int, help="minimal jumlah tulisan yang memuat (bawaan: puisi 15 persen, esai 40 persen, paling sedikit 3)")
    ap.add_argument("--json")
    a = ap.parse_args()

    puisi = baca(a.sumber)
    if not puisi:
        sys.exit('tidak ada tulisan terbaca; satu berkas harus memakai "# Judul" di awal tiap tulisan')
    if a.peta:
        cacah_peta(a.peta, [j for j, _ in puisi])
        return
    if a.jenis == "esai" and not (a.kata or a.puisi):
        data = laporan_prosa(puisi, a.min)
        if a.json:
            with open(os.path.expanduser(a.json), "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=1)
        return
    data, di_puisi, cacah, frasa = hitung(puisi)
    N = len(puisi)
    batas = a.min or max(3, round(N * 0.15))

    if a.kata:
        kosakata = {w for _, t in puisi for w in kata(t)}
        for w in [x.strip().lower() for x in a.kata.split(",") if x.strip()]:
            d = dasar(w, kosakata)
            j = di_puisi.get(d, [])
            mirip = sorted(k for k in di_puisi if d in k and k != d)[:8] if len(d) > 3 else []
            print(f"{w}: {'belum dipakai' if not j else f'{len(j)} tulisan: ' + '; '.join(j)}" + (f"  (bentuk lain: {', '.join(mirip)})" if mirip else ""))
        return

    if a.puisi:
        cocok = [d for d in data if a.puisi.lower() in d["judul"].lower()]
        if len(cocok) != 1:
            sys.exit(f"{len(cocok)} judul cocok dengan {a.puisi!r}")
        d = cocok[0]
        print(f"{d['judul']}: {d['larik']} larik, {d['kata']} kata\n\nKata isi yang juga ada di puisi lain:")
        for w, j in sorted(di_puisi.items(), key=lambda kv: -len(kv[1])):
            if d["judul"] in j and len(j) >= 2:
                print(f"  {w:16s} {len(j) - 1} puisi lain: {'; '.join(x for x in j if x != d['judul'])}")
        print("\nFrasa yang juga ada di puisi lain:")
        sama = [(f, j) for f, j in sorted(ringkas_frasa(frasa).items()) if d["judul"] in j]
        for f, j in sama:
            print(f"  {f!r}: {'; '.join(sorted(j - {d['judul']}))}")
        if not sama:
            print("  tidak ada")
        return

    print(f"{N} puisi, {sum(d['kata'] for d in data)} kata. Median {statistics.median(d['larik'] for d in data):g} larik per puisi.")
    print("Alat ini tidak tahu arti kata: 'kata nenek' (ucapan) dan 'kata-kata' terhitung sama. Periksa lariknya sebelum menyimpulkan.")
    print("Angka di bawah hanya cacah. Berulang bisa berarti motif, bisa berarti monoton; penulis yang memutuskan.\n")
    print(f"KATA ISI di {batas} puisi atau lebih")
    for w, j in sorted(di_puisi.items(), key=lambda kv: (-len(kv[1]), -cacah[kv[0]])):
        if len(j) >= batas:
            print(f"  {w:16s} {len(j):2d} puisi, {cacah[w]:3d}x   {'; '.join(j)}")
    print("\nFRASA yang sama di dua puisi atau lebih")
    for f, j in sorted(ringkas_frasa(frasa).items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print(f"  {f!r}: {'; '.join(sorted(j))}")
    print("\nSIAPA YANG DISEBUT")
    for k in PENUTUR:
        j = [d["judul"] for d in data if k in d["penutur"]]
        print(f"  {k:10s} {len(j):2d} dari {N}: {'; '.join(j)}")
    print("\nPEMBUKA DAN PENUTUP")
    for d in data:
        print(f"  {d['judul']}\n      buka : {d['pembuka']}\n      tutup: {d['penutup']}")
    pendek = [d["judul"] for d in data if d["penutup_kata"] <= 2]
    tanya = [d["judul"] for d in data if d["penutup"].endswith("?")]
    print(f"\n  Larik terakhir satu atau dua kata: {len(pendek)} dari {N}: {'; '.join(pendek)}")
    print(f"  Larik terakhir berupa pertanyaan: {len(tanya)} dari {N}: {'; '.join(tanya)}")
    print("\nPERBANDINGAN (seperti, bagai, serupa, seolah)")
    p = [(d["judul"], l) for d in data for l in d["pembanding"]]
    print(f"  {len(p)} larik di {len({j for j, _ in p})} puisi")
    for j, l in p:
        print(f"  {j}: {l}")
    print("\nPENYANGKALAN (tidak, tak, tanpa, bukan)")
    for d in sorted(data, key=lambda d: -d["sangkal"] / max(d["kata"], 1))[:8]:
        if d["sangkal"]:
            print(f"  {d['judul']}: {d['sangkal']}x dalam {d['kata']} kata")
    print(f"  Dipakai di {sum(d['sangkal'] > 0 for d in data)} dari {N} puisi")
    print("\nPENGULANGAN DI DALAM PUISI")
    for d in data:
        x = [f"{k!r} {v}x" for k, v in {**d["larik_berawalan_sama"], **d["larik_diulang"]}.items()]
        if x:
            print(f"  {d['judul']}: {', '.join(x)}")
    print("\nSERUAN 'o,':", "; ".join(f"{d['judul']} {d['seruan_o']}x" for d in data if d["seruan_o"]) or "tidak ada")
    print("\nDIKSI RAMAI (sering dipakai penyair Indonesia; bukan larangan)")
    for w in DIKSI_RAMAI:
        print(f"  {w:8s} {len(di_puisi.get(w, []))} puisi: {'; '.join(di_puisi.get(w, [])) or '-'}")
    if a.json:
        with open(os.path.expanduser(a.json), "w", encoding="utf-8") as fh:
            json.dump({"puisi": data, "kata": {w: j for w, j in di_puisi.items() if len(j) >= 2},
                       "frasa": {f: sorted(j) for f, j in ringkas_frasa(frasa).items()}}, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
