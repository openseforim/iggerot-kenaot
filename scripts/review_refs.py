"""Review of the verse references that the runner flags as WEAK (or MISSING).

  py -3.13 -I scripts/review_refs.py lists 4      -> data/review/batch-K.md (K = 1..4) + data/review/items.json
  py -3.13 -I scripts/review_refs.py apply        -> applies data/review/decisions-K.json to data/work/uNN.json

A decision file is a JSON list of {"id": "u05-r3-2", "action": "keep"|"replace"|"remove", "ref": "Book C:V"}.
'replace' puts [cf. ref] instead of the old bracket; 'remove' deletes the bracket; 'keep' leaves it."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent))
import or_translate as ot  # noqa: E402
import tanakh  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REV = ROOT / "data" / "review"
WORK = ROOT / "data" / "work"


def items():
    pieces, units = ot.load()
    out = []
    for n, u in units.items():
        o = json.loads((WORK / f"u{n:02d}.json").read_text(encoding="utf-8"))
        for i, r in enumerate(o["rows"]):
            for k, m in enumerate(ot.CF.finditer(r["en"])):
                part = m.group(1).strip()
                bm = ot.BIBLE_REF.match(part)
                if not bm:
                    continue
                try:
                    run, shared, vt = tanakh.check(part, r["he"])
                    st = "ok" if run >= 2 or shared >= 2 else "WEAK"
                except (KeyError, IndexError):
                    st, vt = "MISSING", ""
                if st == "ok":
                    continue
                before = r["en"][:m.start()]
                clause = re.split(r"(?<=[.;:!?—])\s|\]\s", before)[-1][-160:]
                out.append({"id": f"u{n:02d}-r{i}-{k}", "unit": n, "row": i, "k": k, "ref": part, "status": st,
                            "english": clause.strip(), "verse": vt, "he": r["he"]})
    return out


def window(he, verse, size=9):
    """The 9-word window of the row that shares most letters-skeletons with the verse."""
    ws = he.split()
    vs = {re.sub("[וי]", "", tanakh.strip_prefix(w))[:3] for w in verse.split() if len(w) >= 3}
    best, at = -1, 0
    for i in range(max(1, len(ws) - size + 1)):
        s = sum(re.sub("[וי]", "", tanakh.strip_prefix(tanakh.norm(w)[0] if tanakh.norm(w) else ""))[:3] in vs
                for w in ws[i:i + size])
        if s > best:
            best, at = s, i
    return " ".join(ws[at:at + size])


def lists(nb):
    REV.mkdir(parents=True, exist_ok=True)
    its = items()
    (REV / "items.json").write_text(json.dumps(its, ensure_ascii=False, indent=1), encoding="utf-8")
    size = -(-len(its) // nb)
    for b in range(nb):
        chunk = its[b * size:(b + 1) * size]
        lines = [f"# Review batch {b + 1}: {len(chunk)} flagged references", ""]
        for it in chunk:
            lines += [f"## {it['id']}  [cf. {it['ref']}]  ({it['status']})",
                      f"- English before the bracket: …{it['english']}",
                      f"- Cited verse (consonants): {it['verse'] or '(no such verse)'}",
                      f"- Closest Hebrew: {window(it['he'], it['verse'])}", ""]
        (REV / f"batch-{b + 1}.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(its)} items in {nb} batches -> {REV}")


def apply():
    dec = {}
    for f in sorted(REV.glob("decisions-*.json")):
        for d in json.loads(f.read_text(encoding="utf-8")):
            dec[d["id"]] = d
    its = {it["id"]: it for it in json.loads((REV / "items.json").read_text(encoding="utf-8"))}
    by_unit = {}
    for i, d in dec.items():
        if i in its:
            by_unit.setdefault(its[i]["unit"], []).append((its[i], d))
    counts = {"keep": 0, "replace": 0, "remove": 0}
    for n, lst in by_unit.items():
        f = WORK / f"u{n:02d}.json"
        o = json.loads(f.read_text(encoding="utf-8"))
        # apply per row from the last bracket to the first, so earlier positions stay valid
        for it, d in sorted(lst, key=lambda x: (x[0]["row"], -x[0]["k"])):
            r = o["rows"][it["row"]]
            ms = list(ot.CF.finditer(r["en"]))
            m = ms[it["k"]]
            if m.group(1).strip() != it["ref"]:
                print("SKIP (changed):", it["id"])
                continue
            act = d["action"]
            counts[act] = counts.get(act, 0) + 1
            if act == "replace":
                tanakh.verse(*re.match(r"(.+?)\s+(\d+):(\d+)", d["ref"]).groups()[:1],
                             *map(int, re.match(r".+?\s+(\d+):(\d+)", d["ref"]).groups()))
                r["en"] = r["en"][:m.start()] + f"[cf. {d['ref']}]" + r["en"][m.end():]
            elif act == "remove":
                s, e = m.start(), m.end()
                if s > 0 and r["en"][s - 1] == " ":
                    s -= 1
                r["en"] = r["en"][:s] + r["en"][e:]
        f.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"decisions {len(dec)} of {len(its)} items:", counts)


if __name__ == "__main__":
    if sys.argv[1] == "lists":
        lists(int(sys.argv[2]))
    else:
        apply()
