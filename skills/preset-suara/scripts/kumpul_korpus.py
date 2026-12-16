#!/usr/bin/env python3
"""Kumpulkan tulisan menjadi korpus preset: satu berkas Markdown per tulisan, dengan frontmatter.

Pakai:
  # dari feed Blogger (JSON), RSS, atau Atom (Blogspot, Medium, WordPress, dan sebagainya)
  python3 scripts/kumpul_korpus.py --feed "https://nama.blogspot.com/feeds/posts/default?alt=json&max-results=500" \
      --out ~/workspaces/preset-suara-corpus-nama/corpus/blogspot --author "Nama"

  # dari folder yang berisi .txt, .md, atau .html, satu berkas per tulisan
  python3 scripts/kumpul_korpus.py --folder ~/Downloads/tulisan-lama \
      --out ~/workspaces/preset-suara-corpus-nama/corpus/tulisan --author "Nama"

Tanggal diambil dari feed, sitemap, JSON-LD halaman, atau nama berkas yang diawali YYYY-MM-DD; kalau tidak ada, --published.
--bahasa id|en hanya menyimpan tulisan yang terdeteksi berbahasa itu (heuristic kata tugas); default any.
Frontmatter yang diisi: title, source, published, created, author, ai_assisted, keterangan_tier_usulan, words, tags.
Berkas yang sudah ada di tujuan tidak ditimpa, kecuali --overwrite.
"""
import argparse
import datetime
import email.utils
import time
import glob
import html
import json
import os
import re
import sys
import urllib.request
from xml.etree import ElementTree as ET

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def html2md(s):
    s = re.sub(r"(?is)<figure.*?</figure>", "", s)
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", "", s)
    s = re.sub(r"(?i)<br\s*/?>", "\n", s)
    s = re.sub(r"(?i)</(p|div|h\d|li|blockquote|tr)>", "\n\n", s)
    s = re.sub(r"(?i)<li[^>]*>", "- ", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t\u00a0]+", " ", s)
    return re.sub(r"\n{3,}", "\n\n", s).strip()


STOP = {
    "id": "yang dan di itu dengan untuk tidak ini pada dari dalam adalah akan ada atau karena juga bisa ke lebih sudah seperti bagi para",
    "en": "the and of to in is that it with for as was on be at by this from or an are not have has",
}


def deteksi_bahasa(teks):
    low = re.findall(r"[a-z]+", teks.lower())
    if not low:
        return "?"
    skor = {}
    for b, kata in STOP.items():
        s = set(kata.split())
        skor[b] = sum(1 for w in low if w in s)
    return max(skor, key=skor.get) if max(skor.values()) >= 5 else "?"


def slug(t):
    return "-".join(re.sub(r"[^A-Za-z0-9 ]+", "", t.lower()).split())[:60] or "tanpa-judul"


def tulis(out, title, date, url, body, a):
    words = len(body.split())
    if words < a.min_words:
        return None
    if a.bahasa != "any" and deteksi_bahasa(body) != a.bahasa:
        return "bahasa"
    fn = os.path.join(out, f"{date}-{slug(title)}.md")
    if os.path.exists(fn) and not a.overwrite:
        return "ada"
    fm = ["---",
          f'title: "{title.replace(chr(34), "")}"',
          f'source: "{url}"',
          f"published: {date}",
          f"created: {datetime.date.today().isoformat()}",
          "author:", f'  - "{a.author}"',
          f"ai_assisted: {a.ai_assisted}",
          f'keterangan_tier_usulan: "{a.tier}"',
          f"words: {words}",
          "tags:", '  - "korpus-suara"',
          "---", ""]
    with open(fn, "w", encoding="utf-8") as f:
        f.write("\n".join(fm) + body + "\n")
    return fn


