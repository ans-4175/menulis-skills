#!/usr/bin/env python3
"""Measure corpus folders with metrik.py (from humanizer-indonesia, MIT; upstream filename kept)
and build a voice profile per group (diction, connectors, paragraphs, stance, rhythm).

Usage:
    python3 scripts/measure_corpus.py --group "Ans=~/corpus/blogspot:2012-01-01:2015-12-31" \
        --group "Other=~/corpus/other" --out hasil.csv --profile-out profil.json

Each --group is LABEL=FOLDER[:FROM[:TO]]; LABEL is free text, FOLDER is scanned recursively for *.md,
FROM/TO are optional date bounds matched against the file name's leading YYYY-MM-DD.
Files under a folder named `_excluded` (or `_dikecualikan`) are skipped. YAML frontmatter is removed first.
Output: one CSV row per file, a min/median/max summary per group (the raw material for a band), and,
when --profile-out is given, a JSON profile per group: function-word and content-word frequencies,
keywords against the other groups, conjunction categories (Halliday & Hasan), paragraph shape,
stance words, and rhythm extras.
"""
import argparse
import csv
import glob
import json
import math
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import metrik  # noqa: E402

COLUMNS = ["rerata", "sd", "pendek_pct", "panjang_pct", "koordinasi", "konektor",
           "verba_ringan", "merupakan_per_1000", "enum_seperti", "pemadat"]
SUMMARY = ["rerata", "sd", "pendek_pct", "panjang_pct", "konektor", "verba_ringan",
           "merupakan_per_1000", "enum_seperti", "pemadat"]
EXCLUDED_DIRS = ("_excluded", "_dikecualikan")

# ---------------------------------------------------------------------------
# Word lists (Indonesian). Long on purpose; they are candidate sets for counting, not rules.
# Extend freely: add a word to the list, rerun, compare.
# ---------------------------------------------------------------------------
FUNCTION_WORDS = {
    "pronoun": """saya aku ku kau kamu engkau anda gue gua lo lu elo elu ente antum sampean sampyan samyan beta kito
        kite awak kowe awakmu kami kita dia ia beliau mereka sendiri sendirinya siapa apa yang ini itu tersebut tadi
        sini sana situ demikian begitu mana segala sesuatu hal masing-masing keduaanya keduanya salah satu sebagian
        seluruh seluruhnya semua orang""", 
    "preposition": """di ke dari pada kepada untuk dengan oleh tentang dalam atas antara terhadap bagi akan tanpa
        sejak sampai hingga seperti bagaikan ibarat daripada ala per via guna demi sekitar menjelang bersama
        seiring sepanjang selama berdasarkan menurut secara bagai laksana bak layaknya seolah seakan sebagaimana
        selepas luar dalam ke arah ke tengah ke bawah ke atas penghujung menjelang""",
    "negation_quantifier": """tidak tak tiada bukan jangan belum sudah telah sedang masih lagi hanya cuma saja
        semakin makin lebih paling sangat amat semua setiap beberapa banyak sedikit para sang si segala tiap lain
        umum sejumlah segelintir sebagian seluruh keduanya pula pun bahkan hanyalah semata sekadar sepenuhnya
        seluruhnya keduanya sekelompok para""",
    "aux_modal": """adalah ialah merupakan yaitu yakni ada punya memiliki dapat bisa mampu harus perlu mau ingin
        boleh mungkin seharusnya jadi jadilah kelak bakal hendak berusaha mulai selesai suka kerap biasa
        kelakian hanyalah""",
    "particle": """lah kah pun sih dong deh kan kok nih tuh mah aja gitu ya nah lho eh hai hmm wah aduh duh ooh
        dai dah lho toh tseh cih gee cie ciee hayo ayo yaa yii nah lho tuh dehh sihh""",
    "adverb": """juga baru pernah selalu sering jarang kadang biasanya umumnya biasa segera langsung terus tetap
        bahkan hampir cukup agak kurang amat benar sungguh pasti tentu sepertinya kemungkinan rasanya nyaris
        pertama kali akhirnya segera betulan benar-benar justru malah malahan selebihnya sesekali kadangkala
        acap kerap kerap kali sering kali selamanya seumur sambil kembali balik mujur sayang untung untungnya
        celaka ampun mudah-mudahan kalau-kalau jangan-jangan lama lama-lamaan lama-kelamaan sebentar sejenak
        sekarang kini dahulu dulu tadi nanti kelak besok kemarin serta-merta begitu saja lalu""",
    "numeral": """satu dua tiga empat lima enam tujuh delapan sembilan sepuluh sebelas belas puluh ratus ribu juta
        miliar triliun persen pertama kedua ketiga keempat kelima keenam ketujuh kedelapan kesembilan kesepuluh
        setengah sepersekian sepersepuluh sepertiga seperempat separuh berapa keberapa sekian sedemikian
        puluhan ratusan ribuan jutaan miliaran""",
    "discourse_marker": """oke ok okey sip nah lalu kan ya sih khan toh mana dong deh gitu kan ya udah yaudah
        yah udah sudahlah to the point anyway any way inget ingat catatan oh iya oya oh ya ya sudah well literally
        honestly frankly tbh imho imo i mean you know kind of sort of""",
}
FUNCTION_SET = {w for words in FUNCTION_WORDS.values() for w in words.split()}
# Enclitics attach to the preceding word and count as function words on their own.
CLITIC_SUFFIX = {"nya": "pronoun", "lah": "particle", "kah": "particle", "pun": "particle"}
# Proclitics attach to the following verb (kubaca, kaupun, kudengar); split when the remainder is a real word.
PROCLITIC_PREFIX = ("ku", "kau")

