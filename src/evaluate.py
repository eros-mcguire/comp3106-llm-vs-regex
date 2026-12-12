"""Aggregate all stored predictions into tables, statistics and plots.

Writes results/summary.json, results/tables.md, results/*.png.
"""
import json, os, sys, glob, random, math
from collections import defaultdict, Counter
sys.path.insert(0, os.path.dirname(__file__))
from metrics import load, score_one, aggregate, slot_f1_from, gold_slots, pred_slots, norm, norm_intent
from scipy.stats import binomtest
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
SETS = ["clean", "typos", "casepunct", "synonyms", "shorthand", "oos"]
PERT = ["typos", "casepunct", "synonyms", "shorthand"]
GOLD = {s: {e["id"]: e for e in load(os.path.join(ROOT, "data", f"test_{s}.jsonl"))} for s in SETS}

# Cascade escalation rule: strict regex result is accepted only if it found an
# intent AND the slots that intent cannot do without.
REQUIRED = {
    "GetWeather": lambda s: True,  # every GetWeather slot is optional ("will it rain")
    "BookRestaurant": lambda s: any(k in s for k in ("restaurant_type", "restaurant_name", "party_size_number",
                                                     "party_size_description", "cuisine", "served_dish")),
    "AddToPlaylist": lambda s: "playlist" in s and any(k in s for k in ("artist", "entity_name", "music_item")),
}


def load_preds(name):
    out = {}
    for s in SETS:
        p = os.path.join(RES, "preds", name, f"{s}.jsonl")
        if os.path.exists(p):
            out[s] = {r["id"]: r for r in map(json.loads, open(p))}
    return out


def needs_llm(pred):
    it = pred.get("intent")
    return it is None or not REQUIRED[it](pred.get("slots", {}))


def build_cascade(strict, llm, llm_name):
    """Cascade predictions from stored runs (both parsers are deterministic)."""
    out = {}
    for s in SETS:
        if s not in llm:
            continue
        out[s] = {}
        for i, r in llm[s].items():
            sr = strict[s][i]
            lat_s = float(np.median(sr["latency"]))
            if needs_llm(sr["pred"]):
                out[s][i] = {"id": i, "pred": r["pred"], "latency": [lat_s + float(np.median(r["latency"]))],
                             "escalated": True, "tokens": r.get("tokens", 0)}
            else:
                out[s][i] = {"id": i, "pred": sr["pred"], "latency": [lat_s], "escalated": False, "tokens": 0}
    return out


def score_set(preds, s, ids=None):
    ids = ids if ids is not None else sorted(preds[s])
    return [score_one(GOLD[s][i], preds[s][i]["pred"]) for i in ids]


def latency_stats(preds, s, ids):
    lat = []
    for i in ids:
        lat += preds[s][i]["latency"]
    lat = np.array(lat) * 1000
    return {"median_ms": float(np.median(lat)), "p95_ms": float(np.percentile(lat, 95)),
            "mean_ms": float(lat.mean()), "throughput_qps": float(1000 / lat.mean())}


def mcnemar(a, b):
    """Exact McNemar on paired booleans. Returns (b01, b10, p)."""
    n01 = sum(1 for x, y in zip(a, b) if not x and y)
    n10 = sum(1 for x, y in zip(a, b) if x and not y)
    p = binomtest(n01, n01 + n10, 0.5).pvalue if n01 + n10 else 1.0
    return n01, n10, p


def bootstrap_f1_diff(ra, rb, iters=2000, seed=3106):
    """Paired bootstrap 95% CI for slot-F1(B) - slot-F1(A)."""
    rng = random.Random(seed)
    n = len(ra)
    base = slot_f1_from(rb) - slot_f1_from(ra)
    diffs = []
    for _ in range(iters):
        idx = [rng.randrange(n) for _ in range(n)]
        diffs.append(slot_f1_from([rb[i] for i in idx]) - slot_f1_from([ra[i] for i in idx]))
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return base, float(lo), float(hi)


