import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")
p = r"C:\Users\ezrab\Ezra Brandt\Claude\judaica\corpora\sefaria\Responsa\Iggerot HaRambam.json"
d = json.load(open(p, encoding="utf-8"))
print(d.keys())
print(json.dumps(d.get("versions"), ensure_ascii=False)[:1500])
print(d.get("sectionNames"))
t = d["text"]
print(type(t), list(t.keys()) if isinstance(t, dict) else len(t))
ik = t["Iggeret Kanaut"]
print(type(ik), len(ik))
for i, para in enumerate(ik):
    s = re.sub(r"<[^>]+>", "", para if isinstance(para, str) else json.dumps(para, ensure_ascii=False))
    print(f"§{i} [{len(s)}] {s[:110]}")