CONJUNCTIONS = {
    "additive": ["selain itu", "di samping itu", "lebih jauh", "lebih lanjut", "selanjutnya", "kemudian", "lalu",
                 "lagi pula", "tambahan pula", "bukan itu saja", "lebih-lebih", "apatah lagi", "dan", "serta",
                 "juga", "lagi", "pula", "tambahan", "bahkan", "malah", "apalagi", "ataupun", "atau"],
    "adversative": ["namun demikian", "akan tetapi", "hanya saja", "walau bagaimanapun", "bagaimanapun",
                    "di sisi lain", "di lain pihak", "bertentangan dengan", "sebaliknya", "beda halnya",
                    "tetapi", "tapi", "namun", "padahal", "sedangkan", "melainkan", "kecuali", "walaupun",
                    "walau", "meskipun", "meski", "biarpun", "sungguhpun", "kendatipun", "sayangnya", "hanyalah"],
    "causal": ["oleh karena itu", "oleh sebab itu", "dengan demikian", "berhubung", "karena", "sebab",
               "sehingga", "akibatnya", "hasilnya", "alhasil", "makanya", "jadi", "maka", "asal", "gara-gara",
               "lantaran"],
    "temporal": ["sementara itu", "sebelum", "sesudah", "setelah", "sementara", "saat", "ketika", "hingga",
                 "sampai", "akhirnya", "mulanya", "mulai", "sejak", "selagi", "semenjak", "sambil", "seraya",
                 "begitu", "lantas", "selepas", "sementara itu"],
    "conditional": ["jika", "kalau", "bila", "apabila", "seandainya", "andaikan", "jikalau", "seumpama",
                    "asalkan", "sepanjang"],
    "purpose": ["agar", "supaya", "biar", "guna", "demi"],
    "exception": ["kecuali", "selain", "daripada", "alih-alih", "kecuali bila"],
    "complementizer": ["bahwa"],
}
CONJ_SET = {c.strip() for lst in CONJUNCTIONS.values() for c in lst}

PRONOUNS = ["saya", "aku", "gue", "gua", "kami", "kita", "anda", "kamu", "kau", "lo", "lu", "elo", "elu", "ente",
            "sampean", "beta", "kito", "awak", "kowe", "dia", "ia", "beliau", "mereka"]