def dari_feed(url, out, a):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    hasil = []
    try:
        d = json.loads(raw)
        for p in d["feed"].get("entry", []):
            title = p["title"]["$t"]
            date = p["published"]["$t"][:10]
            link = [l["href"] for l in p.get("link", []) if l.get("rel") == "alternate"]
            body = html2md(p.get("content", {}).get("$t", "") or p.get("summary", {}).get("$t", ""))
            if a.full and ("content" not in p or len(body.split()) < 150) and link:
                try:
                    _, d2, body = ekstrak_halaman(ambil(link[0]), date)
                    date = d2
                    time.sleep(0.5)
                except Exception as e:  # noqa: BLE001
                    print(f"  gagal ambil halaman: {link[0][:70]} ({e.__class__.__name__})")
            hasil.append((title, date, link[0] if link else url, body))
    except json.JSONDecodeError:
        root = ET.fromstring(raw)
        ns = {"a": "http://www.w3.org/2005/Atom", "c": "http://purl.org/rss/1.0/modules/content/",
              "dc": "http://purl.org/dc/elements/1.1/"}
        for it in root.iter():
            if it.tag.endswith("}entry") or it.tag == "item":
                t = it.find("title")
                title = (t.text or "").strip() if t is not None else "tanpa judul"
                link = it.find("link")
                if link is not None and link.text:
                    href = link.text.strip()
                else:
                    href = next((l.get("href") for l in it.findall("link") if l.get("href")), url)
                pd = it.find("pubDate")
                if pd is None:
                    pd = it.find("{http://www.w3.org/2005/Atom}published")
                if pd is None:
                    pd = it.find("{http://www.w3.org/2005/Atom}updated")
                if pd is None or not pd.text:
                    date = a.published
                elif "," in pd.text:
                    date = email.utils.parsedate_to_datetime(pd.text).strftime("%Y-%m-%d")
                else:
                    date = pd.text.strip()[:10]
                ce = it.find("c:encoded", ns)
                desc = it.find("description")
                body = html2md(ce.text if ce is not None else (desc.text if desc is not None and desc.text else ""))
                hasil.append((title, date, href, body))
    n = 0
    for title, date, href, body in hasil:
        r = tulis(out, title, date, href, body, a)
        if r == "bahasa":
            print(f"  lewati (bukan {a.bahasa}): {date} {title[:60]}")
        elif r == "ada":
            print(f"  lewati (sudah ada): {date} {title[:60]}")
        elif r:
            n += 1
            print(f"  {date} {len(body.split()):5d} kata  {title[:60]}")
    return n


def ambil(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")


def ekstrak_halaman(hal, default_date="unknown"):
    """Ambil judul, tanggal, dan isi dari satu halaman artikel (Blogger, Substack, WordPress, situs biasa)."""
    judul = re.search(r'<h1[^>]*class="post-title"[^>]*>(.*?)</h1>', hal, re.S) \
        or re.search(r"<h1[^>]*>(.*?)</h1>", hal, re.S) or re.search(r"<title>(.*?)</title>", hal, re.S)
    title = html.unescape(re.sub(r"<[^>]+>", "", judul.group(1))).strip() if judul else "tanpa judul"
    if " | " in title:
        title = title.split(" | ")[0].strip()
    ld = re.search(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})', hal)
    date = ld.group(1) if ld else default_date
    pola = [
        r'<div[^>]*class=["\'][^"\']*body markup[^"\']*["\'][^>]*>(.*?)(?:<div class=["\']post-footer|<div class=["\']subscription-widget|$)',
        r'<div[^>]*class=["\'][^"\']*post-body[^"\']*["\'][^>]*>(.*?)(?:<div class=["\']?post-footer|<div id=["\']?related-posts|<div class=["\']?comment-thread|<div id=["\']?comments|$)',
        r"<article[^>]*>(.*?)</article>",
        r"<main[^>]*>(.*?)</main>",
    ]
    isi = ""
    for pat in pola:
        m = re.search(pat, hal, re.S)
        if m and len(m.group(1)) > len(isi):
            isi = m.group(1)
    if not isi:
        isi = hal
    return title, date, html2md(isi)


