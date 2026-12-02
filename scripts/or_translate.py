"""Translate units of Iggerot Kena'ot through OpenRouter (synchronous), with checks.

  py -3.13 -I scripts/or_translate.py --test google/gemini-4-argon,google/gemini-3.8-flash --units 2 14 26
        -> data/work/test/<model>/uNN.json, one call per unit and model, in parallel; then a score line each
  py -3.13 -I scripts/or_translate.py --all --model M --workers 6 --max-cost 5
        -> data/work/uNN.json for every unit not done yet (resumable); stops starting units above --max-cost
  py -3.13 -I scripts/or_translate.py --check-only --test M --units 2   -> only run the checks again

Key: C:\\Users\\ezrab\\Ezra Brandt\\Claude\\judaica\\openseforim-key.txt (never printed). Cost: OpenRouter usage.cost.
Checks per unit: Hebrew of the rows = Hebrew of the pieces (spaces ignored); ⚠n in English = notes; every [cf. Book C:V]
exists and shares words with its row (tanakh.check)."""
import argparse
import json
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import requests

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent))
import tanakh  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "data" / "work"
KEY_FILE = ROOT.parent / "openseforim-key.txt"
URL = "https://openrouter.ai/api/v1/chat/completions"
MAXOUT = {"google/gemini-3.8-flash": 65536, "google/gemini-3.5-flash-lite": 65536, "google/gemini-3.7-flash": 65536}
LOCK = threading.Lock()
SPENT = [0.0]
NOTE = {"type": "object", "additionalProperties": False, "required": ["n", "he", "note"],
        "properties": {"n": {"type": "string"}, "he": {"type": "string"}, "note": {"type": "string"}}}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["rows", "report"],
          "properties": {"rows": {"type": "array", "items": {
              "type": "object", "additionalProperties": False, "required": ["piece", "he", "en", "notes"],
              "properties": {"piece": {"type": "string"}, "he": {"type": "string"}, "en": {"type": "string"},
                             "notes": {"type": "array", "items": NOTE}}}},
              "report": {"type": "string"}}}
CF = re.compile(r"\[cf\.\s*([^\]]+)\]")
BIBLE_REF = re.compile(r"^((?:I{1,2} )?[A-Z][a-z]+(?: of Songs)?)\s+(\d+):(\d+)")


def load():
    pieces = {p["id"]: p for p in json.loads((ROOT / "data" / "he" / "pieces.json").read_text(encoding="utf-8"))}
    units = {u["unit"]: u for u in json.loads((ROOT / "data" / "units.json").read_text(encoding="utf-8"))}
    return pieces, units


def user_msg(u, pieces):
    out = [f"Unit {u['unit']}: {u['title']}.", "Pieces (id, then the Hebrew):", ""]
    for pid in u["pieces"]:
        out += [f"## piece {pid}", pieces[pid]["he"], ""]
    return "\n".join(out)


def call(model, sysp, user, key, effort):
    body = {"model": model, "messages": [{"role": "system", "content": sysp}, {"role": "user", "content": user}],
            "max_tokens": MAXOUT.get(model, 64000), "usage": {"include": True},
            "response_format": {"type": "json_schema", "json_schema": {"name": "unit", "strict": True, "schema": SCHEMA}}}
    if effort:
        body["reasoning"] = {"effort": effort}
    err = ""
    for attempt in range(3):
        try:
            r = requests.post(URL, headers={"Authorization": "Bearer " + key}, json=body, timeout=1800)
        except requests.RequestException as e:
            err = str(e)
        else:
            if r.status_code in (401, 402, 403):
                raise SystemExit(f"STOP: OpenRouter answered {r.status_code} (key refused or no credit): {r.text[:200]}")
            if r.ok and "choices" in r.json():
                return r.json()
            err = f"HTTP {r.status_code}: {r.text[:300]}"
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(err)


def squash(s):
    return re.sub(r"\s+", "", s)


def check(u, out, pieces):
    probs, refs = [], []
    by_piece = {}
    for r in out["rows"]:
        by_piece.setdefault(r["piece"], []).append(r["he"])
    for pid in u["pieces"]:
        got = squash("".join(by_piece.get(pid, [])))
        want = squash(pieces[pid]["he"])
        if got != want:
            probs.append(f"Hebrew of piece {pid} differs ({len(got)} vs {len(want)} chars)")
    for pid in by_piece:
        if pid not in u["pieces"]:
            probs.append(f"unknown piece {pid}")
    nwarn = 0
    for i, r in enumerate(out["rows"]):
        marks = sorted(set(re.findall(r"⚠(\d+)", r["en"])), key=int)
        ns = sorted({n["n"] for n in r["notes"]}, key=lambda x: int(x) if x.isdigit() else 0)
        nwarn += len(r["notes"])
        if marks != ns:
            probs.append(f"row {i}: ⚠ {marks} vs notes {ns}")
        for c in CF.findall(r["en"]):
            for part in c.split(";"):
                part = part.strip()
                m = BIBLE_REF.match(part)
                if not m:
                    refs.append((i, part, "other", None))
                    continue
                try:
                    run, shared, _ = tanakh.check(part, r["he"])
                except (KeyError, IndexError):
                    refs.append((i, part, "MISSING", None))
                    continue
                refs.append((i, part, "ok" if run >= 2 or shared >= 2 else "WEAK", (run, shared)))
    return probs, refs, nwarn


