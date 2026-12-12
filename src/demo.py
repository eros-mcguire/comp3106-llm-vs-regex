"""Interactive demo: type an utterance, see every parser's output and latency side by side.

  python src/demo.py                       # regex parsers + 0.5B LLM + cascade
  python src/demo.py --models qwen0.5b qwen3b
  python src/demo.py --no-llm              # regex only (no model files needed)
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from regex_parser import RegexParser
from evaluate import needs_llm


def show(name, pred, ms):
    p = {k: v for k, v in pred.items() if not k.startswith("_")}
    flag = "  [INVALID OUTPUT]" if pred.get("_invalid") else ""
    print(f"  {name:34s} {ms:9.2f} ms  {json.dumps(p)}{flag}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=["qwen0.5b"])
    ap.add_argument("--shots", type=int, default=5)
    ap.add_argument("--free", action="store_true", help="free-form JSON instead of constrained")
    ap.add_argument("--no-llm", action="store_true")
    ap.add_argument("--record", metavar="FILE", help="save every output (incl. LLM) to a JSON file")
    ap.add_argument("--replay", metavar="FILE", help="no model needed: show LLM/cascade outputs recorded "
                    "earlier for the same utterance; regex still runs live")
    a = ap.parse_args()
    recorded, record = {}, {}
    if a.replay:
        recorded = json.load(open(a.replay, encoding="utf8"))
        a.no_llm = True

    parsers = [RegexParser(False), RegexParser(True)]
    llms = []
    if not a.no_llm:
        from llm_parser import LLMParser
        for m in a.models:
            print(f"loading {m} ...", flush=True)
            p = LLMParser(m, a.shots, constrained=not a.free)
            p.parse("warm up")
            llms.append(p)
        # one model in RAM at a time: keep only the last for the cascade if several
    print("Type an utterance (empty line to quit).")
    while True:
        try:
            text = input("> ").strip()
        except EOFError:
            break
        if not text:
            break
        strict_out = None
        rows = []
        for p in parsers:
            t0 = time.perf_counter(); out = p.parse(text); ms = (time.perf_counter() - t0) * 1000
            show(p.name, out, ms); rows.append([p.name, out, ms])
            if p.name == "strict_regex":
                strict_out, strict_ms = out, ms
        for p in llms:
            t0 = time.perf_counter(); out = p.parse(text); ms = (time.perf_counter() - t0) * 1000
            show(p.name, out, ms); rows.append([p.name, out, ms])
        if llms:
            if needs_llm(strict_out):
                p = llms[-1]
                llm_ms = [r[2] for r in rows if r[0] == p.name][-1]
                out = [r[1] for r in rows if r[0] == p.name][-1]  # deterministic: reuse the LLM answer
                show("cascade (regex -> " + p.model + ")", out, strict_ms + llm_ms)
                rows.append(["cascade (regex -> " + p.model + ")", out, strict_ms + llm_ms])
            else:
                show("cascade (regex accepted)", strict_out, strict_ms)
                rows.append(["cascade (regex accepted)", strict_out, strict_ms])
        if a.replay:
            key = text.lower().strip()
            if key in recorded:
                for name, out, ms in recorded[key]:
                    if "regex" in name and "cascade" not in name:
                        continue
                    show(name + " [recorded]", out, ms)
            else:
                print("  (no recorded LLM output for this utterance; regex results above are live)")
        if a.record:
            record[text.lower().strip()] = rows
            json.dump(record, open(a.record, "w", encoding="utf8"), indent=1)


if __name__ == "__main__":
    main()
