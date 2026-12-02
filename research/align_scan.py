"""Match each Sefaria paragraph of Iggeret Kanaut to a page of the IA scan
(ovetsteshuvothar008800, Leipzig 1859) by OCR word overlap.
Output: align_scan.csv (one row per Sefaria paragraph)."""
import sys, json, re, csv
sys.stdout.reconfigure(encoding="utf-8")
HERE = r"C:\Users\ezrab\Ezra Brandt\Claude\judaica\iggerot-kenaot\research"
SRC = r"C:\Users\ezrab\Ezra Brandt\Claude\judaica\corpora\sefaria\Responsa\Iggerot HaRambam.json"

def norm(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[\u0591-\u05C7]", "", s)
    s = re.sub(r"[ךםןףץ]", lambda m: "כמנפצ"["ךםןףץ".index(m.group())], s)
    s = re.sub(r"[^\u05D0-\u05EA ]", " ", s)
    return [w for w in s.split() if len(w) > 1]

raw = json.load(open(HERE + r"\ia_pages.json", encoding="utf-8"))
if isinstance(raw, str):
    raw = json.loads(raw)
pages = raw["pages"]
pn = {l: (p, c) for l, p, c in (raw.get("pn") or [])}
page_words = [norm(p["text"]) for p in pages]

def ngrams(ws, n=3):
    return {" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)}

page_ng = [ngrams(w) for w in page_words]
paras = json.load(open(SRC, encoding="utf-8"))["text"]["Iggeret Kanaut"]
rows = []
last = 0
for i, p in enumerate(paras):
    ws = norm(p)
    head = ngrams(ws[:40])
    tail = ngrams(ws[-40:])
    allg = ngrams(ws)
    def best(g):
        if not g:
            return (None, 0)
        sc = [(len(g & page_ng[k]) / len(g), k) for k in range(len(pages))]
        s, k = max(sc)
        return (k, round(s, 2))
    hk, hs = best(head)
    tk, ts = best(tail)
    # coverage: share of the paragraph's trigrams found on any page in hk..tk (+1)
    if hk is not None and tk is not None and allg:
        lo, hi = min(hk, tk), max(hk, tk) + 1
        found = set().union(*page_ng[lo:hi + 1]) if hi >= lo else set()
        cov = round(len(allg & found) / len(allg), 2)
    else:
        cov = ""
    rows.append({"sefaria_para": i, "sefaria_words": len(ws), "scan_leaf_start": hk, "start_score": hs,
                 "scan_leaf_end": tk, "end_score": ts, "trigram_coverage": cov,
                 "scan_printed_page_guess": pn.get(hk, ("", ""))[0] if hk is not None else "",
                 "sefaria_incipit": re.sub(r"<[^>]+>", "", p)[:60]})
with open(HERE + r"\align_scan.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
seq = [r["scan_leaf_start"] for r in rows if r["start_score"] and r["start_score"] >= 0.2]
print("pages in scan:", len(pages))
print("leaf range of matches:", min(seq), max(seq))
back = [(rows[j]["sefaria_para"], rows[j - 1]["scan_leaf_start"], rows[j]["scan_leaf_start"])
        for j in range(1, len(rows))
        if rows[j]["start_score"] and rows[j]["start_score"] >= 0.2 and rows[j - 1]["start_score"] and rows[j - 1]["start_score"] >= 0.2
        and rows[j]["scan_leaf_start"] < rows[j - 1]["scan_leaf_start"]]
print("order breaks:", back)
weak = [(r["sefaria_para"], r["start_score"], r["sefaria_words"]) for r in rows if (r["start_score"] or 0) < 0.2]
print("weak matches (para, score, words):", weak)
lowcov = [(r["sefaria_para"], r["trigram_coverage"]) for r in rows if r["trigram_coverage"] != "" and r["trigram_coverage"] < 0.5 and r["sefaria_words"] > 30]
print("low coverage long paras:", lowcov)
