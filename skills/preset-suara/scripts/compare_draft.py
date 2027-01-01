#!/usr/bin/env python3
"""Compare drafts with the voice corpus they were written against (AUDIT and UJI).

Per draft, two tables:
  band     per-document metrics (metrik.py) against the corpus min/median/max of full pieces
  profile  corpus rates (measure_corpus.py --profile-out) against the draft; count rates get a Poisson
           check for one short text, means a relative tolerance, percentages an absolute one
Plus the relative distance from every draft to every corpus profile, and corpus to corpus.

Usage:
    python3 scripts/compare_draft.py --corpus-csv calibrasi/hasil.csv --corpus-profile calibrasi/profil.json \\
        --draft "Ans C=Ans 2012-2015:uji/ans-c.md" --draft "Agus=Agus 2018-2022:uji/agus.md" \\
        --out calibrasi/uji.json --pdf uji.pdf --title "UJI 01" --texts
    --draft is LABEL=CORPUS_GROUP:FILE. CORPUS_GROUP must exist in the CSV and in the JSON.
"""
import argparse
import csv
import json
import math
import os
import statistics
import sys

import measure_corpus as mc

BAND = [  # key, label, scale, decimals
    ("rerata", "Rerata panjang kalimat", "", 1),
    ("sd", "Simpangan baku panjang kalimat", "", 1),
    ("pendek_pct", "Kalimat ≤10 kata (%)", "", 1),
    ("panjang_pct", "Kalimat ≥28 kata (%)", "", 1),
    ("konektor", "Konektor antarkalimat per 100 kata", "", 2),
    ("verba_ringan", "Verba ringan per 100 kata", "", 2),
    ("merupakan_per_1000", "merupakan per 1.000 kata", "", 1),
    ("enum_seperti", "Enumerasi seperti per 1.000 kata", "", 1),
    ("pemadat", "Pemadat per 1.000 kata", "", 0),
    ("adalah", "adalah per 1.000 kata", "per1000", 1),
    ("pendek_lepas", "Kalimat pendek lepas per 1.000 kata", "per1000", 1),
    ("triplet", "Triplet per 1.000 kata", "per1000", 2),
    ("dash", "Em dash dan en dash (cacah)", "count", 0),
    ("sangkal", "Penyangkalan antisipatif (cacah)", "count", 0),
]
CONJ_SHOWN = [("adversative", "adversatif"), ("causal", "kausal"), ("temporal", "temporal"),
              ("conditional", "kondisional"), ("additive", "aditif")]
STANCE_SHOWN = [("questions", "Pertanyaan"), ("exclamations", "Seruan"), ("hedges", "Hedge"),
                ("boosters", "Booster"), ("interjections", "Interjeksi"), ("opinion_markers", "Penanda opini")]
PRONOUNS_SHOWN = ["saya", "aku", "kita", "kamu", "dia", "lo", "gue"]


def band_value(row, key, scale):
    if scale == "per1000":
        return row[key] / row["kata"] * 1000
    return row[key]


def corpus_band(rows):
    band = {}
    for key, _, scale, _ in BAND:
        v = [band_value(r, key, scale) for r in rows]
        band[key] = (min(v), statistics.median(v), max(v))
    return band


def band_rows(band, draft):
    out = []
    for key, label, scale, dec in BAND:
        lo, med, hi = band[key]
        v = band_value(draft, key, scale)
        status = "di dalam" if lo <= v <= hi else ("di atas" if v > hi else "di bawah")
        out.append({"metric": label, "corpus": f"{lo:.{dec}f} – {med:.{dec}f} – {hi:.{dec}f}",
                    "draft": f"{v:.{dec}f}", "status": status, "n": round(v - (lo if v < lo else hi), 2) if status != "di dalam" else 0})
    return out