HEDGES = ["mungkin", "sepertinya", "kemungkinan", "agak", "agaknya", "cukup", "kurang lebih", "kira-kira",
          "sekitar", "sebenarnya", "rasanya", "nampaknya", "tampaknya", "kelihatannya", "kayaknya", "genapnya",
          "kiranya", "tampak", "kalau tidak salah", "barangkali", "mungkin saja", "seolah", "entah", "entahlah",
          "kuduga", "setahu saya", "setahuku", "sepengetahuan saya", "sejauh ini", "hampir", "nyaris"]
BOOSTERS = ["sangat", "banget", "sekali", "benar-benar", "bener-bener", "beneran", "pasti", "pastilah", "pastinya",
            "tentu", "jelas", "jelasnya", "nyata", "nyatanya", "sungguh", "amat", "betul-betul", "sesungguhnya",
            "memang", "sangatlah", "amatlah", "benar", "sungguh-sungguh", "terlalu", "betapa", "sudah pasti",
            "justru", "super", "parah", "gila", "mutlak", "niscaya"]
# Loose on purpose: interjections are counted as a class, exact spelling does not matter.
INTERJECTIONS = re.compile(
    r"\b(asu+l+|asu+|waduh|duh+|aduh+|aduhai|lho|lo+h|beuh|beuhh|haihata|hade+h|hadeh|hah|hah\?|wow|astaga|ampun|"
    r"ya ampun|ya allah|masyaallah|insyaallah|alhamdulillah|astaghfirullah|hmmm+|hmm|haha+|hehe+|wkwk+|hihi+|lol|fyi|"
    r"btw|weh|wehla|ih|ugh|hufft|huff|oh|ah|eh|hai|ayo|hayo|well|honestly|literally|i mean|you know|damn|shit|"
    r"oh my god|omg|ya ampun|sial|brengsek|tingtong)\b", re.I)
OPINION_MARKERS = ["menurut saya", "menurutku", "menurut saya pribadi", "buat saya", "bagi saya", "kalau saya",
                   "setahu saya", "sepengamatan saya", "buatku", "bagiku", "kalau aku", "di mata saya", "bagi gue",
                   "buat gue", "kalau gue", "menurut gue", "menurutku"]
ENGLISH_FUNCTION = ("the and of to in is that it with for as was on be at by this from or an are not have has i you "
                    "we my your they our its don do does did but if then than so just about into over after all more "
                    "when what which who how why because while still also very really can will would could should may "
                    "might must let was were been being there here some any each which what who ever way thing things "
                    "get got make made me him her us them up out off down only own same so too very").split()
ENGLISH_SET = set(ENGLISH_FUNCTION)

SCENE_OPENERS = re.compile(
    r"^(suatu (sore|pagi|siang|malam|hari)|sore|siang|pagi|malam|dulu|sejak|saat|ketika|kemarin|baru|suatu|hari itu|"
    r"waktu itu|akhir pekan|bulan lalu|tahun lalu|pada (hari|waktu|suatu|tanggal|pagi|siang|sore|malam)|di |ke |dari |"
    r"sampai|hingga|suatu ketika|dahulu|kala|waktu|sebelumnya|setelahnya)\b", re.I)
SIGNOFF = re.compile(r"^(salam|selamat|cheers|sekian|terima kasih|sampai jumpa|wasalam|wassalam|hormat saya|regards)\b"
                     r"|^(salam|selamat)\b.*!$", re.I)
QUOTE = re.compile(r'[“"][^”"]{3,}[”"]')


# ---------------------------------------------------------------------------
# Tokenising
# ---------------------------------------------------------------------------
def strip_frontmatter(text):
    if text.startswith("---"):
        return re.sub(r"^---.*?---\s*", "", text, count=1, flags=re.S)
    return text


