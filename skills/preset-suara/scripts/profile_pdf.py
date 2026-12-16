#!/usr/bin/env python3
"""Build a side-by-side PDF from a measure_corpus.py profile JSON (needs: pip install weasyprint).
Usage: python3 scripts/profile_pdf.py profil.json out.pdf ["Judul"] ["Catatan kaki"]
Groups are the --group labels in the JSON; any number of groups works (3 fits the page best).
"""
import json, sys, html, os
P = json.load(open(sys.argv[1], encoding="utf-8"))
groups = list(P)
order = groups
palette = ["#6b7280", "#b4532a", "#0f766e", "#7c3aed", "#b45309", "#1d4ed8"]
colors = {g: palette[i % len(palette)] for i, g in enumerate(groups)}
G = P
TITLE = sys.argv[3] if len(sys.argv) > 3 else "Profil suara, berdampingan"
FOOT = sys.argv[4] if len(sys.argv) > 4 else "dihitung scripts/measure_corpus.py --profile-out"

def esc(x): return html.escape(str(x))
def grouped(title, items, vals, unit="", note=""):
    """items: list of row labels; vals[item][group] -> number. One row per item, one mini-bar per group."""
    mx = max(max(v.values()) for v in vals.values()) or 1
    h = f'<table class="grouped"><tr><th class="bl">{esc(title)}</th>' + "".join(f"<th>{esc(k)}</th>" for k in order) + "</tr>"
    for it in items:
        h += f'<tr><td class="bl">{esc(it)}</td>'
        for k in order:
            v = vals[it].get(k, 0)
            w = 100 * v / mx
            h += f'<td><span class="track"><span class="fill" style="width:{w:.1f}%;background:{colors[k]}"></span></span><span class="num">{v:g}{unit}</span></td>'
        h += "</tr>"
    return h + "</table>" + (f'<p class="note">{note}</p>' if note else "")

def table(header, rows, cls=""):
    h = "".join(f"<th>{esc(c)}</th>" for c in header)
    r = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in rows)
    return f'<table class="{cls}"><tr>{h}</tr>{r}</table>'

def chips(items, n=15):
    return " · ".join(esc(items[i]) for i in range(min(n, len(items))))

subtitle = " · ".join(f"{g} ({P[g]['files']} dokumen, {P[g]['words']:,} kata)" for g in groups) + " · " + FOOT
sections = []
# 1 ringkasan
rows = []
for label, get in [("Dokumen", lambda g: G[g]["files"]), ("Kata", lambda g: G[g]["words"]),
                   ("Kalimat per 1.000 kata", lambda g: G[g]["rhythm"]["sentences_per_1000"]),
                   ("Kata tugas per 1.000 kata", lambda g: G[g]["function_total_per_1000"]),
                   ("Panjang kata (huruf)", lambda g: G[g]["rhythm"]["mean_word_length"]),
                   ("Suku kata per kata", lambda g: G[g]["rhythm"]["syllables_per_word"]),
                   ("Koma per 100 kata", lambda g: G[g]["rhythm"]["commas_per_100"]),
                   ("Kata Inggris per 100 kata", lambda g: G[g]["rhythm"]["english_tokens_per_100"]),
                   ("Kalimat didominasi Inggris (%)", lambda g: G[g]["rhythm"]["english_sentences_pct"])]:
    rows.append([label] + [get(k) for k in order])
sections.append(f'<h2>1. Ringkasan ukuran</h2>{table(["Ukuran"] + order, rows)}'
                f'<p class="note">Rentang metrik kalimat (rerata, simpangan baku, kalimat pendek) ada di preset masing-masing, bagian 1. Halaman ini membandingkan profil yang baru dihitung: diksi, sambung, paragraf, sikap, ritme.</p>')

# 2 diksi
kw_html = ""
for k in order:
    over = G[k].get("keywords_overused", [])[:12]
    kw_html += f'<div class="col"><h4 style="color:{colors[k]}">{esc(k)}</h4><p class="small">' + " · ".join(esc(r["w"]) for r in over) + "</p></div>"
top_html = ""
for k in order:
    top_html += f'<div class="col"><h4 style="color:{colors[k]}">{esc(k)}</h4><p class="small">' + chips([r["w"] for r in G[k]["content_top"]], 18) + "</p></div>"
und_html = ""
for k in order:
    und = G[k].get("keywords_underused", [])[:8]
    und_html += f'<div class="col"><p class="small">' + " · ".join(esc(r["w"]) for r in und) + "</p></div>"