def profile_rows(cp, dp):
    W = dp["_words"]
    k, h = W / 1000, W / 100
    rows = []
    cr, dr = cp["rhythm"], dp["rhythm"]
    cs, ds = cp["stance"], dp["stance"]
    cc, dc = cp["conjunctions"], dp["conjunctions"]
    cpg, dpg = cp["paragraphs"], dp["paragraphs"]

    def count(label, c, d, mult):
        lam, obs = c * mult, round(d * mult)
        z = (obs - lam) / math.sqrt(max(lam, 1.0))
        status = "sesuai" if abs(z) <= 1.96 else ("lebih tinggi" if z > 0 else "lebih rendah")
        rows.append({"metric": label, "corpus": f"{c:g}", "draft": f"{d:g} ({obs} di draf, {lam:.1f} diharapkan)",
                     "status": status, "z": round(z, 2)})

    def rel(label, c, d, tol):
        if not c:
            status = "sesuai" if not d else "lebih tinggi"
        else:
            r = d / c
            status = "sesuai" if abs(r - 1) <= tol else ("lebih tinggi" if r > 1 else "lebih rendah")
        rows.append({"metric": label, "corpus": f"{c:g}", "draft": f"{d:g}", "status": status, "z": None})

    def pct(label, c, d, tol=20):
        diff = d - c
        status = "sesuai" if abs(diff) <= tol else ("lebih tinggi" if diff > 0 else "lebih rendah")
        rows.append({"metric": label, "corpus": f"{c:g}%", "draft": f"{d:g}%", "status": status, "z": None})

    count("Kalimat per 1.000 kata", cr["sentences_per_1000"], dr["sentences_per_1000"], k)
    rel("Kata tugas per 1.000 kata", cp["function_total_per_1000"], dp["function_total_per_1000"], 0.15)
    rel("Panjang kata (huruf)", cr["mean_word_length"], dr["mean_word_length"], 0.15)
    rel("Suku kata per kata", cr["syllables_per_word"], dr["syllables_per_word"], 0.15)
    count("Koma per 100 kata", cr["commas_per_100"], dr["commas_per_100"], h)
    count("Kata Inggris per 100 kata", cr["english_tokens_per_100"], dr["english_tokens_per_100"], h)
    count("Konjungsi di awal kalimat per 1.000", cc["sentence_initial_per_1000"], dc["sentence_initial_per_1000"], k)
    for cat, name in CONJ_SHOWN:
        count(f"Konjungsi {name} per 1.000", cc["by_category_per_1000"].get(cat, 0), dc["by_category_per_1000"].get(cat, 0), k)
    pr_c, pr_d = cs["pronouns_per_1000"], ds["pronouns_per_1000"]
    for p in PRONOUNS_SHOWN:
        alias = {"dia": "ia", "lo": "lu", "gue": "gua"}.get(p)
        c = pr_c.get(p, 0) + pr_c.get(alias, 0) if alias else pr_c.get(p, 0)
        d = pr_d.get(p, 0) + pr_d.get(alias, 0) if alias else pr_d.get(p, 0)
        if c >= 1.5 or d >= 1.5:
            count(f"Kata ganti {p} per 1.000", c, d, k)
    for key, name in STANCE_SHOWN:
        count(f"{name} per 1.000 kata", cs[f"{key}_per_1000"], ds[f"{key}_per_1000"], k)
    rel("Kata per paragraf", cpg["words_mean"], dpg["words_mean"], 0.3)
    rel("Kalimat per paragraf", cpg["sentences_mean"], dpg["sentences_mean"], 0.3)
    pct("Paragraf berdialog", cpg["dialogue_pct"], dpg["dialogue_pct"])
    if cpg.get("lexical_chain_overlap") is not None and dpg.get("lexical_chain_overlap") is not None:
        rel("Rantai leksikal antar-kalimat", cpg["lexical_chain_overlap"], dpg["lexical_chain_overlap"], 0.3)
    return rows


def features(p):
    r, s, c, pg = p["rhythm"], p["stance"], p["conjunctions"], p["paragraphs"]
    f = {"sentences": r["sentences_per_1000"], "word_len": r["mean_word_length"] * 10,
         "commas": r["commas_per_100"] * 10, "english": r["english_tokens_per_100"] * 10,
         "conj_initial": c["sentence_initial_per_1000"], "para_words": pg["words_mean"],
         "para_sents": pg["sentences_mean"], "dialogue": pg["dialogue_pct"]}
    for cat, v in c["by_category_per_1000"].items():
        f["conj_" + cat] = v
    for key in ["questions", "exclamations", "hedges", "boosters", "interjections", "opinion_markers"]:
        f[key] = s[f"{key}_per_1000"]
    pr = s["pronouns_per_1000"]
    for name in ["saya", "aku", "kita", "kamu", "dia", "mereka"]:
        f["pr_" + name] = pr.get(name, 0) + (pr.get("ia", 0) if name == "dia" else 0)
    f["pr_lo_gue"] = sum(pr.get(w, 0) for w in ["lo", "lu", "gue", "gua"])
    return f


