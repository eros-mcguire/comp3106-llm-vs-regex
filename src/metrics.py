"""Accuracy metrics shared by every parser."""
import re, json
from collections import Counter


def norm(v):
    """Normalised slot value: lower case, punctuation -> space, collapsed spaces."""
    return " ".join(re.sub(r"[^\w&/]+", " ", str(v).lower()).split())


def gold_slots(ex):
    return Counter((k, norm(v)) for k, v in ex["slots"])


def pred_slots(pred):
    s = pred.get("slots") or {}
    if isinstance(s, list):  # tolerate [[k, v], ...] or [{"name":..,"value":..}]
        items = []
        for x in s:
            if isinstance(x, dict) and "name" in x:
                items.append((x["name"], x.get("value", "")))
            elif isinstance(x, (list, tuple)) and len(x) == 2:
                items.append(tuple(x))
        s = items
    else:
        s = list(s.items())
    out = Counter()
    for k, v in s:
        if v is None or (isinstance(v, str) and not v.strip()):
            continue
        if isinstance(v, list):
            for vv in v:
                out[(str(k), norm(vv))] += 1
        else:
            out[(str(k), norm(v))] += 1
    return out


def norm_intent(x):
    if x in (None, "", "None", "none", "null", "OutOfScope", "out_of_scope"):
        return "None"
    return str(x)


def score_one(ex, pred):
    """Per-utterance record used for aggregate metrics and paired tests."""
    valid = pred is not None and not pred.get("_invalid", False)
    p = pred if valid else {"intent": None, "slots": {}}
    g, s = gold_slots(ex), pred_slots(p)
    tp = sum((g & s).values())
    gv = Counter(v for (_, v), c in g.items() for _ in range(c))
    sv = Counter(v for (_, v), c in s.items() for _ in range(c))
    tpv = sum((gv & sv).values())  # post-hoc: value matches regardless of slot name
    intent_ok = norm_intent(p.get("intent")) == ex["intent"]
    return {
        "id": ex["id"], "gold_intent": ex["intent"], "pred_intent": norm_intent(p.get("intent")),
        "intent_ok": intent_ok, "tp": tp, "tp_value": tpv, "n_pred": sum(s.values()), "n_gold": sum(g.values()),
        "exact": intent_ok and g == s, "valid": valid,
    }


def aggregate(records):
    n = len(records)
    tp = sum(r["tp"] for r in records)
    np_ = sum(r["n_pred"] for r in records)
    ng = sum(r["n_gold"] for r in records)
    P = tp / np_ if np_ else 0.0
    R = tp / ng if ng else 0.0
    F = 2 * P * R / (P + R) if P + R else 0.0
    tpv = sum(r.get("tp_value", 0) for r in records)
    Fv = 2 * tpv / (np_ + ng) if np_ + ng else 0.0
    return {"n": n, "value_f1": Fv, "intent_acc": sum(r["intent_ok"] for r in records) / n,
            "slot_p": P, "slot_r": R, "slot_f1": F,
            "exact": sum(r["exact"] for r in records) / n,
            "invalid_rate": sum(not r["valid"] for r in records) / n}


def slot_f1_from(records):
    tp = sum(r["tp"] for r in records); np_ = sum(r["n_pred"] for r in records)
    ng = sum(r["n_gold"] for r in records)
    return 2 * tp / (np_ + ng) if np_ + ng else 0.0


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf8")]
