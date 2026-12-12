#!/bin/sh
# LLM runs actually executed for the report (2-core CPU, no GPU).
# Main grid: 5-shot, all six sets, 15 per intent + 15 out-of-scope (fixed seed).
# Zero-shot (prompting factor): clean, typos and out-of-scope sets only (time budget).
# 7B: 5-shot constrained on the nested 10 per intent + 10 out-of-scope subsample.
export MODEL_DIR=${MODEL_DIR:-/home/claude/models}
cd "$(dirname "$0")"
S="--sample 15 --oos-sample 15"
python3 src/run_parser.py llm:qwen0.5b:5:free $S
python3 src/run_parser.py llm:qwen0.5b:5:constrained $S
python3 src/run_parser.py llm:qwen3b:5:constrained $S
python3 src/run_parser.py llm:qwen7b:5:constrained --sample 10 --oos-sample 10
python3 src/run_parser.py llm:qwen0.5b:0:free $S --sets clean,typos,oos
python3 src/run_parser.py llm:qwen0.5b:0:constrained $S --sets clean,typos,oos
python3 src/run_parser.py llm:qwen3b:5:free $S
