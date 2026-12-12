"""Development loop for the regex parsers: dev split only."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from metrics import load, score_one, aggregate, gold_slots, pred_slots
from regex_parser import RegexParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dev = load(os.path.join(ROOT, "data", "dev.jsonl"))
for fz in (False, True):
    p = RegexParser(fuzzy=fz)
    recs = []
    for ex in dev:
        pr = p.parse(ex["text"])
        r = score_one(ex, pr); recs.append(r)
        if "-v" in sys.argv and not fz and not r["exact"]:
            g, s = gold_slots(ex), pred_slots(pr)
            print(ex["intent"][:4], "|", ex["text"], "\n   miss:", dict(g - s), "\n   extra:", dict(s - g), pr["intent"] if not r["intent_ok"] else "")
    print(p.name, {k: round(v, 3) for k, v in aggregate(recs).items()})
