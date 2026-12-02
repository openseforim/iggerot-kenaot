"""Where each page of the 1859 print (IA scan leaves 257-304) starts in the rows of the reader.

The OCR of part 3 (Rashi type, two columns) is poor and mixes the columns, so the page is located by votes:
letter-class 6-grams of the page that occur once in the whole text give positions; the page's span is the dense
cluster of these positions, and its start is a low percentile of the cluster.

  py -3.13 -I scripts/page_starts.py   -> data/page_starts.json {leaf: [unit, row index in unit, global row]}"""
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
CLS = {}
for grp, rep in [("החסםת", "ס"), ("א5", ""), ("דר", "ד"), ("בכך", "כ"), ("וזין", "ו"), ("טע", "ט"), ("ןנג", "נ"),
                 ("ףפ", "פ"), ("ץצ", "צ")]:
    for c in grp:
        CLS[c] = rep
N = 6


def red(s):
    s = re.sub(r"[֑-ׇ]", "", s)
    return "".join(CLS.get(c, c) for c in s if "א" <= c <= "ת" or c == "5")


def main():
    units = json.loads((ROOT / "data" / "units.json").read_text(encoding="utf-8"))
    rows = []  # (unit, index in unit)
    text, owner = [], []
    for u in units:
        o = json.loads((ROOT / "data" / "work" / f"u{u['unit']:02d}.json").read_text(encoding="utf-8"))
        for i, r in enumerate(o["rows"]):
            g = len(rows)
            rows.append((u["unit"], i))
            t = red(r["he"])
            text.append(t)
            owner += [g] * len(t)
    R = "".join(text)
    pos = defaultdict(list)
    for i in range(len(R) - N + 1):
        pos[R[i:i + N]].append(i)
    uniq = {g: p[0] for g, p in pos.items() if len(p) == 1}
    pages = json.loads((ROOT / "research" / "ia_pages.json").read_text(encoding="utf-8"))["pages"]
    out, prev, ends = {}, 0, {}
    for leaf in range(257, 305):
        lines = pages[leaf]["text"].splitlines()
        body = red(" ".join(lines[1:]))  # first line: running head and page number
        hits = sorted(uniq[body[i:i + N]] for i in range(len(body) - N + 1) if body[i:i + N] in uniq)
        if len(hits) < 15:
            print(f"leaf {leaf}: only {len(hits)} hits; skipped")
            continue
        med = statistics.median(hits)
        span = [h for h in hits if abs(h - med) < 6000]
        # the start: the first hit followed by at least 8 more hits within 400 characters (stray hits are isolated)
        start = next((h for k, h in enumerate(span) if k + 8 < len(span) and span[k + 8] - h <= 400), span[0])
        end = next((span[k] for k in range(len(span) - 1, 7, -1) if span[k] - span[k - 8] <= 400), span[-1])
        ends[leaf] = end
        # a page with few OCR matches can start late: the previous page's end is then the better boundary
        if leaf - 1 in ends and start - ends[leaf - 1] > 300:
            print(f"leaf {leaf}: start {start} is {start - ends[leaf - 1]} after the end of the previous page; "
                  f"using that end")
            start = ends[leaf - 1]
        if start < prev:
            print(f"leaf {leaf}: start {start} before previous {prev}; kept previous order")
            start = prev
        prev = start
        g = owner[start]
        out[leaf] = [rows[g][0], rows[g][1], g, start, len(span)]
        print(f"leaf {leaf} f.{(leaf - 255) // 2}{'a' if leaf % 2 else 'b'}: char {start:6} row {g:3} (u{rows[g][0]:02d} r{rows[g][1]}), "
              f"{len(span)} hits")
    (ROOT / "data" / "page_starts.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
