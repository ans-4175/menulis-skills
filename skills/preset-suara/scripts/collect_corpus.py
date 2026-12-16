#!/usr/bin/env python3
"""Build a voice-preset corpus: one Markdown file per piece, with frontmatter.

Usage:
  # from a Blogger (JSON), RSS, or Atom feed (Blogspot, Medium, WordPress, ...)
  python3 scripts/collect_corpus.py --feed "https://name.blogspot.com/feeds/posts/default?alt=json&max-results=500" \
      --out ~/preset-suara-corpus-name/corpus/blogspot --author "Name"

  # feeds that only return summaries (Blogger often does): --full fetches each piece's page
  python3 scripts/collect_corpus.py --feed "<feed-url>" --out <dir> --author "Name" --full

  # from a sitemap.xml (Substack, WordPress, ...): every <loc> is fetched; date from <lastmod> or JSON-LD
  python3 scripts/collect_corpus.py --sitemap https://name.substack.com/sitemap.xml \
      --out ~/preset-suara-corpus-name/corpus/substack --author "Name" --language id

  # from a folder of .txt / .md / .html, one file per piece
  python3 scripts/collect_corpus.py --folder ~/Downloads/old-writing --out <dir> --author "Name"

Dates come from the feed, the sitemap, the page's JSON-LD, or a filename starting with YYYY-MM-DD; otherwise --published.
--language id|en keeps only pieces detected in that language (function-word heuristic); default any.
Frontmatter written: title, source, published, created, author, ai_assisted, tier_note, words, tags.
Existing files are never overwritten unless --overwrite.
"""
import argparse
import datetime
import glob
import email.utils
import html
import json
import os
import re
import sys
import tempfile
import time
import urllib.request
import zipfile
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


def detect_language(text):
    words = re.findall(r"[a-z]+", text.lower())
    if not words:
        return "?"
    scores = {}
    for lang, stop in STOP.items():
        s = set(stop.split())
        scores[lang] = sum(1 for w in words if w in s)
    best = max(scores, key=scores.get)
    return best if scores[best] >= 5 else "?"


def slug(t):
    return "-".join(re.sub(r"[^A-Za-z0-9 ]+", "", t.lower()).split())[:60] or "untitled"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")


def write_file(out, title, date, url, body, a):
    words = len(body.split())
    if words < a.min_words:
        return None
    if a.language != "any" and detect_language(body) != a.language:
        return "language"
    fn = os.path.join(out, f"{date}-{slug(title)}.md")
    if os.path.exists(fn) and not a.overwrite:
        return "exists"
    fm = ["---",
          f'title: "{title.replace(chr(34), "")}"',
          f'source: "{url}"',
          f"published: {date}",
          f"created: {datetime.date.today().isoformat()}",
          "author:", f'  - "{a.author}"',
          f"ai_assisted: {a.ai_assisted}",
          f'tier_note: "{a.tier}"',
          f"words: {words}",
          "tags:", '  - "corpus-voice"',
          "---", ""]
    with open(fn, "w", encoding="utf-8") as f:
        f.write("\n".join(fm) + body + "\n")
    return fn


def extract_page(page, default_date="unknown"):
    """Title, date and body from one article page (Blogger, Substack, WordPress, plain sites)."""
    title_m = re.search(r'<h1[^>]*class="post-title"[^>]*>(.*?)</h1>', page, re.S) \
        or re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S) or re.search(r"<title>(.*?)</title>", page, re.S)
    title = html.unescape(re.sub(r"<[^>]+>", "", title_m.group(1))).strip() if title_m else "untitled"
    if " | " in title:
        title = title.split(" | ")[0].strip()
    ld = re.search(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})', page)
    date = ld.group(1) if ld else default_date
    patterns = [
        r'<div[^>]*class=["\'][^"\']*body markup[^"\']*["\'][^>]*>(.*?)(?:<div class=["\']post-footer|<div class=["\']subscription-widget|$)',
        r'<div[^>]*class=["\'][^"\']*post-body[^"\']*["\'][^>]*>(.*?)(?:<div class=["\']?post-footer|<div id=["\']?related-posts|<div class=["\']?comment-thread|<div id=["\']?comments|$)',
        r"<article[^>]*>(.*?)</article>",
        r"<main[^>]*>(.*?)</main>",
    ]
    body_html = ""
    for pat in patterns:
        m = re.search(pat, page, re.S)
        if m and len(m.group(1)) > len(body_html):
            body_html = m.group(1)
    if not body_html:
        body_html = page
    return title, date, html2md(body_html)


def from_feed(url, out, a):
    raw = open(url[7:], encoding="utf-8").read() if url.startswith("file://") else fetch(url)
    items = []
    try:
        d = json.loads(raw)
        for p in d["feed"].get("entry", []):
            title = p["title"]["$t"]
            date = p["published"]["$t"][:10]
            links = [l["href"] for l in p.get("link", []) if l.get("rel") == "alternate"]
            body = html2md(p.get("content", {}).get("$t", "") or p.get("summary", {}).get("$t", ""))
            if a.full and ("content" not in p or len(body.split()) < 150) and links:
                try:
                    _, d2, body = extract_page(fetch(links[0]), date)
                    date = d2
                    time.sleep(0.5)
                except Exception as e:  # noqa: BLE001
                    print(f"  page fetch failed: {links[0][:70]} ({e.__class__.__name__})")
            items.append((title, date, links[0] if links else url, body))
    except json.JSONDecodeError:
        root = ET.fromstring(raw)
        ns = {"c": "http://purl.org/rss/1.0/modules/content/"}
        for it in root.iter():
            if it.tag.endswith("}entry") or it.tag == "item":
                t = it.find("title")
                title = (t.text or "").strip() if t is not None else "untitled"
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
                items.append((title, date, href, body))
    n = 0
    for title, date, href, body in items:
        r = write_file(out, title, date, href, body, a)
        if r == "language":
            print(f"  skipped (not {a.language}): {date} {title[:60]}")
        elif r == "exists":
            print(f"  skipped (exists): {date} {title[:60]}")
        elif r:
            n += 1
            print(f"  {date} {len(body.split()):5d} words  {title[:60]}")
    return n