def distances(profiles, order):
    """Relative log distance with per-feature smoothing = half the mean over the corpus profiles."""
    F = {g: features(profiles[g]) for g in order}
    corpora = [g for g in order if not g.startswith("__")]
    keys = sorted({k for g in order for k in F[g]})
    for g in order:
        F[g] = {k: F[g].get(k, 0) for k in keys}
    eps = {}
    for key in keys:
        vals = [F[g][key] for g in corpora] or [F[order[0]][key]]
        eps[key] = 0.5 * (sum(vals) / len(vals)) + 0.05
    D = {}
    for a in order:
        for b in order:
            if a == b or (a.startswith("__") and b.startswith("__")):
                continue
            D[(a, b)] = sum(abs(math.log((F[a][k] + eps[k]) / (F[b][k] + eps[k]))) for k in eps) / len(eps)
    return D


def fmt_status(s):
    return {"di dalam": "✓ di dalam", "di atas": "↑ di atas", "di bawah": "↓ di bawah",
            "sesuai": "✓ sesuai", "lebih tinggi": "↑ lebih tinggi", "lebih rendah": "↓ lebih rendah"}[s]


CSS = '''
@page { size: A4 portrait; margin: 13mm 13mm 12mm 13mm; @bottom-right { content: "compare_draft.py · preset-suara"; font: 7.5pt "Helvetica Neue"; color:#9ca3af; } }
body { font-family: "Charter", "Georgia", serif; font-size: 9pt; color: #111827; line-height: 1.4; }
h1 { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 17pt; margin: 0 0 1mm 0; letter-spacing: -0.2pt; }
h2 { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 12pt; margin: 6mm 0 2mm 0; border-bottom: 1pt solid #111827; padding-bottom: 1mm; page-break-after: avoid; }
h3 { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 9pt; margin: 3mm 0 1mm 0; color:#374151; page-break-after: avoid; }
.sub { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 8pt; color: #6b7280; margin: 0 0 3mm 0; }
table { width: 100%; border-collapse: collapse; font-family: "Helvetica Neue", Arial, sans-serif; font-size: 7.8pt; page-break-inside: avoid; }
th, td { padding: 0.9mm 2mm; border-bottom: .4pt solid #e5e7eb; text-align: left; vertical-align: top; }
th { color: #6b7280; font-weight: 500; text-transform: uppercase; letter-spacing: .3pt; font-size: 6.8pt; }
td.num, th.num { text-align: right; } td.ok { color: #047857; } td.up { color: #b4532a; } td.down { color: #1d4ed8; }
.note { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 7.3pt; color: #6b7280; margin-top: 1.5mm; }
.cols2 { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; } .draft h3 { margin-top: 0; } .draft p { font-size: 8pt; margin: 0 0 1.8mm 0; }
.pagebreak { page-break-before: always; } .best { font-weight: 700; }
'''


