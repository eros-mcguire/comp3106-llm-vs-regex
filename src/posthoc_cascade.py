"""Post-hoc (not in the proposal): cascade variant that escalates a no-intent
utterance only if the fuzzy regex finds some intent trigger; otherwise the
rejection stands. Utterances where strict regex found an intent but missed a
required slot are escalated as before."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from evaluate import load_preds, needs_llm, score_set, SETS, PERT
from metrics import aggregate
strict, fuzzy = load_preds("strict_regex"), load_preds("fuzzy_regex")
for n in ["llm_qwen3b_5shot_constrained", "llm_qwen7b_5shot_constrained"]:
    llm, ref = load_preds(n), load_preds("llm_qwen7b_5shot_constrained")
    out = {}
    for s in SETS:
        out[s] = {}
        for i in ref[s]:
            sp = strict[s][i]["pred"]; ls = float(np.median(strict[s][i]["latency"]))
            esc = needs_llm(sp) and (sp.get("intent") is not None or fuzzy[s][i]["pred"].get("intent") is not None)
            if esc:
                lf = float(np.median(fuzzy[s][i]["latency"])) if sp.get("intent") is None else 0
                out[s][i] = {"pred": llm[s][i]["pred"], "latency": [ls + lf + float(np.median(llm[s][i]["latency"]))], "esc": True}
            else:
                out[s][i] = {"pred": sp, "latency": [ls], "esc": False}
    m = {s: aggregate(score_set(out, s)) for s in SETS}
    lat = np.mean([out[s][i]["latency"][0] for s in PERT for i in out[s]]) * 1000
    esc = np.mean([out[s][i]["esc"] for s in SETS[:-1] for i in out[s]])
    print(n, "clean F1 %.1f  pert F1 %.1f  pert intent %.1f  OOS rej %.0f  mean ms (pert) %.0f  escalated %.0f%%" % (
        100*m["clean"]["slot_f1"], 100*np.mean([m[s]["slot_f1"] for s in PERT]),
        100*np.mean([m[s]["intent_acc"] for s in PERT]), 100*m["oos"]["intent_acc"], lat, 100*esc))
