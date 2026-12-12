"""One table, every parser on the same utterances (the 7B run's nested subsample)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from evaluate import load_preds, build_cascade, score_set, latency_stats, SETS, PERT, RES
from metrics import aggregate
best = "llm_qwen7b_5shot_constrained"
names = ["strict_regex", "fuzzy_regex", "llm_qwen0.5b_5shot_free", "llm_qwen0.5b_5shot_constrained",
         "llm_qwen3b_5shot_free", "llm_qwen3b_5shot_constrained", best]
P = {n: load_preds(n) for n in names if os.path.isdir(os.path.join(RES, "preds", n))}
for n in ["llm_qwen3b_5shot_constrained", best]:
    P["cascade → " + n] = build_cascade(P["strict_regex"], P[n], n)
ids = {s: sorted(P[best][s]) for s in SETS}
rows = []
print("| parser | intent acc clean | intent acc perturbed (mean) | slot F1 clean | slot F1 perturbed (mean) | worst set F1 | exact clean | OOS rejection | invalid | mean ms | median ms | to LLM (in-scope) |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for n, p in P.items():
    if not all(s in p for s in SETS):
        continue
    m = {s: aggregate(score_set(p, s, ids[s])) for s in SETS}
    lat = [x for s in SETS[:-1] for i in ids[s] for x in [np.median(p[s][i]["latency"])]]
    esc = [p[s][i].get("escalated") for s in SETS[:-1] for i in ids[s] if "escalated" in p[s][i]]
    inv = np.mean([m[s]["invalid_rate"] for s in SETS])
    print(f"| {n.replace('llm_', '')} | {100*m['clean']['intent_acc']:.1f} | {100*np.mean([m[s]['intent_acc'] for s in PERT]):.1f} | "
          f"{100*m['clean']['slot_f1']:.1f} | {100*np.mean([m[s]['slot_f1'] for s in PERT]):.1f} | "
          f"{100*min(m[s]['slot_f1'] for s in PERT):.1f} | {100*m['clean']['exact']:.1f} | {100*m['oos']['intent_acc']:.0f} | "
          f"{100*inv:.1f} | {1000*np.mean(lat):,.1f} | {1000*np.median(lat):,.2f} | {'' if not esc else f'{100*np.mean(esc):.0f}%'} |")