sections.append(f'''<h2>2. Diksi</h2>
<h3>Kata isi yang paling sering</h3><div class="cols3">{top_html}</div>
<h3>Kata khas dibanding dua suara lain (log-likelihood)</h3><div class="cols3">{kw_html}</div>
<p class="note">Kata khas memuat kosakata genre juga: kata yang menandai medium (rubrik, sapaan pembaca, salam) bukan hanya suara. Nama diri sudah dibuang. Imbuhan digabung bila bentuk dasarnya muncul di korpus.</p>
<h3>Jauh lebih jarang dipakai dibanding dua suara lain</h3><div class="cols3">{und_html}</div>''')

# 3 kata tugas
fw = {}
for k in order:
    fw[k] = Counter = {}
    for cat, d in G[k]["function_words"].items():
        for w, v in d.items():
            fw[k][w] = fw[k].get(w, 0) + v
fw_html = ""
for k in order:
    items = sorted(fw[k].items(), key=lambda x: -x[1])[:18]
    fw_html += f'<div class="col"><h4 style="color:{colors[k]}">{esc(k)}</h4><p class="small">' + " · ".join(f"{esc(w)} {v:g}" for w, v in items) + "</p></div>"
sections.append(f'<h2>3. Kata tugas (sidik jari paling stabil)</h2><div class="cols3">{fw_html}</div>')

# 4 sambung
cats = ["additive", "adversative", "causal", "temporal", "conditional", "purpose", "exception", "complementizer"]
cat_id = {"additive": "aditif", "adversative": "adversatif", "causal": "kausal", "temporal": "temporal",
          "conditional": "kondisional", "purpose": "tujuan", "exception": "pengecualian", "complementizer": "pelengkap (bahwa)"}
vals = {cat_id[c]: {k: G[k]["conjunctions"]["by_category_per_1000"].get(c, 0) for k in order} for c in cats}
bars = grouped("Konjungsi per 1.000 kata", [cat_id[c] for c in cats], vals)
conj_html = ""
for k in order:
    tops = []
    for c in ["adversative", "causal", "conditional", "temporal"]:
        tops += [f"{r['c']} {r['per_1000']:g}" for r in G[k]["conjunctions"]["top"].get(c, [])[:4]]
    conj_html += f'<div class="col"><h4 style="color:{colors[k]}">{esc(k)}</h4><p class="small">' + " · ".join(esc(x) for x in tops) + f'<br>Konektor di awal kalimat: {G[k]["conjunctions"]["sentence_initial_per_1000"]:g} per 1.000</p></div>'
sections.append(f'<h2>4. Sambung (taksomi konjungsi Halliday & Hasan, per 1.000 kata)</h2>{bars}<div class="cols3" style="margin-top:4mm">{conj_html}</div>')

# 5 paragraf
rows = []
for label, key, fmt in [("Rata-rata kata per paragraf", None, lambda g: f'{g["paragraphs"]["words_mean"]:g} ± {g["paragraphs"]["words_sd"]:g}'),
                        ("Rata-rata kalimat per paragraf", None, lambda g: f'{g["paragraphs"]["sentences_mean"]:g}'),
                        ("Paragraf berdialog (%)", None, lambda g: f'{g["paragraphs"]["dialogue_pct"]:g}'),
                        ("Rantai leksikal (irisan kata isi antar-kalimat)", None, lambda g: f'{g["paragraphs"]["lexical_chain_overlap"]}'),
                        ("Kalimat dibuka kata dari kalimat sebelumnya (%)", None, lambda g: f'{g["paragraphs"]["first_word_from_previous_pct"]:g}')]:
    rows.append([label] + [fmt(G[k]) for k in order])
def stacked(kind):
    keys = []
    for k in order:
        for t in G[k]["paragraphs"][kind]:
            if t not in keys: keys.append(t)
    pal = {"pernyataan": "#cbd5e1", "dialog": "#f59e0b", "klaim": "#3b82f6", "pertanyaan": "#8b5cf6", "orang pertama": "#ef4444", "adegan": "#10b981",
           "pukulan pendek": "#111827", "salam": "#0f766e"}
    h = '<table class="stack"><tr><th></th>' + "".join(f"<th>{k}</th>" for k in order) + "</tr>"
    for t in keys:
        h += f'<tr><td class="bl">{esc(t)}</td>' + "".join(f'<td class="num">{G[k]["paragraphs"][kind].get(t, 0):g}%</td>' for k in order) + "</tr>"
    return h + "</table>"
sections.append(f'<h2>5. Paragraf</h2>{table(["Ukuran"] + order, rows)}<div class="two"><div><h3>Tipe pembuka paragraf</h3>{stacked("opening_pct")}</div><div><h3>Tipe penutup paragraf</h3>{stacked("closing_pct")}</div></div>'
                f'<p class="note">Heuristik: "adegan" bila paragraf dibuka penanda waktu atau tempat; "pukulan pendek" bila kalimat terakhir ≤7 kata; "salam" bila diawali Salam, Selamat, Cheers, Sekian, Terima kasih. Tanda kutip berpasangan = dialog.</p>')

