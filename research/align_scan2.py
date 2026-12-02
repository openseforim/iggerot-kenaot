"""Second pass: match Sefaria paragraphs to IA scan leaves with letter classes,
because part 3 of the 1859 print is in Rashi script and Tesseract confuses letters."""
import sys, json, re, csv
sys.stdout.reconfigure(encoding="utf-8")
HERE = r"C:\Users\ezrab\Ezra Brandt\Claude\judaica\iggerot-kenaot\research"
SRC = r"C:\Users\ezrab\Ezra Brandt\Claude\judaica\corpora\sefaria\Responsa\Iggerot HaRambam.json"
CLS = {}
for grp, rep in [("החסםת", "ס"), ("א5", ""), ("דר", "ד"), ("בכ", "כ"), ("וזין", "ו"), ("טע", "ט"), ("ךכ", "כ"), ("ןנ", "נ"), ("ףפ", "פ"), ("ץצ", "צ"), ("גנ", "נ"), ("לל", "ל")]:
    for c in grp: CLS[c] = rep
def red(s):
    s = re.sub(r"<[^>]+>", " ", s); s = re.sub(r"[\u0591-\u05C7]", "", s)
    s = "".join(CLS.get(c, c) for c in s if "\u05D0" <= c <= "\u05EA" or c == "5")
    return s
def grams(s, n=5): return {s[i:i+n] for i in range(len(s)-n+1)}
d = json.load(open(HERE + r"\ia_pages.json", encoding="utf-8"))
P0, P1 = 250, len(d["pages"])
pg = {k: grams(red(d["pages"][k]["text"])) for k in range(P0, P1)}
paras = json.load(open(SRC, encoding="utf-8"))["text"]["Iggeret Kanaut"]
rows = []
for i, p in enumerate(paras):
    s = red(p)
    def best(chunk):
        g = grams(chunk)
        if len(g) < 8: return ("", 0)
        sc = max((len(g & pg[k]) / len(g), k) for k in pg)
        return (sc[1], round(sc[0], 2))
    hk, hs = best(s[:150]); tk, ts = best(s[-150:])
    rows.append(dict(sefaria_para=i, chars=len(s), leaf_start=hk, start_score=hs, leaf_end=tk, end_score=ts,
                     incipit=re.sub(r"<[^>]+>", "", p)[:50]))
with open(HERE + r"\align_scan2.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
good = [r for r in rows if r["start_score"] >= 0.3]
print("good matches:", len(good), "of", len(rows), "| leaves", min(r["leaf_start"] for r in good), "-", max(r["leaf_end"] or 0 for r in good))
prev = None
for r in rows:
    flag = ""
    if r["start_score"] >= 0.3:
        if prev is not None and r["leaf_start"] < prev: flag = "  <-- ORDER BACK"
        prev = r["leaf_end"] if r["end_score"] >= 0.3 else r["leaf_start"]
    print(f'§{r["sefaria_para"]:3} {r["chars"]:5} leaf {r["leaf_start"]}..{r["leaf_end"]} ({r["start_score"]},{r["end_score"]}){flag} {r["incipit"][:30]}')
