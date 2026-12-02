"""One-off: correct six letter summaries in build_site.py (checked against the translation, 02-Dec-2026)."""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
p = Path(__file__).parent / "build_site.py"
s = p.read_text(encoding="utf-8")
rep = {
    '3: "Alfakhar\'s long refusal: the Torah needs no Greek wisdom, and the *Guide* bends Scripture to Aristotle",':
    '3: "Alfakhar\'s answer, \\"The Lord rebuke you, O Satan\\": the *Guide* explains away the miracles of Scripture",',
    '4: "Kimhi\'s second letter, a defence of Maimonides and of the men of Provence",':
    '4: "Kimhi\'s second letter, \\"Judah, you, your brothers shall praise you\\"",',
    '8: "Nahmanides asks the communities of Spain not to join the ban against Solomon of Montpellier",':
    '8: "Nahmanides to the communities of Aragon, Navarre and Castile; by the compiler\'s heading, a call to ban Solomon of Montpellier and his students until they repent",',
    '12: "Meir ha-Levi Abulafia of Toledo answers Nahmanides: he keeps away from the new quarrel",':
    '12: "Meir ha-Levi Abulafia of Toledo answers Nahmanides\' letter about the quarrel",',
    '13: "The Barcelona nasi writes to Alfakhar against his attack on Kimhi; a satirical poem on Meir ha-Levi follows",':
    '13: "After reading the letters above, the nasi Abraham ben Samuel ben Hasdai writes from Barcelona to Judah ibn Alfakhar",',
    '19: "The ban of the exilarch Jesse ben Hezekiah of Damascus (1286–89) against the opponents of the *Guide*, with the signatures",':
    '19: "The ban of the exilarch Jesse ben Hezekiah of Damascus (1286) against those who speak against the *Guide*, with the signatures and the assent of Safed",',
}
for a, b in rep.items():
    if a in s:
        s = s.replace(a, b)
        print("replaced", a[:12])
    else:
        print("not found (already done?)", a[:12])
p.write_text(s, encoding="utf-8")