def strip_markdown(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"^#+ .*$", " ", text, flags=re.M)
    text = re.sub(r"^[-*] .*$", " ", text, flags=re.M)  # list markers only; keep content
    text = re.sub(r"\*+|_+", " ", text)
    return re.sub(r"https?://\S+", " ", text)


REDEDUP = re.compile(r"([A-Za-z]+)-\1", re.I)


def tokens(text, keep_case=False):
    """Word tokens. Reduplication (kata-kata) collapses to one token; enclitics (-nya, -lah, -kah, -pun)
    are split off; a token keeps its original case only when keep_case=True (used to spot proper nouns)."""
    text = REDEDUP.sub(r"\1", text)
    out = []
    for raw in re.findall(r"[A-Za-z][A-Za-z'\-]*", text):
        w = raw.strip("'-")
        if not w:
            continue
        lw = w.lower()
        for suf, cat in CLITIC_SUFFIX.items():
            if lw.endswith(suf) and len(lw) - len(suf) >= 3 and lw not in FUNCTION_SET and lw not in CONJ_SET:
                base = w[: -len(suf)]
                out.append((base if keep_case else base.lower(), None, raw[:1].isupper()))
                out.append((suf, cat, False))
                break
        else:
            out.append((w if keep_case else lw, None, raw[:1].isupper()))
    return out


PROCLITIC = re.compile(r"(?<![\w-])(ku|kau)([a-z]{4,})(?![\w-])")


def split_proclitics(text, vocab):
    """Turn 'kubaca' into 'ku baca' when 'baca' is a word the corpus uses. Corpus-driven, so 'kubah' stays."""
    def repl(m):
        rest = m.group(2)
        return (m.group(1) + " " + rest) if rest in vocab else m.group(0)
    return PROCLITIC.sub(repl, text)


def tag_function(word):
    if word in CONJ_SET:
        return "conjunction"
    for cat, words in FUNCTION_WORDS.items():
        if word in words.split():
            return cat
    return None


def content_tokens(toks):
    """Content words: 4+ letters, not function words, not English function words. Flagged with proper-noun guess."""
    res = []
    for w, forced, capital in toks:
        if forced is not None or tag_function(w) or len(w) < 4 or w in ENGLISH_SET:
            continue
        res.append((w.lower(), capital))
    return res


def boilerplate_sentences(texts, min_docs=3, frac=0.2):
    """Sentences that recur across many documents (newsletter footers, sign-offs) are genre, not voice."""
    seen = defaultdict(set)
    for i, text in enumerate(texts):
        for s in set(split_sentences(strip_markdown(text))):
            seen[s].add(i)
    threshold = max(min_docs, int(len(texts) * frac))
    return {s for s, docs in seen.items() if len(docs) >= threshold}


def strip_boilerplate(text, boiler):
    if not boiler:
        return text
    out = []
    for para in re.split(r"(\n\s*\n)", text):
        sents = split_sentences(para)
        keep = [s for s in sents if s not in boiler]
        if keep and len(keep) < len(sents):
            out.append(" ".join(keep))
        else:
            out.append(para)
    return "".join(out)