def from_sitemap(sitemap, out, a):
    raw = fetch(sitemap) if sitemap.startswith("http") else open(sitemap, encoding="utf-8").read()
    n = 0
    for u in re.findall(r"<url>(.*?)</url>", raw, re.S):
        loc = re.search(r"<loc>(.*?)</loc>", u, re.S)
        if not loc:
            continue
        href = loc.group(1).strip()
        if re.search(r"/(archive|about|podcast|takeovers|api|subscribe|app/)", href):
            continue
        lastmod = re.search(r"<lastmod>(\d{4}-\d{2}-\d{2})", u)
        try:
            page = fetch(href)
        except Exception as e:  # noqa: BLE001
            print(f"  fetch failed: {href[:70]} ({e.__class__.__name__})")
            continue
        date = lastmod.group(1) if lastmod else a.published
        title, date, body = extract_page(page, date)
        r = write_file(out, title, date, href, body, a)
        if r == "language":
            print(f"  skipped (not {a.language}): {date} {title[:60]}")
        elif r == "exists":
            print(f"  skipped (exists): {date} {title[:60]}")
        elif r:
            n += 1
            print(f"  {date} {len(body.split()):5d} words  {title[:60]}")
        time.sleep(0.5)
    return n


def from_folder(folder, out, a):
    files = sorted(p for ext in ("md", "txt", "html")
                   for p in glob.glob(os.path.join(folder, "**", f"*.{ext}"), recursive=True)
                   if not any(part.startswith(".") or part == "__MACOSX" for part in os.path.relpath(p, folder).split(os.sep)[:-1]))
    n = 0
    for p in files:
        text = open(p, encoding="utf-8", errors="replace").read()
        fm = {}
        if text.startswith("---"):
            m = re.match(r"^---\n(.*?)\n---\s*", text, re.S)
            if m:
                for line in m.group(1).splitlines():
                    if ":" in line:
                        k, v = line.split(":", 1)
                        fm[k.strip()] = v.strip().strip('"')
                text = text[m.end():]
        if p.endswith(".html"):
            text = html2md(text)
        h1 = re.search(r"^#\s+(.+)$", text, re.M)
        title = fm.get("title") or (h1.group(1) if h1 else None) or os.path.splitext(os.path.basename(p))[0]
        m = re.match(r"^(\d{4}-\d{2}-\d{2})", os.path.basename(p))
        date = fm.get("published") or fm.get("date") or (m.group(1) if m else a.published)
        opts = argparse.Namespace(**{**vars(a), "ai_assisted": fm.get("ai_assisted", a.ai_assisted)})
        r = write_file(out, title, date, fm.get("source", p), text.strip(), opts)
        if r == "language":
            print(f"  skipped (not {a.language}): {date} {title[:60]}")
        elif r == "exists":
            print(f"  skipped (exists): {date} {title[:60]}")
        elif r:
            n += 1
            print(f"  {date} {len(text.split()):5d} words  {title[:60]}")
    return n


def from_zip(path, out, a):
    with tempfile.TemporaryDirectory() as tmp:
        base = os.path.realpath(tmp)
        with zipfile.ZipFile(path) as z:
            safe = [m for m in z.infolist()
                    if os.path.realpath(os.path.join(base, m.filename)).startswith(base + os.sep)]
            z.extractall(base, members=safe)
        return from_folder(base, out, a)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--feed", help="Blogger JSON, RSS, or Atom feed URL (file:// works too)")
    src.add_argument("--folder", help="folder of .txt, .md, or .html; one file per piece; scanned recursively")
    src.add_argument("--zip", help="zip archive holding .txt, .md, or .html files")
    src.add_argument("--sitemap", help="URL or file of a sitemap.xml; every <loc> is fetched")
    ap.add_argument("--out", required=True, help="destination corpus folder")
    ap.add_argument("--author", required=True)
    ap.add_argument("--ai-assisted", default="false", choices=["false", "true", "unknown"])
    ap.add_argument("--tier", default="A (no AI; check date and origin before using as a band)",
                    help="tier_note written into every file")
    ap.add_argument("--published", default="unknown", help="date when the feed, sitemap, or filename has none")
    ap.add_argument("--min-words", type=int, default=20)
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--full", action="store_true", help="summary-only feeds: fetch each piece's page")
    ap.add_argument("--language", default="any", choices=["any", "id", "en"], help="keep only this language")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.feed:
        n = from_feed(a.feed, a.out, a)
    elif a.sitemap:
        n = from_sitemap(a.sitemap, a.out, a)
    elif a.zip:
        n = from_zip(a.zip, a.out, a)
    else:
        n = from_folder(a.folder, a.out, a)
    print(f"\n{n} files written to {a.out}")
    if n:
        print("next: check the origin of every file, move what the owner did not write into _excluded/, "
              "then measure with scripts/measure_corpus.py")


if __name__ == "__main__":
    sys.exit(main())