def dari_sitemap(sitemap, out, a):
    if sitemap.startswith("http"):
        raw = ambil(sitemap)
    else:
        raw = open(sitemap, encoding="utf-8").read()
    urls = re.findall(r"<url>(.*?)</url>", raw, re.S)
    n = 0
    for u in urls:
        loc = re.search(r"<loc>(.*?)</loc>", u, re.S)
        if not loc:
            continue
        href = loc.group(1).strip()
        if re.search(r"/(archive|about|podcast|takeovers|api|subscribe|app/)", href):
            continue
        lastmod = re.search(r"<lastmod>(\d{4}-\d{2}-\d{2})", u)
        try:
            hal = ambil(href)
        except Exception as e:  # noqa: BLE001
            print(f"  gagal: {href[:70]} ({e.__class__.__name__})")
            continue
        date = lastmod.group(1) if lastmod else a.published
        title, date2, body = ekstrak_halaman(hal, date)
        date = date2
        r = tulis(out, title, date, href, body, a)
        if r == "bahasa":
            print(f"  lewati (bukan {a.bahasa}): {date} {title[:60]}")
        elif r == "ada":
            print(f"  lewati (sudah ada): {date} {title[:60]}")
        elif r:
            n += 1
            print(f"  {date} {len(body.split()):5d} kata  {title[:60]}")
        time.sleep(0.5)
    return n


def dari_folder(folder, out, a):
    files = sorted(p for ext in ("md", "txt", "html") for p in glob.glob(os.path.join(folder, f"*.{ext}")))
    n = 0
    for p in files:
        teks = open(p, encoding="utf-8", errors="replace").read()
        fm = {}
        if teks.startswith("---"):
            m = re.match(r"^---\n(.*?)\n---\s*", teks, re.S)
            if m:
                for baris in m.group(1).splitlines():
                    if ":" in baris:
                        k, v = baris.split(":", 1)
                        fm[k.strip()] = v.strip().strip('"')
                teks = teks[m.end():]
        if p.endswith(".html"):
            teks = html2md(teks)
        judul = fm.get("title") or (re.search(r"^#\s+(.+)$", teks, re.M) or [None, None])[1] \
            or os.path.splitext(os.path.basename(p))[0]
        m = re.match(r"^(\d{4}-\d{2}-\d{2})", os.path.basename(p))
        date = fm.get("published") or fm.get("date") or (m.group(1) if m else a.published)
        ai = fm.get("ai_assisted", a.ai_assisted)
        class_: object = type("A", (), {**vars(a), "ai_assisted": ai})
        r = tulis(out, judul, date, fm.get("source", p), teks.strip(), class_)
        if r == "ada":
            print(f"  lewati (sudah ada): {date} {judul[:60]}")
        elif r:
            n += 1
            print(f"  {date} {len(teks.split()):5d} kata  {judul[:60]}")
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--feed", help="URL feed Blogger JSON, RSS, atau Atom")
    src.add_argument("--folder", help="folder berisi .txt, .md, atau .html; satu berkas per tulisan")
    src.add_argument("--sitemap", help="URL atau berkas sitemap.xml; tiap <loc> diambil")
    ap.add_argument("--out", required=True, help="folder tujuan korpus")
    ap.add_argument("--author", required=True)
    ap.add_argument("--ai-assisted", default="false", choices=["false", "true", "unknown"])
    ap.add_argument("--tier", default="A (tanpa AI; periksa tanggal dan asal sebelum dipakai sebagai rentang)",
                    help="keterangan_tier_usulan untuk semua berkas")
    ap.add_argument("--published", default="unknown", help="tanggal bila tidak ada di feed atau nama berkas")
    ap.add_argument("--min-words", type=int, default=20)
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--full", action="store_true", help="feed yang hanya memberi ringkasan: ambil halaman tiap tulisan")
    ap.add_argument("--bahasa", default="any", choices=["any", "id", "en"], help="simpan hanya bahasa ini")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.feed:
        n = dari_feed(a.feed, a.out, a)
    elif a.sitemap:
        n = dari_sitemap(a.sitemap, a.out, a)
    else:
        n = dari_folder(a.folder, a.out, a)
    print(f"\n{n} berkas ditulis ke {a.out}")
    if n:
        print("lanjut: periksa asal tiap berkas, pindahkan yang bukan tulisan pemilik ke _dikecualikan/, "
              "lalu ukur dengan scripts/ukur_korpus.py")


if __name__ == "__main__":
    sys.exit(main())