def lemma_for(w, vocab):
    """Corpus-driven lemmatisation: strip a known affix, accept only if the base also occurs in the corpus.
    Keeps 'merah' as 'merah' (no 'rah' in the vocabulary) while grouping 'membaca/bacaan' under 'baca'."""
    if w in vocab:
        return w
    cands = []
    for suf in ("nya", "kan", "an", "i"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            cands.append(w[: -len(suf)])
    bases = []
    for c in cands:
        bases.append(c)
    for b in list(bases):
        if b.startswith(("meng", "meny", "men", "mem", "memper", "me")):
            for pre, alt in (("memper", "per"), ("meng", "k"), ("meng", ""), ("meny", "s"), ("men", "t"),
                             ("men", ""), ("mem", "p"), ("mem", "b"), ("mem", ""), ("me", "")):
                if b.startswith(pre):
                    bases.append(alt + b[len(pre):])
        for pre in ("ber", "ter", "di", "ke", "se", "per", "pe"):
            if b.startswith(pre) and len(b) - len(pre) >= 3:
                bases.append(b[len(pre):])
    for b in bases:
        if b in vocab:
            return b
    return w


def split_sentences(text):
    text = re.sub(r"\b(dkk|dll|dsb|hlm|No|Gambar|Tabel|Pers|nb)\.", r"\1<DOT>", text)
    text = re.sub(r"(\d)[.,](\d)", r"\1<DEC>\2", text)
    parts = []
    for s in re.split(r"(?<=[.!?])\s+|\n+", text):
        s = s.replace("<DOT>", ".").replace("<DEC>", ",").strip()
        if len(s.split()) > 2:
            parts.append(s)
    return parts


def syllables(word):
    return max(1, len(re.findall(r"[aiueo]+", word)))


# ---------------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------------
def profile_texts(texts):
    """Aggregate a profile over a list of plain-text documents (frontmatter already removed)."""
    boiler = boilerplate_sentences(texts)
    P = {"words": 0, "sentences": 0}
    func = defaultdict(Counter)
    content = Counter()
    proper = Counter()
    conj = defaultdict(Counter)
    conj_initial = 0
    pronouns, hedges, boosters, interj, opinion = Counter(), Counter(), Counter(), Counter(), Counter()
    questions = exclamations = 0
    word_len = syl = commas = 0
    eng_tokens = eng_sentences = 0
    para_words, para_sents = [], []
    open_types, close_types = Counter(), Counter()
    dialogue_paras = 0
    chain_overlaps, first_word_repeats, sentence_pairs = [], 0, 0

    for text in texts:
        body = strip_markdown(strip_boilerplate(text, boiler))
        toks = tokens(body)
        P["words"] += len(toks)
        for w, forced, _ in toks:
            cat = forced or tag_function(w)
            if cat and cat != "conjunction":
                func[cat][w] += 1
        for w, capital in content_tokens(toks):
            content[w] += 1
            if capital:
                proper[w] += 1
        word_len += sum(len(w) for w, _, _ in toks)
        syl += sum(syllables(w) for w, _, _ in toks)
        commas += body.count(",")
        low = body.lower()
        for cat, phrases in CONJUNCTIONS.items():
            for ph in phrases:
                n = len(re.findall(r"(?<![\w-])" + re.escape(ph) + r"(?![\w-])", low))
                if n:
                    conj[cat][ph] += n
        for w in PRONOUNS:
            pronouns[w] += sum(1 for t, _, _ in toks if t == w)
        for w in HEDGES:
            hedges[w.split()[0]] += len(re.findall(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", low))
        for w in BOOSTERS:
            boosters[w.split()[0]] += len(re.findall(r"(?<![\w-])" + re.escape(w) + r"(?![\w-])", low))
        for m in INTERJECTIONS.findall(low):
            interj[m[:6]] += 1
        eng_tokens += sum(1 for t, _, _ in toks if t in ENGLISH_SET)
        for para in re.split(r"\n\s*\n", body):
            para = para.strip()
            if len(para.split()) < 3:
                continue
            sents = split_sentences(para)
            if not sents:
                continue
            para_words.append(len(para.split()))
            para_sents.append(len(sents))
            P["sentences"] += len(sents)
            first, last = sents[0], sents[-1]
            open_types[classify_opening(para, first)] += 1
            close_types[classify_closing(last, para)] += 1
            if QUOTE.search(para):
                dialogue_paras += 1
            for s in sents:
                if s.rstrip().endswith("?"):
                    questions += 1
                elif s.rstrip().endswith("!"):
                    exclamations += 1
                st = tokens(s)
                if sum(1 for t, _, _ in st if t in ENGLISH_SET) >= 3 and sum(1 for t, _, _ in st if t in FUNCTION_SET) < 3:
                    eng_sentences += 1
                if re.match(r"^(selain itu|namun demikian|di sisi lain|oleh karena itu|dengan demikian|lebih lanjut|"
                            r"sementara itu|akan tetapi|oleh sebab itu|walaupun demikian|lalu|kemudian|maka|jadi|tapi|"
                            r"namun|tetapi|sebaliknya|nyatanya|lantas|maka|alhasil|padahal|sedangkan)\b", s.lower()):
                    conj_initial += 1
            for a, b in zip(sents, sents[1:]):
                wa = {w for w, _ in content_tokens(tokens(a))}
                wb = {w for w, _ in content_tokens(tokens(b))}
                if wa and wb:
                    chain_overlaps.append(len(wa & wb) / min(len(wa), len(wb)))
                    tb = tokens(b)
                    if tb and tb[0][0] in wa:
                        first_word_repeats += 1
                    sentence_pairs += 1

    W = max(P["words"], 1)
    k = 1000.0 / W
    paras = len(para_words)
    vocab = {w for w, c in content.items() if c >= 3}
    # second pass: proclitic forms found against the corpus vocabulary (kubaca -> ku baca)
    pro = Counter()
    for text in texts:
        body = strip_markdown(text).lower()
        for m in PROCLITIC.finditer(body):
            if m.group(2) in vocab:
                pro[m.group(1)] += 1
    for w, c in pro.items():
        pronouns[w] += c
    for text in texts:
        body = strip_markdown(strip_boilerplate(text, boiler))
        for w in OPINION_MARKERS:
            if w in body.lower():
                opinion[w] += body.lower().count(w)
    families = Counter()
    for w, c in content.items():
        if w in proper and proper[w] >= 0.6 * c:
            continue  # mostly capitalised: a name, not diction
        families[lemma_for(w, vocab)] += c

    def rate(counter, scale=1000):
        return {w: round(c * scale / W, 2) for w, c in counter.most_common()}

    return {
        "files": len(texts),
        "words": P["words"],
        "boilerplate_sentences_removed": len(boiler),
        "function_words": {cat: rate(c) for cat, c in func.items()},
        "function_total_per_1000": round(sum(sum(c.values()) for c in func.values()) * k, 1),
        "content_top": [{"w": w, "n": c, "per_1000": round(c * k, 2)} for w, c in families.most_common(40)],
        "conjunctions": {
            "by_category_per_1000": {cat: round(sum(c.values()) * k, 2) for cat, c in conj.items()},
            "top": {cat: [{"c": w, "n": n, "per_1000": round(n * k, 2)} for w, n in c.most_common(8)]
                    for cat, c in conj.items()},
            "sentence_initial_per_1000": round(conj_initial * k, 2),
        },
        "stance": {
            "pronouns_per_1000": rate(pronouns),
            "questions_per_1000": round(questions * k, 2),
            "exclamations_per_1000": round(exclamations * k, 2),
            "hedges_per_1000": round(sum(hedges.values()) * k, 2),
            "boosters_per_1000": round(sum(boosters.values()) * k, 2),
            "interjections_per_1000": round(sum(interj.values()) * k, 2),
            "hedge_top": rate(hedges), "booster_top": rate(boosters), "interjection_top": rate(interj),
            "opinion_markers_per_1000": round(sum(opinion.values()) * k, 2), "opinion_top": rate(opinion),
        },
        "rhythm": {
            "mean_word_length": round(word_len / W, 2),
            "syllables_per_word": round(syl / W, 2),
            "commas_per_100": round(commas * 100 / W, 2),
            "english_tokens_per_100": round(eng_tokens * 100 / W, 2),
            "english_sentences_pct": round(eng_sentences * 100 / max(P["sentences"], 1), 1),
            "sentences_per_1000": round(P["sentences"] * k, 1),
        },
        "paragraphs": {
            "count": paras,
            "words_mean": round(statistics.mean(para_words), 1) if paras else 0,
            "words_sd": round(statistics.pstdev(para_words), 1) if paras > 1 else 0,
            "sentences_mean": round(statistics.mean(para_sents), 1) if paras else 0,
            "opening_pct": {t: round(c * 100 / paras, 1) for t, c in open_types.most_common()},
            "closing_pct": {t: round(c * 100 / paras, 1) for t, c in close_types.most_common()},
            "dialogue_pct": round(dialogue_paras * 100 / max(paras, 1), 1),
            "lexical_chain_overlap": round(statistics.mean(chain_overlaps), 2) if chain_overlaps else None,
            "first_word_from_previous_pct": round(first_word_repeats * 100 / max(sentence_pairs, 1), 1),
        },
        "_content_counter": families,
        "_words": P["words"],
    }


def classify_opening(para, first):
    if first.rstrip().endswith("?"):
        return "pertanyaan"
    if para[:1] in '“"‘\'' :
        return "dialog"
    if re.match(r"^(saya|aku|gue|kami|kita)\b", first.lower()):
        return "orang pertama"
    if SCENE_OPENERS.match(first.lower()):
        return "adegan"
    if re.search(r"\b(adalah|merupakan|ialah|bukan|harus|perlu|tidak)\b", first.lower()):
        return "klaim"
    return "pernyataan"


def classify_closing(last, para):
    s = last.strip()
    if s.endswith("?"):
        return "pertanyaan"
    if SIGNOFF.search(s):
        return "salam"
    if s.endswith(("”", '"')) and QUOTE.search(s):
        return "dialog"
    if len(s.rstrip(".!?").split()) <= 7:
        return "pukulan pendek"
    return "pernyataan"


def keywords(profiles):
    """Log-likelihood keywords of each group against the pool of the other groups (Dunning 1993)."""
    names = list(profiles)
    if len(names) < 2:
        return
    totals = {n: sum(profiles[n]["_content_counter"].values()) for n in names}
    for n in names:
        others = [m for m in names if m != n]
        pool = Counter()
        for m in others:
            pool.update(profiles[m]["_content_counter"])
        c, d = totals[n], sum(totals[m] for m in others)
        rows = []
        for w, a in profiles[n]["_content_counter"].items():
            b = pool.get(w, 0)
            if a + b < 4:
                continue
            e1 = c * (a + b) / (c + d) or 1e-9
            e2 = d * (a + b) / (c + d) or 1e-9
            ll = 2 * ((a * math.log(a / e1) if a else 0) + (b * math.log(b / e2) if b else 0))
            over = (a / c) > (b / d) if b else True
            rows.append({"w": w, "n": a, "others": b, "per_1000": round(a * 1000 / c, 2), "ll": round(ll, 1),
                         "overused": over})
        profiles[n]["keywords_overused"] = sorted([r for r in rows if r["overused"]], key=lambda r: -r["ll"])[:25]
        profiles[n]["keywords_underused"] = sorted([r for r in rows if not r["overused"]], key=lambda r: -r["ll"])[:15]


def print_profile(p):
    def top(d, n=8):
        return ", ".join(f"{w} {v}" for w, v in list(d.items())[:n]) if isinstance(d, dict) else ""
    print(f"  boilerplate dibuang: {p['boilerplate_sentences_removed']} kalimat | kata tugas/1000: {p['function_total_per_1000']} | kalimat/1000: {p['rhythm']['sentences_per_1000']} | "
          f"panjang kata: {p['rhythm']['mean_word_length']} | suku kata/kata: {p['rhythm']['syllables_per_word']} | "
          f"koma/100: {p['rhythm']['commas_per_100']} | Inggris/100: {p['rhythm']['english_tokens_per_100']}")
    print(f"  konjungsi/1000: {p['conjunctions']['by_category_per_1000']} | awal kalimat: "
          f"{p['conjunctions']['sentence_initial_per_1000']}")
    ct = p["conjunctions"]["top"]
    fmt = lambda cat: ", ".join(f"{r['c']} {r['per_1000']}" for r in ct.get(cat, [])[:4])
    print(f"  konjungsi teratas: adversatif [{fmt('adversative')}] kausal [{fmt('causal')}] "
          f"temporal [{fmt('temporal')}] kondisional [{fmt('conditional')}]")
    pg = p["paragraphs"]
    print(f"  paragraf: {pg['count']} | kata {pg['words_mean']}±{pg['words_sd']} | kalimat {pg['sentences_mean']} | "
          f"dialog {pg['dialogue_pct']}% | rantai leksikal {pg['lexical_chain_overlap']}")
    print(f"  pembuka: {pg['opening_pct']}")
    print(f"  penutup: {pg['closing_pct']}")
    st = p["stance"]
    print(f"  kata ganti: {top(st['pronouns_per_1000'], 6)} | pertanyaan {st['questions_per_1000']} | "
          f"seruan {st['exclamations_per_1000']} | hedge {st['hedges_per_1000']} | booster {st['boosters_per_1000']} | "
          f"interjeksi {st['interjections_per_1000']} {top(st['interjection_top'], 4)}")
    print(f"  penanda opini: {st.get('opinion_markers_per_1000', 0)} {top(st.get('opinion_top', {}), 4)}")
    print(f"  kata isi teratas: {', '.join(r['w'] for r in p['content_top'][:15])}")
    if p.get("keywords_overused"):
        print(f"  kata khas (vs kelompok lain): {', '.join(r['w'] for r in p['keywords_overused'][:15])}")
        print(f"  dihindari (vs kelompok lain): {', '.join(r['w'] for r in p['keywords_underused'][:10])}")


# ---------------------------------------------------------------------------
# Measurement (band)
# ---------------------------------------------------------------------------
def measure_file(path, label):
    text = strip_frontmatter(open(path, encoding="utf-8").read())
    m = metrik.ukur(text)
    if not m:
        return None, text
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
    return row, text


def parse_group(spec):
    label, _, rest = spec.partition("=")
    folder, _, date_range = rest.partition(":")
    bounds = date_range.split(":") if date_range else []
    date_from = bounds[0] if bounds else ""
    date_to = bounds[1] if len(bounds) > 1 else "9999"
    return label, os.path.expanduser(folder), date_from, date_to


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--group", action="append", required=True,
                    help="LABEL=FOLDER[:FROM[:TO]] (repeatable); dates match the file name prefix YYYY-MM-DD")
    ap.add_argument("--min-words", type=int, default=150)
    ap.add_argument("--out", default="calibrasi/hasil-metrik.csv")
    ap.add_argument("--profile-out", help="write a JSON voice profile per group to this path and print it")
    a = ap.parse_args()

    rows, texts_by_group = [], defaultdict(list)
    for g in a.group:
        label, folder, d_from, d_to = parse_group(g)
        files = sorted(glob.glob(f"{folder}/**/*.md", recursive=True))
        files = [f for f in files if not any(d in f for d in EXCLUDED_DIRS)
                 and d_from <= os.path.basename(f)[:10] <= d_to]
        for f in files:
            r, text = measure_file(f, label)
            if r and r["kata"] >= a.min_words:
                rows.append(r)
                texts_by_group[label].append(strip_frontmatter(text))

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
    groups = list(dict.fromkeys(r["group"] for r in rows))
    for label in groups:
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

    if a.profile_out:
        profiles = {label: profile_texts(texts_by_group[label]) for label in groups}
        keywords(profiles)
        os.makedirs(os.path.dirname(a.profile_out) or ".", exist_ok=True)
        with open(a.profile_out, "w", encoding="utf-8") as fh:
            json.dump(profiles, fh, ensure_ascii=False, indent=1)
        print(f"\nPROFIL ({a.profile_out})")
        for label in groups:
            print(f"\n== {label} ==")
            print_profile(profiles[label])


if __name__ == "__main__":
    main()
