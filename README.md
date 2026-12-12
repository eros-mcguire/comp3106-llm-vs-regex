# LLMs as Flexible Keyword Parsers vs. Regular Expressions

COMP 3106 term project, Patrick McGuire. 101314291

The project compares hand-written strict and fuzzy regular expressions, small local LLMs (Qwen2.5-Instruct at 0.5B / 3B / 7B, 4-bit), and a regex-first cascade. They are tested on intent and slot extraction for three SNIPS intents (GetWeather, BookRestaurant, AddToPlaylist), on clean text and four perturbed versions of it.

## Layout

```
src/prepare_data.py   SNIPS -> JSON; dev / test / out-of-scope / perturbed sets (fixed seeds)
src/regex_parser.py   strict and fuzzy regex parsers (written on dev split only, then frozen)
src/llm_parser.py     LLM parser (zero-/5-shot, free-form / schema-constrained JSON)
src/run_parser.py     runs one parser over the test sets; stores predictions + latency + tokens
src/evaluate.py       metrics, cascade, McNemar tests, bootstrap CIs, error analysis, plots
src/metrics.py        slot / intent / exact-match scoring
src/demo.py           type an utterance, see every parser's output and latency side by side
src/dev_check.py      dev-split loop used while writing the regex parsers
src/common_table.py   every parser on the same utterances (the 7B subsample) -> results/common_table.md
src/posthoc_cascade.py  post-hoc cascade variant with gated escalation -> results/posthoc_cascade.txt
run_all_llm.sh        the LLM runs used in the report
data/                 generated splits (*.jsonl); data/raw holds the cloned SNIPS sources
results/              predictions (results/preds), summary.json, tables.md, figures
```

## Reproduce

```bash
pip install regex pycountry numpy scipy matplotlib llama-cpp-python
git clone --depth 1 https://github.com/MiuLab/SlotGated-SLU data/raw/SlotGated-SLU
python src/prepare_data.py
python src/run_parser.py strict --reps 3
python src/run_parser.py fuzzy  --reps 3
# model files (Q4_K_M GGUF) in $MODEL_DIR:
#   q05.gguf  <- Qwen/Qwen2.5-0.5B-Instruct-GGUF  qwen2.5-0.5b-instruct-q4_k_m.gguf
#   q3b.gguf  <- Qwen/Qwen2.5-3B-Instruct-GGUF    qwen2.5-3b-instruct-q4_k_m.gguf
#   q7b.gguf  <- bartowski/Qwen2.5-7B-Instruct-GGUF Qwen2.5-7B-Instruct-Q4_K_M.gguf
MODEL_DIR=/path/to/models ./run_all_llm.sh      # ~3.5 h on a 2-core CPU
python src/evaluate.py                           # results/tables.md, summary.json, figures
python src/common_table.py > results/common_table.md
python src/posthoc_cascade.py
```

To try the parsers interactively, see *Running the demo* below.

Every parser implements `parse(text) -> {"intent": str|None, "slots": {name: value}}`.

## Running the demo

`src/demo.py` lets you type a sentence and shows every parser's output and latency side by side: strict regex, fuzzy regex, the LLM, and the cascade (regex first, LLM only when regex fails). Press Enter on an empty line to quit.

### Option A: no model needed (replay mode)

The regex parsers run live. For the 7 example sentences in `demo_utterances.txt`, the 3B LLM and cascade outputs recorded on the experiment machine are shown, marked `[recorded]`. Any other sentence shows the regex output only.

```bash
pip install regex pycountry numpy scipy
python src/demo.py --replay results/demo_recorded_3b.json
```

### Option B: live LLM (3B model, about 2 GB)

1. Install llama.cpp's Python bindings. On Windows this prebuilt CPU wheel avoids needing a C++ compiler:
   ```bash
   pip install llama-cpp-python --prefer-binary --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
   ```
2. Download `qwen2.5-3b-instruct-q4_k_m.gguf` from https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF and save it as `models/q3b.gguf` inside this folder. For example:
   ```bash
   mkdir models
   curl -L -o models/q3b.gguf https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf
   ```
3. Run it.
   * Windows PowerShell:
     ```powershell
     $env:MODEL_DIR="models"; python src/demo.py --models qwen3b
     ```
   * macOS / Linux:
     ```bash
     MODEL_DIR=models python src/demo.py --models qwen3b
     ```

The model takes about 10 s to load, then about 2 to 8 s per sentence on a laptop CPU. The other model sizes work the same way: `--models qwen0.5b` needs `models/q05.gguf`, and `--models qwen7b` needs `models/q7b.gguf`.

### Example sentences

| Sentence | What it shows |
|---|---|
| `what's the weather in ottawa tomorrow` | clean text: every parser is right; regex is about 10,000 times faster |
| `whats the wether in ottawa tmrw` | typos and shorthand: strict regex fails, fuzzy regex gets the city boundary wrong, the LLM and cascade are right |
| `what's the outlook 4 boston 2nite` | synonyms: both regexes fail, the LLM understands |
| `can u reserve a spot 4 2 ppl at a pizzeria tmrw` | a cascade failure: regex finds a partial answer, so the LLM is never asked |
| `include this song in my gym mix` | the LLM finds the right word but uses a different slot name |
| `rate this novel 4 stars` | out of scope: every parser rejects it |

## Deviations from the proposal

* **Engine:** llama.cpp (llama-cpp-python 0.3.38) instead of Ollama. Ollama's binary and registry downloads were blocked on the experiment machine. Ollama wraps llama.cpp, and the same Q4_K_M GGUF weights are used. Constrained decoding uses llama.cpp's JSON-schema grammar, which is the same mechanism behind Ollama's structured outputs.
* **Test size:** the standard SNIPS test split has 124 / 92 / 104 utterances for the three intents, 320 in total, not 100 each. All 320 are used.
* **Constrained-decoding schema:** a first schema that listed every slot name made llama.cpp emit slots in alphabetical order, which scrambled the labels. The final schema fixes the intent enum and leaves slot keys free. The pilot predictions are kept in `results/pilot_ordered_schema/`.
* **LLM subsampling:** the machine has 2 CPU cores and no GPU. The proposal's risk plan therefore applies: LLMs run on a fixed random subsample of each set (15 per intent plus 15 out-of-scope; nested 10 + 10 for the 7B model). Regex is reported on the full sets and also on the same subsample for paired tests.
* **Repetitions:** the regex parsers are timed over 3 full repetitions. LLM decoding is deterministic (temperature 0, fixed seed), so each LLM query is run once. Its latency is the median over all queries in a set.

## Headline results (same 30 utterances per set)

| parser | slot F1 clean | slot F1 perturbed (mean) | intent acc perturbed | OOS rejection | mean latency |
|---|---|---|---|---|---|
| strict regex | 83.0 | 68.0 | 87.5 | 100 | 0.1 ms |
| fuzzy regex | 79.3 | 68.9 | 89.2 | 60 | 0.9 ms |
| Qwen2.5-7B 5-shot constrained | 61.2 | 58.5 | 100.0 | 70 | 16.5 s |
| cascade (strict regex -> 7B) | 85.7 | 73.1 | 100.0 | 70 | 3.1 s (median 0.12 ms) |

Full tables: `results/tables.md` and `results/common_table.md`.