# 6 stance
pr = {}
for k in order:
    pr[k] = G[k]["stance"]["pronouns_per_1000"]
items = [p for p in ["saya", "aku", "gue", "kami", "kita", "anda", "kamu", "lo", "dia", "ia", "mereka"] if max(pr[k].get(p, 0) for k in order) >= 1]
pron_html = grouped("Kata ganti per 1.000 kata", items, {p: {k: pr[k].get(p, 0) for k in order} for p in items})
rows = []
for label, get in [("Pertanyaan per 1.000 kata", lambda g: g["stance"]["questions_per_1000"]),
                   ("Seruan (!) per 1.000 kata", lambda g: g["stance"]["exclamations_per_1000"]),
                   ("Hedge per 1.000 kata", lambda g: g["stance"]["hedges_per_1000"]),
                   ("Booster per 1.000 kata", lambda g: g["stance"]["boosters_per_1000"]),
                   ("Interjeksi per 1.000 kata", lambda g: g["stance"]["interjections_per_1000"]),
                   ("Interjeksi teratas", lambda g: ", ".join(f"{w} {v:g}" for w, v in list(g["stance"]["interjection_top"].items())[:4])),
                   ("Penanda opini per 1.000 kata", lambda g: g["stance"].get("opinion_markers_per_1000", 0)),
                   ("Penanda opini teratas", lambda g: ", ".join(f"{w} {v:g}" for w, v in list(g["stance"].get("opinion_top", {}).items())[:3]))]:
    rows.append([label] + [get(G[k]) for k in order])
sections.append(f'<h2>6. Sikap (kata ganti, pertanyaan, seruan, hedge, booster)</h2>{pron_html}{table(["Ukuran"] + order, rows)}')

css = '''
@page { size: A4 portrait; margin: 14mm 13mm 12mm 13mm; @bottom-right { content: "Profil tiga suara · menulis-skills · 15 Des 2026"; font: 7.5pt "Helvetica Neue"; color:#9ca3af; } }
body { font-family: "Charter", "Georgia", serif; font-size: 9.3pt; color: #111827; line-height: 1.4; }
h1 { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17pt; margin: 0 0 1mm 0; letter-spacing: -0.2pt; }
h2 { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 12pt; margin: 7mm 0 2.5mm 0; border-bottom: 1pt solid #111827; padding-bottom: 1mm; }
h3 { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 9.5pt; margin: 3.5mm 0 1.5mm 0; color:#374151; }
h4 { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 9pt; margin: 0 0 1mm 0; }
.sub { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 8pt; color: #6b7280; margin: 0 0 4mm 0; }
.cols3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 5mm; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 7mm; }
p { margin: 0 0 1.6mm 0; } p.small { font-size: 8.3pt; line-height: 1.45; }
table { width: 100%; border-collapse: collapse; font-family: "Helvetica Neue", Arial, sans-serif; font-size: 8pt; }
th, td { padding: 1.2mm 2mm; border-bottom: .4pt solid #e5e7eb; text-align: left; vertical-align: top; }
th { color: #6b7280; font-weight: 500; text-transform: uppercase; letter-spacing: .3pt; font-size: 7pt; }
.note { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 7.3pt; color: #6b7280; margin-top: 1.5mm; }
table.grouped { font-size: 7.8pt; } table.grouped td { padding: 1mm 2mm; }
table.grouped td .track { display: inline-block; width: 34mm; height: 2.8mm; background:#f3f4f6; vertical-align: middle; margin-right: 2mm; }
table.grouped td .fill { display: inline-block; height: 2.8mm; vertical-align: top; }
table.grouped td .num { font-size: 7.5pt; color: #111827; }
.bl { color: #6b7280; }
.stack td.num { font-family: "Helvetica Neue", Arial, sans-serif; } .stack td.bl { width: 38%; }
ul { margin: 0; padding-left: 4mm; font-size: 8.3pt; line-height: 1.45; } li { margin-bottom: 1mm; }
.pagebreak { page-break-before: always; }
'''
doc = f'''<!doctype html><html lang="id"><head><meta charset="utf-8"><style>{css}</style></head><body>
<h1>{esc(TITLE)}</h1>
<p class="sub">{esc(subtitle)}</p>
{sections[0]}{sections[1]}<div class="pagebreak"></div>{sections[2]}{sections[3]}<div class="pagebreak"></div>{sections[4]}<div class="pagebreak"></div>{sections[5]}
</body></html>'''
out = sys.argv[2]
from weasyprint import HTML
HTML(string=doc, base_url=os.path.dirname(out) or ".").write_pdf(out)
print(out)
