"""Build dev / test / out-of-scope / perturbed splits from the SNIPS benchmark.

Source: the standard SNIPS split (13,084 train / 700 valid / 700 test) as released
with Goo et al. (2018), github.com/MiuLab/SlotGated-SLU/data/snips, which is the
BIO-tagged version of the snipsco/nlu-benchmark 2017-06 custom-intent-engines data.

Output: data/*.jsonl, one example per line:
  {"id": ..., "text": ..., "intent": ..., "slots": [[name, value], ...]}
Out-of-scope examples have intent "None" and no slots.
"""
import json, random, os, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "SlotGated-SLU", "data", "snips")
OUT = os.path.join(ROOT, "data")
INTENTS = ["GetWeather", "BookRestaurant", "AddToPlaylist"]
SEED = 3106


def load(split):
    d = os.path.join(RAW, split)
    rd = lambda f: [l.rstrip("\n") for l in open(os.path.join(d, f), encoding="utf8")]
    labels, toks, tags = rd("label"), rd("seq.in"), rd("seq.out")
    out = []
    for i, (lab, t, g) in enumerate(zip(labels, toks, tags)):
        tt, gg = t.split(), g.split()
        if not tt:
            continue
        assert len(tt) == len(gg), (split, i)
        out.append({"id": f"{split}-{i}", "intent": lab, "tokens": tt, "tags": gg})
    return out


def bio_to_slots(tokens, tags):
    """BIO tags -> list of [slot_name, surface_value] in order of appearance."""
    slots, cur, buf = [], None, []
    for tok, tag in zip(tokens, tags):
        if tag.startswith("B-") or (tag.startswith("I-") and tag[2:] != cur):
            if cur:
                slots.append([cur, " ".join(buf)])
            cur, buf = tag[2:], [tok]
        elif tag.startswith("I-"):
            buf.append(tok)
        else:
            if cur:
                slots.append([cur, " ".join(buf)])
            cur, buf = None, []
    if cur:
        slots.append([cur, " ".join(buf)])
    return slots


def to_example(ex, tokens=None, intent=None, keep_slots=True):
    tokens = tokens if tokens is not None else ex["tokens"]
    slots = bio_to_slots(tokens, ex["tags"]) if keep_slots else []
    return {"id": ex["id"], "text": " ".join(tokens),
            "intent": intent or ex["intent"], "slots": slots}


# ---------------------------------------------------------------- perturbations
# Each perturbation rewrites tokens one-for-one so BIO tags stay aligned and the
# gold slot values are the surface strings as they appear in the perturbed text.

KEYBOARD = "abcdefghijklmnopqrstuvwxyz"


def typo(word, rng):
    if len(word) < 3 or not word.isalpha():
        return word
    op = rng.choice(["swap", "delete", "insert", "substitute"])
    i = rng.randrange(1, len(word) - 1) if len(word) > 2 else 0
    if op == "swap":
        return word[:i] + word[i + 1] + word[i] + word[i + 2:]
    if op == "delete":
        return word[:i] + word[i + 1:]
    if op == "insert":
        return word[:i] + rng.choice(KEYBOARD) + word[i:]
    return word[:i] + rng.choice(KEYBOARD) + word[i + 1:]


TYPO_RATE = 0.15  # probability that a word of length >= 3 receives one edit


def perturb_typos(tokens, tags, rng):
    return [typo(t, rng) if rng.random() < TYPO_RATE else t for t in tokens]


def perturb_case_punct(tokens, tags, rng):
    out = []
    for j, t in enumerate(tokens):
        r = rng.random()
        if r < 0.15:
            t = t.upper()
        elif r < 0.45:
            t = t.capitalize()
        if tags[j] == "O" and j < len(tokens) - 1 and rng.random() < 0.10:
            t = t + ","
        out.append(t)
    out[0] = out[0][:1].upper() + out[0][1:]
    end = rng.choice(["?", "!", ".", "...", "??", ""])
    out[-1] = out[-1] + end
    return out


# Trigger-word synonym list, written before the regexes were written.
# Only applied to tokens outside slots (tag "O").
SYNONYMS = {
    "weather": "conditions", "forecast": "outlook", "will": "gonna",
    "book": "reserve", "reservation": "booking", "table": "spot",
    "add": "include", "put": "stick", "playlist": "mix", "insert": "slot",
    "need": "require", "want": "wish", "find": "locate",
    "tell": "inform", "please": "kindly", "restaurant": "eatery",
}


def perturb_synonyms(tokens, tags, rng):
    return [SYNONYMS.get(t, t) if g == "O" else t for t, g in zip(tokens, tags)]


SHORTHAND = {
    "tomorrow": "tmrw", "tonight": "2nite", "today": "2day", "please": "pls",
    "you": "u", "your": "ur", "are": "r", "for": "4", "people": "ppl",
    "minutes": "mins", "with": "w/", "and": "&", "what": "wat", "be": "b",
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "seconds": "secs", "hours": "hrs", "restaurant": "resto", "playlist": "plist",
    "weather": "wx", "temperature": "temp", "afternoon": "arvo",
}


def perturb_shorthand(tokens, tags, rng):
    return [SHORTHAND.get(t, t) for t in tokens]


PERTURBATIONS = {
    "typos": perturb_typos,
    "casepunct": perturb_case_punct,
    "synonyms": perturb_synonyms,
    "shorthand": perturb_shorthand,
}


def write(name, rows):
    with open(os.path.join(OUT, name + ".jsonl"), "w", encoding="utf8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"{name:16s} {len(rows):5d}  {dict(Counter(r['intent'] for r in rows))}")


def main():
    rng = random.Random(SEED)
    train, test = load("train"), load("test")

    # (3) dev set: 50 per intent sampled from train
    dev = []
    for it in INTENTS:
        pool = [e for e in train if e["intent"] == it]
        dev += rng.sample(pool, 50)
    write("dev", [to_example(e) for e in dev])

    # (4) clean test: every test utterance of the three intents
    test_in = [e for e in test if e["intent"] in INTENTS]
    write("test_clean", [to_example(e) for e in test_in])

    # (5) out-of-scope: 100 test utterances (25 from each other intent)
    oos = []
    others = sorted({e["intent"] for e in test} - set(INTENTS))
    for it in others:
        pool = [e for e in test if e["intent"] == it]
        oos += rng.sample(pool, 25)
    write("test_oos", [to_example(e, intent="None", keep_slots=False) for e in oos])

    # perturbed copies of the clean test set
    for name, fn in PERTURBATIONS.items():
        prng = random.Random(f"{SEED}-{name}")
        rows, changed = [], 0
        for e in test_in:
            new = fn(e["tokens"], e["tags"], prng)
            changed += new != e["tokens"]
            rows.append(to_example(e, tokens=new))
        write("test_" + name, rows)
        print(f"   {changed}/{len(rows)} utterances changed")


if __name__ == "__main__":
    main()
