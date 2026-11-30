# experiment-readout

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Turn A/B test results into a readout a stakeholder can act on: a clear **Ship, Don't ship, Extend the test or Inconclusive** recommendation, an honest statistical read, and the caveats that stop teams over-claiming. It also ships a small statistics checker so the model reports numbers that were computed, not guessed.

It works with **any LLM**: Claude, Qwen, Mistral, Llama, GPT or anything that follows instructions. The skill is one plain-English file, [`SKILL.md`](SKILL.md).

## Why a checker

Language models are unreliable at arithmetic. So the skill never asks the model to do significance maths. [`check_results.py`](check_results.py) runs a two-sided two-proportion z-test and a sample-ratio check using only the Python standard library, and the skill uses its output verbatim.

```sh
python3 check_results.py --control-n 5200 --control-conv 520 --variant-n 4800 --variant-conv 540
```
```
Statistics summary (computed by check_results.py, two-sided two-proportion z-test)
- Control rate: 10.00% (520/5200)
- Variant rate: 11.25% (540/4800)
- Absolute lift: +1.25 percentage points
- Relative lift: +12.5%
- 95% confidence interval for the absolute lift: +0.04 to +2.46 percentage points
- z = 2.03, p = 0.0425, significant at alpha 0.05
- Sample ratio check: control share 52.0% vs planned 50% (chi-square p = 0.0001) WARNING: split differs from plan, investigate before trusting the result
```

That example is the point of the tool: the lift looks significant, but the 52/48 split does not match the planned 50/50, so the result should not be trusted until the cause is found. The skill turns that into a lowered-confidence recommendation.

## Use it

### Claude Code
```sh
mkdir -p ~/.claude/skills/experiment-readout
cp SKILL.md ~/.claude/skills/experiment-readout/
```
Run `check_results.py`, then ask: "Write the readout" and paste the experiment description plus the statistics summary.

### Any other model: paste
Copy everything below the `---` front matter in `SKILL.md` into your tool's system prompt. Paste the experiment description and the checker output as the message.

### Any OpenAI-compatible endpoint: command line
`run.py` uses only the Python standard library (3.8+). No installs.

```sh
STATS=$(python3 check_results.py --control-n 5200 --control-conv 520 --variant-n 4800 --variant-conv 540)

# Local model with Ollama (Qwen, Mistral, Llama ...)
ollama pull qwen2.5:14b
(cat examples/results.md; echo; echo "$STATS") | LLM_MODEL=qwen2.5:14b python3 run.py

# Mistral API
(cat examples/results.md; echo; echo "$STATS") | \
  LLM_BASE_URL=https://api.mistral.ai/v1 LLM_API_KEY=... LLM_MODEL=mistral-small-latest python3 run.py

# Qwen via Alibaba Cloud (check your region's base URL in their docs)
(cat examples/results.md; echo; echo "$STATS") | \
  LLM_BASE_URL=https://dashscope-intl.aliyuncs.com/compatible-mode/v1 LLM_API_KEY=... \
  LLM_MODEL=qwen-plus python3 run.py
```

Settings: `LLM_BASE_URL` (default `http://localhost:11434/v1`, which is Ollama), `LLM_MODEL` (required), `LLM_API_KEY` (not needed for local servers), `--temperature` (default 0.2).

## What it does not do

- It handles conversion-style metrics (users and conversions). It does not cover revenue-per-user or other continuous metrics, sequential testing, or multiple-comparison corrections. The skill flags multiple metrics and peeking as caveats, but it does not correct for them.
- The sample-ratio check flags a mismatch at p < 0.001, the usual convention. It cannot tell you why the split is off.

## What is and is not tested

- `check_results.py` is unit tested against hand-computed values and textbook critical values (`python3 -m unittest discover -s tests`). The runner is tested with a fake OpenAI-compatible server.
- The prompt has not been benchmarked across models. Treat the readout as a draft for you to review.

## License

[MIT](LICENSE)
