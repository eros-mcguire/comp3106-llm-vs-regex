"""Run one parser over test sets; store per-utterance predictions, latency and tokens.

Usage:
  python src/run_parser.py strict  [--reps 3]
  python src/run_parser.py fuzzy   [--reps 3]
  python src/run_parser.py llm:qwen0.5b:5:constrained --sample 40 --oos-sample 30

Output: results/preds/<parser name>/<set>.jsonl (resumable: finished ids are skipped).
Latency = wall-clock time.perf_counter() around parse(), after a warm-up of 3
discarded calls (model loaded). Each repetition re-runs the whole set.
"""
import argparse, json, os, random, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from metrics import load

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETS = ["clean", "typos", "casepunct", "synonyms", "shorthand", "oos"]


def make_parser(spec):
    if spec == "strict":
        from regex_parser import RegexParser; return RegexParser(fuzzy=False)
    if spec == "fuzzy":
        from regex_parser import RegexParser; return RegexParser(fuzzy=True)
    if spec.startswith("llm:"):
        _, model, shots, mode = spec.split(":")
        from llm_parser import LLMParser
        return LLMParser(model=model, shots=int(shots), constrained=(mode == "constrained"))
    raise ValueError(spec)


def subsample_ids(k_per_intent, k_oos, seed=7):
    """Fixed random subsample of test ids (same ids in every perturbed set)."""
    rng = random.Random(seed)
    clean = load(os.path.join(ROOT, "data", "test_clean.jsonl"))
    ids = []
    for it in ["GetWeather", "BookRestaurant", "AddToPlaylist"]:
        pool = sorted(e["id"] for e in clean if e["intent"] == it)
        rng.shuffle(pool)  # prefixes of one shuffle -> smaller subsamples are nested
        ids += pool if k_per_intent is None else pool[:k_per_intent]
    oos = sorted(e["id"] for e in load(os.path.join(ROOT, "data", "test_oos.jsonl")))
    rng.shuffle(oos)
    ids += oos if k_oos is None else oos[:k_oos]
    return set(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parser")
    ap.add_argument("--sets", default=",".join(SETS))
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--sample", type=int, default=None, help="utterances per intent (subsample)")
    ap.add_argument("--oos-sample", type=int, default=None)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()

    parser = make_parser(a.parser)
    name = parser.name + a.tag
    outdir = os.path.join(ROOT, "results", "preds", name)
    os.makedirs(outdir, exist_ok=True)
    keep = subsample_ids(a.sample, a.oos_sample) if (a.sample or a.oos_sample) else None

    for w in ["what s the weather in paris", "book a table for two", "add this song to my party playlist"]:
        parser.parse(w)  # warm-up, discarded

    for st in a.sets.split(","):
        data = load(os.path.join(ROOT, "data", f"test_{st}.jsonl"))
        if keep is not None:
            data = [e for e in data if e["id"] in keep]
        path = os.path.join(outdir, f"{st}.jsonl")
        done = set()
        if os.path.exists(path):
            done = {json.loads(l)["id"] for l in open(path)}
        todo = [e for e in data if e["id"] not in done]
        t_set = time.perf_counter()
        with open(path, "a", encoding="utf8") as f:
            for ex in todo:
                lat, pred = [], None
                for r in range(a.reps):
                    t0 = time.perf_counter()
                    pred = parser.parse(ex["text"])
                    lat.append(time.perf_counter() - t0)
                rec = {"id": ex["id"], "pred": pred, "latency": lat}
                if hasattr(parser, "last_tokens"):
                    rec.update(tokens=parser.last_tokens, prompt_tokens=parser.last_prompt_tokens,
                               completion_tokens=parser.last_completion_tokens, raw=parser.last_raw)
                f.write(json.dumps(rec) + "\n"); f.flush()
        print(f"{name:40s} {st:10s} n={len(data):4d} new={len(todo):4d} "
              f"{time.perf_counter() - t_set:7.1f}s", flush=True)


if __name__ == "__main__":
    main()