def tag_of(model, effort):
    return model.split("/")[1] + (f"-{effort}" if effort else "")


def run_unit(u, pieces, sysp, model, effort, key, test, log):
    n = u["unit"]
    tag = tag_of(model, effort)
    d = (WORK / "test" / tag) if test else WORK
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    log(f"u{n:02d} [{tag}] start")
    resp = call(model, sysp, user_msg(u, pieces), key, effort)
    secs = time.time() - t0
    ch = resp["choices"][0]
    us = resp.get("usage", {})
    c = float(us.get("cost") or 0)
    with LOCK:
        SPENT[0] += c
    raw = ch["message"].get("content") or ""
    (d / f"response_u{n:02d}.json").write_text(json.dumps({"finish": ch.get("finish_reason"), "usage": us, "cost": c,
                                                          "seconds": round(secs), "text": raw},
                                                         ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        data = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
    except (json.JSONDecodeError, ValueError) as e:
        log(f"u{n:02d} [{tag}] FAILED: no JSON ({ch.get('finish_reason')}, {e}); {secs:.0f} s, ${c:.3f}")
        return
    data.update({"unit": n, "model": model, "effort": effort, "seconds": round(secs), "cost": round(c, 4),
                 "usage": {k: us.get(k) for k in ("prompt_tokens", "completion_tokens")}})
    (d / f"u{n:02d}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    probs, refs, nwarn = check(u, data, pieces)
    weak = [f"{p} ({s})" for i, p, st, s in refs if st != "ok" and st != "other"]
    log(f"u{n:02d} [{tag}] done {secs:.0f} s, in {us.get('prompt_tokens')} out {us.get('completion_tokens')}, ${c:.3f}; "
        f"rows {len(data['rows'])}, refs {len(refs)} (weak/missing {len(weak)}), ⚠ {nwarn}; "
        + ("CHECK: " + " | ".join(probs) if probs else "check OK"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--units", type=int, nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--test")
    ap.add_argument("--model")
    ap.add_argument("--effort")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--max-cost", type=float, default=3.0)
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args()
    pieces, units = load()
    (ROOT / "logs").mkdir(exist_ok=True)
    fh = open(ROOT / "logs" / f"or_translate_{datetime.now():%Y-%m-%d_%H%M}.log", "a", encoding="utf-8")

    def log(msg):
        line = f"{datetime.now():%H:%M:%S} {msg}"
        with LOCK:
            print(line, flush=True)
            fh.write(line + "\n")
            fh.flush()

    sel = [units[n] for n in sorted(units) if a.all or n in (a.units or [])]
    sysp = (Path(__file__).parent / "BRIEF.md").read_text(encoding="utf-8")
    if a.test:
        specs = [(s.split(":")[0], s.split(":")[1] if ":" in s else None) for s in a.test.split(",")]
        if not a.check_only:
            key = KEY_FILE.read_text(encoding="utf-8").strip()
            jobs = [(u, m, e) for u in sel for m, e in specs]
            with ThreadPoolExecutor(min(len(jobs), 16)) as ex:
                futs = {ex.submit(run_unit, u, pieces, sysp, m, e, key, True, log): (u["unit"], m) for u, m, e in jobs}
                for f in as_completed(futs):
                    try:
                        f.result()
                    except Exception as e:  # noqa: BLE001
                        log(f"{futs[f]}: FAILED {e}")
            log(f"test spent ${SPENT[0]:.3f}")
        else:
            for u in sel:
                for m, e in specs:
                    p = WORK / "test" / tag_of(m, e) / f"u{u['unit']:02d}.json"
                    if p.exists():
                        probs, refs, nw = check(u, json.loads(p.read_text(encoding="utf-8")), pieces)
                        log(f"u{u['unit']:02d} [{tag_of(m, e)}] refs {len(refs)} ⚠ {nw} " + " | ".join(probs))
        return
    key = KEY_FILE.read_text(encoding="utf-8").strip()
    todo = [u for u in sel if not (WORK / f"u{u['unit']:02d}.json").exists()]
    log(f"{len(todo)} units to do with {a.model}, effort {a.effort}, {a.workers} workers, max ${a.max_cost}")
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(run_unit, u, pieces, sysp, a.model, a.effort, key, False, log): u["unit"] for u in todo}
        for f in as_completed(futs):
            try:
                f.result()
            except Exception as e:  # noqa: BLE001
                log(f"u{futs[f]:02d}: FAILED {e}")
            if SPENT[0] > a.max_cost:
                log(f"STOP: spent ${SPENT[0]:.2f} > ${a.max_cost}; units not started are left for the next run")
                ex.shutdown(cancel_futures=True)
                break
    log(f"done: ${SPENT[0]:.2f}")


if __name__ == "__main__":
    main()