def error_analysis(preds, s, ids):
    cats = Counter()
    for i in ids:
        ex, p = GOLD[s][i], preds[s][i]["pred"]
        if p.get("_invalid"):
            cats["invalid output"] += 1
            continue
        if norm_intent(p.get("intent")) != ex["intent"]:
            cats["wrong intent"] += 1
            continue
        g, q = gold_slots(ex), pred_slots(p)
        text = norm(ex["text"])
        miss, extra = g - q, q - g
        extra_list = list(extra.elements())
        for (k, v) in miss.elements():
            same = [e for e in extra_list if e[0] == k]
            if same:
                ev = same[0][1]
                extra_list.remove(same[0])
                if ev and (ev in v or v in ev or set(ev.split()) & set(v.split())):
                    cats["wrong boundary"] += 1
                else:
                    cats["wrong value"] += 1
            else:
                over = [e for e in extra_list if e[1] == v]
                if over:
                    extra_list.remove(over[0]); cats["wrong slot label"] += 1
                else:
                    cats["missed slot"] += 1
        for (k, v) in extra_list:
            cats["hallucinated value" if v not in text else "spurious slot"] += 1
    return cats


def main():
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(RES, "preds", "*")))
    P = {n: load_preds(n) for n in names}
    strict = P["strict_regex"]
    llm_names = [n for n in names if n.startswith("llm_")]

    # best LLM config = highest mean slot F1 over perturbed sets (on its own subsample)
    def mean_pert_f1(n):
        vals = [aggregate(score_set(P[n], s))["slot_f1"] for s in PERT if s in P[n]]
        return sum(vals) / len(vals) if len(vals) == len(PERT) else -1
    full_llms = [n for n in llm_names if all(s in P[n] for s in SETS)]
    best = max(full_llms, key=mean_pert_f1) if full_llms else None
    for n in full_llms:
        P["cascade[" + n + "]"] = build_cascade(strict, P[n], n)

    summary = {"parsers": {}, "best_llm": best}
    for n, pr in P.items():
        summary["parsers"][n] = {}
        for s in SETS:
            if s not in pr:
                continue
            ids = sorted(pr[s])
            m = aggregate(score_set(pr, s, ids))
            m.update(latency_stats(pr, s, ids))
            if s == "oos":
                m["correct_rejection"] = m["intent_acc"]
            toks = [pr[s][i].get("tokens", 0) for i in ids]
            m["tokens_per_query"] = float(np.mean(toks)) if toks else 0
            esc = [pr[s][i].get("escalated") for i in ids if "escalated" in pr[s][i]]
            if esc:
                m["frac_to_llm"] = sum(esc) / len(esc)
            summary["parsers"][n][s] = m

    # ---- paired comparisons on the common subsample of each LLM run
    comps = {}
    for n in full_llms:
        casc = "cascade[" + n + "]"
        for s in SETS:
            ids = sorted(P[n][s])
            rec = {k: score_set(P[k], s, ids) for k in ["strict_regex", "fuzzy_regex", n, casc]}
            c = {}
            for a, b in [("strict_regex", n), ("fuzzy_regex", n), ("strict_regex", "fuzzy_regex"),
                         (casc, n), ("fuzzy_regex", casc)]:
                ra, rb = rec[a], rec[b]
                key = f"{a} -> {b}"
                c[key] = {
                    "intent_mcnemar": mcnemar([r["intent_ok"] for r in ra], [r["intent_ok"] for r in rb]),
                    "exact_mcnemar": mcnemar([r["exact"] for r in ra], [r["exact"] for r in rb]),
                }
                if s != "oos":
                    c[key]["slot_f1_diff_ci"] = bootstrap_f1_diff(ra, rb)
                    # same subsample metrics for the regex parsers
                    c[key]["f1_a"], c[key]["f1_b"] = slot_f1_from(ra), slot_f1_from(rb)
            comps.setdefault(n, {})[s] = c
    summary["comparisons"] = comps

    # ---- error analysis
    summary["errors"] = {}
    for n in ["strict_regex", "fuzzy_regex"] + full_llms:
        e = Counter()
        for s in SETS[:-1]:
            ids = sorted(P[n][s]) if not n.endswith("regex") or not best else sorted(P[best][s])
            e += error_analysis(P[n], s, ids)
        summary["errors"][n] = dict(e)

    json.dump(summary, open(os.path.join(RES, "summary.json"), "w"), indent=1, default=float)
    write_tables(summary, P, full_llms, best)
    make_plots(summary, P, full_llms, best)
    print("best LLM:", best)


def fmt(x, pct=True):
    return f"{100 * x:.1f}" if pct else f"{x:.1f}"