def build_pdf(a, results, corpus_order, D, texts):
    import html
    esc = lambda x: html.escape(str(x))
    parts = []
    # ringkasan
    head = ["Draf", "Kata", "Kalimat", "Rerata (rentang)", "≤10 kata % (rentang)", "Band", "Profil", "Korpus terdekat"]
    body = ""
    for r in results:
        b = r["band"]
        p = r["profile"]
        rer = next(x for x in b if x["metric"].startswith("Rerata"))["corpus"]
        pe = next(x for x in b if x["metric"].startswith("Kalimat ≤10"))["corpus"]
        inb = sum(1 for x in b if x["status"] == "di dalam")
        ses = sum(1 for x in p if x["status"] == "sesuai")
        near = min(corpus_order, key=lambda g: D[(r["corpus"], g)] if False else D[("__" + r["label"], g)])
        body += (f"<tr><td>{esc(r['label'])}</td><td class='num'>{r['row']['kata']}</td><td class='num'>{r['row']['kalimat']}</td>"
                 f"<td class='num'>{r['row']['rerata']:.1f} ({rer})</td><td class='num'>{r['row']['pendek_pct']:.0f} ({pe})</td>"
                 f"<td class='num'>{inb}/{len(b)}</td><td class='num'>{ses}/{len(p)}</td><td>{esc(near)}</td></tr>")
    parts.append(f"<h2>Ringkasan</h2><table><tr>{''.join('<th>' + h + '</th>' for h in head)}</tr>{body}</table>")
    # jarak
    def matrix(rows_order, title, keyfn):
        h = f"<h3>{esc(title)}</h3><table><tr><th></th>" + "".join(f"<th class='num'>{esc(g)}</th>" for g in corpus_order) + "</tr>"
        for r in rows_order:
            vals = {g: keyfn(r, g) for g in corpus_order}
            best = min(vals, key=vals.get)
            h += f"<tr><td>{esc(r)}</td>" + "".join(
                f"<td class='num{' best' if g == best else ''}'>{vals[g]:.3f}</td>" for g in corpus_order) + "</tr>"
        return h + "</table>"
    parts.append(matrix(corpus_order, "Jarak antar-korpus (pembanding)", lambda r, g: D[(r, g)] if r != g else 0.0))
    parts.append(matrix([r["label"] for r in results], "Jarak draf ke tiap korpus (relatif; makin kecil makin dekat)",
                        lambda r, g: D[("__" + r, g)]))
    parts.append('<p class="note">Jarak = rata-rata selisih logaritmik atas 28 fitur profil (kata tugas, konjungsi, sikap, paragraf, ritme), dihaluskan per fitur. Satu draf pendek: indikatif, bukan uji signifikansi. Band: min–median–maks dari tulisan korpus ≥400 kata; "di dalam" berarti draf jatuh di antara tulisan pemilik sendiri. Profil: hitungan dinilai dengan rentang Poisson 95% untuk panjang draf; rerata dengan toleransi relatif; persen dengan ±20 poin.</p>')
    # per draf
    for i, r in enumerate(results):
        s = f"<div class='pagebreak'></div><h2>{esc(r['label'])} · terhadap {esc(r['corpus'])}</h2>"
        s += f"<p class='sub'>{r['row']['kata']} kata, {r['row']['kalimat']} kalimat, {r['dprofile']['paragraphs']['count']} paragraf. Korpus: {r['n_docs']} tulisan ≥400 kata.</p>"
        s += "<h3>Band (metrik per dokumen)</h3><table><tr><th>Metrik</th><th class='num'>Korpus min – median – maks</th><th class='num'>Draf</th><th>Status</th></tr>"
        for x in r["band"]:
            cls = "ok" if x["status"] == "di dalam" else ("up" if x["status"] == "di atas" else "down")
            s += f"<tr><td>{esc(x['metric'])}</td><td class='num'>{esc(x['corpus'])}</td><td class='num'>{esc(x['draft'])}</td><td class='{cls}'>{fmt_status(x['status'])}</td></tr>"
        s += "</table><h3>Profil (tingkat pemakaian)</h3><table><tr><th>Metrik</th><th class='num'>Korpus</th><th class='num'>Draf</th><th>Status</th><th class='num'>z</th></tr>"
        for x in r["profile"]:
            cls = "ok" if x["status"] == "sesuai" else ("up" if x["status"] == "lebih tinggi" else "down")
            zcell = "" if x["z"] is None else f"{x['z']:g}"
            s += (f"<tr><td>{esc(x['metric'])}</td><td class='num'>{esc(x['corpus'])}</td><td class='num'>{esc(x['draft'])}</td>"
                  f"<td class='{cls}'>{fmt_status(x['status'])}</td><td class='num'>{zcell}</td></tr>")
        s += "</table>"
        parts.append(s)
    if texts:
        t = "<div class='pagebreak'></div><h2>Teks draf</h2><div class='cols2'>"
        for r in results:
            paras = "".join(f"<p>{esc(p.strip())}</p>" for p in r["text"].split("\n") if p.strip())
            t += f"<div class='draft'><h3>{esc(r['label'])}</h3>{paras}</div>"
        parts.append(t + "</div>")
    sub = " · ".join(f"{g}: {results[0]['cprofile'][g]['files']} tulisan" if False else f"{g}" for g in corpus_order)
    doc = f'<!doctype html><html lang="id"><head><meta charset="utf-8"><style>{CSS}</style></head><body><h1>{esc(a.title)}</h1><p class="sub">{esc(a.subtitle)}</p>{"".join(parts)}</body></html>'
    from weasyprint import HTML
    HTML(string=doc, base_url=a.pdf and (a.pdf.rsplit("/", 1)[0] or ".")).write_pdf(a.pdf)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus-csv", required=True)
    ap.add_argument("--corpus-profile", required=True)
    ap.add_argument("--draft", action="append", required=True, help="LABEL=CORPUS_GROUP:FILE (repeatable)")
    ap.add_argument("--band-min-words", type=int, default=400)
    ap.add_argument("--out")
    ap.add_argument("--pdf")
    ap.add_argument("--title", default="Draf terhadap korpus")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--texts", action="store_true", help="append the draft texts to the PDF")
    a = ap.parse_args()
    for name in ("corpus_csv", "corpus_profile", "out", "pdf"):
        if getattr(a, name):
            setattr(a, name, os.path.expanduser(getattr(a, name)))

    with open(a.corpus_csv, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for key in ["kata", "kalimat", "adalah", "pendek_lepas", "triplet", "dash", "sangkal", "merupakan"]:
            r[key] = int(float(r[key] or 0))
        for key in ["rerata", "sd", "pendek_pct", "panjang_pct", "konektor", "verba_ringan", "merupakan_per_1000", "enum_seperti", "pemadat"]:
            r[key] = float(r[key] or 0)
    cprof = json.load(open(a.corpus_profile, encoding="utf-8"))
    corpus_order = [g for g in cprof]

    bands, n_docs = {}, {}
    for g in corpus_order:
        full = [r for r in rows if r["group"] == g and not r["note"] and r["kata"] >= a.band_min_words]
        if len(full) < 3:
            full = [r for r in rows if r["group"] == g and not r["note"]]
        bands[g], n_docs[g] = corpus_band(full), len(full)

    results = []
    for spec in a.draft:
        label, rest = spec.split("=", 1)
        group, path = rest.rsplit(":", 1)
        if group not in cprof:
            sys.exit(f"{group!r} is not a group in the profile JSON")
        row, text = mc.measure_file(os.path.expanduser(path), label)
        if row is None:
            sys.exit(f"{path}: nothing to measure")
        if row["note"]:
            sys.exit(f"{path}: {row['kalimat']} kalimat, terlalu pendek untuk diukur (minimal 8; puisi juga tidak bisa)")
        dprof = mc.profile_texts([text])
        results.append({"label": label, "corpus": group, "row": row, "text": text,
                        "dprofile": dprof, "cprofile": cprof, "n_docs": n_docs[group],
                        "band": band_rows(bands[group], row), "profile": profile_rows(cprof[group], dprof)})

    allp = dict(cprof)
    for r in results:
        allp["__" + r["label"]] = r["dprofile"]
    D = distances(allp, corpus_order + ["__" + r["label"] for r in results])
    for r in results:
        r["distance"] = {g: round(D[("__" + r["label"], g)], 4) for g in corpus_order}
        r["nearest"] = min(r["distance"], key=r["distance"].get) if len(corpus_order) > 1 else None

    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump([{k: v for k, v in r.items() if not k.endswith("profile") or k in ("band", "profile")} for r in results], fh, ensure_ascii=False, indent=1)
    for r in results:
        b_in = sum(1 for x in r["band"] if x["status"] == "di dalam")
        p_ok = sum(1 for x in r["profile"] if x["status"] == "sesuai")
        near = r["nearest"] or "tidak bisa dinilai, hanya ada satu korpus"
        print(f"{r['label']:14s} {r['row']['kata']:4d} kata  terdekat: {near}  profil {p_ok}/{len(r['profile'])} sesuai  band {b_in}/{len(r['band'])} di dalam")
        if r["nearest"]:
            print("   jarak  " + "  ".join(f"{g} {d:.2f}" for g, d in sorted(r["distance"].items(), key=lambda kv: kv[1])))
            if r["nearest"] != r["corpus"]:
                print(f"   jarak  PERIKSA: tujuan {r['corpus']}, terdekat {r['nearest']}")
        for x in r["profile"]:
            if x["status"] != "sesuai":
                print(f"   profil {x['metric']:40s} korpus {x['corpus']:>18s}  draf {x['draft']:>28s}  {x['status']}")
        for x in r["band"]:
            if x["status"] != "di dalam":
                print(f"   band   {x['metric']:40s} korpus {x['corpus']:>18s}  draf {x['draft']:>6s}  {x['status']}")
    if a.pdf:
        build_pdf(a, results, corpus_order, D, a.texts)
        print("PDF:", a.pdf)


if __name__ == "__main__":
    main()