def write_tables(S, P, full_llms, best):
    L = []
    L.append("## Full test sets (regex parsers)\n")
    L.append("| parser | set | intent acc | slot P | slot R | slot F1 | exact | median ms | p95 ms |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for n in ["strict_regex", "fuzzy_regex"]:
        for s in SETS:
            m = S["parsers"][n][s]
            L.append(f"| {n} | {s} | {fmt(m['intent_acc'])} | {fmt(m['slot_p'])} | {fmt(m['slot_r'])} | "
                     f"{fmt(m['slot_f1'])} | {fmt(m['exact'])} | {m['median_ms']:.3f} | {m['p95_ms']:.3f} |")
    for n in full_llms:
        casc = "cascade[" + n + "]"
        L.append(f"\n## {n} (subsample, n per set shown) vs regex on the same utterances\n")
        L.append("| parser | set | n | intent acc | slot F1 | exact | invalid | median ms | p95 ms | tokens/q | to LLM |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for k in ["strict_regex", "fuzzy_regex", n, casc]:
            for s in SETS:
                ids = sorted(P[n][s])
                m = aggregate(score_set(P[k], s, ids)); lt = latency_stats(P[k], s, ids)
                esc = S["parsers"].get(k, {}).get(s, {}).get("frac_to_llm")
                tok = S["parsers"].get(k, {}).get(s, {}).get("tokens_per_query", 0)
                L.append(f"| {k} | {s} | {m['n']} | {fmt(m['intent_acc'])} | {fmt(m['slot_f1'])} | {fmt(m['exact'])} | "
                         f"{fmt(m['invalid_rate'])} | {lt['median_ms']:.2f} | {lt['p95_ms']:.2f} | {tok:.0f} | "
                         f"{'' if esc is None else fmt(esc)} |")
    L.append("\n## Robustness and post-hoc value-only F1 (best-LLM subsample)\n")
    L.append("Value-only F1 counts a predicted slot as correct when its normalised value matches a gold value, whatever slot name it carries (post-hoc analysis, not a proposal metric).\n")
    L.append("| parser | " + " | ".join(f"F1 {s}" for s in SETS[:-1]) + " | max drop | " + " | ".join(f"value-F1 {s}" for s in SETS[:-1]) + " |")
    L.append("|---|" + "---|" * (2 * len(SETS[:-1]) + 1))
    if best:
        for k in ["strict_regex", "fuzzy_regex"] + [n for n in full_llms] + ["cascade[" + best + "]"]:
            ref = k[8:-1] if k.startswith("cascade[") else (k if k.startswith("llm_") else best)
            ms = [aggregate(score_set(P[k], s, sorted(P[ref][s]))) for s in SETS[:-1]]
            f = [m["slot_f1"] for m in ms]; v = [m["value_f1"] for m in ms]
            L.append(f"| {k} (n={ms[0]['n']}) | " + " | ".join(fmt(x) for x in f) + f" | {fmt(f[0] - min(f[1:]))} | " + " | ".join(fmt(x) for x in v) + " |")
    L.append("\n## LLM factor screen (every LLM run; sets it was run on)\n")
    L.append("| run | set | n | intent acc | slot F1 | exact | invalid | median ms | completion tokens |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for k in sorted(n for n in P if n.startswith("llm_")):
        for s in SETS:
            if s not in P[k]:
                continue
            ids = sorted(P[k][s])
            m = aggregate(score_set(P[k], s, ids)); lt = latency_stats(P[k], s, ids)
            ct = np.mean([P[k][s][i].get("completion_tokens", 0) for i in ids])
            L.append(f"| {k} | {s} | {m['n']} | {fmt(m['intent_acc'])} | {fmt(m['slot_f1'])} | {fmt(m['exact'])} | "
                     f"{fmt(m['invalid_rate'])} | {lt['median_ms']:.0f} | {ct:.0f} |")
    L.append("\n## Paired statistics (subsample of each LLM run)\n")
    L.append("McNemar: n01 = A wrong & B right, n10 = A right & B wrong. CI: paired bootstrap 95% CI of slot-F1(B) - slot-F1(A).\n")
    L.append("| LLM run | set | comparison A -> B | intent n01/n10 (p) | exact n01/n10 (p) | ΔF1 [95% CI] |")
    L.append("|---|---|---|---|---|---|")
    for n, bys in S["comparisons"].items():
        for s, c in bys.items():
            for key, v in c.items():
                im, em = v["intent_mcnemar"], v["exact_mcnemar"]
                ci = v.get("slot_f1_diff_ci")
                cis = f"{100*ci[0]:+.1f} [{100*ci[1]:+.1f}, {100*ci[2]:+.1f}]" if ci else "–"
                L.append(f"| {n} | {s} | {key} | {im[0]}/{im[1]} ({im[2]:.3g}) | {em[0]}/{em[1]} ({em[2]:.3g}) | {cis} |")
    L.append("\n## Error categories (all in-scope sets)\n")
    cats = sorted({c for e in S["errors"].values() for c in e})
    L.append("| parser | " + " | ".join(cats) + " |")
    L.append("|---|" + "---|" * len(cats))
    for n, e in S["errors"].items():
        L.append(f"| {n} | " + " | ".join(str(e.get(c, 0)) for c in cats) + " |")
    open(os.path.join(RES, "tables.md"), "w").write("\n".join(L) + "\n")


def make_plots(S, P, full_llms, best):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    if not best:
        return
    ids_by_set = {s: sorted(P[best][s]) for s in SETS}
    pts = []
    # every point on the same utterances: the 7B run's nested subsample (contained in every LLM run)
    ids = ids_by_set

    def short(k):
        k = k.replace("llm_qwen", "").replace("_5shot_constrained", " 5-shot constr.").replace("_5shot_free", " 5-shot free")
        k = k.replace("_regex", " regex").replace("cascade[", "cascade → ").rstrip("]")
        return k
    for k in ["strict_regex", "fuzzy_regex"] + full_llms + ["cascade[" + n + "]" for n in full_llms]:
        if k not in P:
            continue
        f1 = np.mean([aggregate(score_set(P[k], s, ids[s]))["slot_f1"] for s in PERT])
        lat = np.mean([latency_stats(P[k], s, ids[s])["mean_ms"] for s in PERT])
        pts.append((k, lat, f1))
    pts.sort(key=lambda x: x[1])
    frontier, bestf = [], -1
    for p in pts:
        if p[2] > bestf:
            frontier.append(p); bestf = p[2]
    fig, ax = plt.subplots(figsize=(8, 5))
    placed = []
    for k, x, y in sorted(pts, key=lambda p: p[2]):
        col = "#1f6feb" if k.endswith("_regex") else ("#d97706" if k.startswith("cascade") else "#6e7781")
        ax.scatter(x, y * 100, s=42, color=col, zorder=3, edgecolor="white", linewidth=0.6)
        dy = 4
        for (px, py) in placed:  # nudge labels that would collide
            if abs(np.log10(px) - np.log10(x)) < 0.6 and abs(py - (y * 100 + dy / 3)) < 1.6:
                dy -= 11
        placed.append((x, y * 100 + dy / 3))
        ax.annotate(short(k), (x, y * 100), textcoords="offset points", xytext=(6, dy), fontsize=7.5, color="#24292f")
    ax.plot([p[1] for p in frontier], [p[2] * 100 for p in frontier], "--", color="#2da44e", lw=1, label="Pareto frontier", zorder=2)
    ax.scatter([], [], color="#1f6feb", label="regex"); ax.scatter([], [], color="#6e7781", label="LLM alone")
    ax.scatter([], [], color="#d97706", label="cascade (strict regex → LLM)")
    ax.set_xscale("log"); ax.set_xlabel("mean latency per query on perturbed sets (ms, log scale)")
    ax.set_ylabel("mean slot F1 on the 4 perturbed sets (%)")
    ax.set_title(f"Accuracy vs latency (n = {len(ids['clean'])} utterances per set, same for every parser)", fontsize=10)
    ax.grid(alpha=0.3); ax.legend(loc="lower left", fontsize=8, frameon=True)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "accuracy_latency.png"), dpi=160)

    # robustness bars: slot F1 per set for strict, fuzzy, best LLM, cascade
    keys = ["strict_regex", "fuzzy_regex", best, "cascade[" + best + "]"]
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    w = 0.2
    sets = SETS[:-1]
    for j, k in enumerate(keys):
        vals = [aggregate(score_set(P[k], s, ids_by_set[s]))["slot_f1"] * 100 for s in sets]
        ax.bar(np.arange(len(sets)) + (j - 1.5) * w, vals, w, color=["#1f6feb", "#8cb4f5", "#6e7781", "#d97706"][j],
               label=k.replace("llm_qwen", "LLM ").replace("_5shot_constrained", " 5-shot").replace("_regex", " regex").replace("cascade[", "cascade → ").rstrip("]"))
    ax.set_xticks(range(len(sets))); ax.set_xticklabels(sets)
    ax.set_ylabel("slot F1 (%)"); ax.set_ylim(0, 100); ax.legend(fontsize=7, ncol=2)
    ax.set_title(f"Slot F1 by test set (same {len(ids_by_set['clean'])} utterances per set)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(RES, "robustness.png"), dpi=160)


if __name__ == "__main__":
    main()
