# experiment-readout

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Turn A/B test results into a readout a stakeholder can act on: a clear **Ship, Don't ship, Extend the test or Inconclusive** recommendation, an honest statistical read, and the caveats that stop teams over-claiming. It also ships a small statistics checker so the model reports numbers that were computed, not guessed.

It works with **any LLM**: Claude, Qwen, Mistral, Llama, GPT or anything that follows instructions. The skill is one plain-English file, [`SKILL.md`](SKILL.md).

## Two helpers, so the numbers are computed

Language models are unreliable at arithmetic. So the skill never asks the model to do statistics or sample-size maths. [`check_results.py`](check_results.py) runs a two-sided two-proportion z-test and a sample-ratio check using only the Python standard library, and the skill uses its output verbatim.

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

### Planning: how much traffic is enough?

[`sample_size.py`](sample_size.py) answers two questions before and after a test: how many users you need, and what a finished test could have detected. It uses the standard two-proportion formula, handles unequal groups such as a small holdout, and it was validated once by simulation (1,500 simulated tests per case gave about 80% power and 4.5 to 4.7% false positives, as designed). That simulation is not part of the test suite.

```sh
python3 sample_size.py --baseline 0.04 --lift 0.05 --holdout-share 0.05 --daily-users 100000
```
```
Sample size estimate (computed by sample_size.py): baseline 4.00%, 5% holdout, alpha 0.05, power 80%
- To detect a 5% relative lift (4.00% to 4.20%): 81,886 users in the smaller group, 1,637,702 in total.
- At 100,000 eligible users a day, reaching 1,637,702 users takes about 17 days.
```

```sh
python3 sample_size.py --baseline 0.04 --users-per-group 20000
```
```
Sample size estimate (computed by sample_size.py): baseline 4.00%, even A/B split, alpha 0.05, power 80%
- With 20,000 users in the smaller group, the smallest relative lift this test could reliably detect is 14.2% (4.00% to 4.57%).
- A smaller true effect would usually go undetected, so a non-significant result means inconclusive, not no effect.
```

The second form is the one to run on an inconclusive result: it says what size of effect the test could have detected, so "not significant" is not read as "no effect".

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

## Do you need a holdout group?

Usually not. In an ordinary A/B test of one change, the control group already is the holdout for that change: users get the old or new experience for a few weeks and the difference is the effect.

A holdout is a small share of users (often 1 to 5%) kept on the baseline for months, excluded from a whole programme of changes. It answers questions a single test cannot:

| Situation | Why a normal test is not enough | Holdout? |
|---|---|---|
| One-off change (button copy, layout, price display) | The test's control group answers it | No |
| Always-on system: recommendations, ranking, personalisation, email or push programmes | There is no "old versus new" moment, so only a group kept on the baseline shows the system's total value | Yes |
| Reporting the total effect of many shipped tests | Lifts overlap and interact, and winners are partly luck, so the sum overstates the truth | Yes, kept out of every shipped change |
| Marketing incrementality | Platforms claim credit for orders that would have happened anyway | Yes, user-level or region-level |
| Effects that take months (repeat purchase, fatigue, novelty fading) | A two-week test cannot see them | Yes |

The cost is real: the holdout group gets a worse experience, which means lost revenue, and it must be kept clean and large enough to measure small effects. So the skill never recommends one for an ordinary test. It raises the option only when someone claims more than a short test can show, such as adding up the lifts of several tests, and then flags it as a caveat.

### What a holdout assumes: a lot of traffic

Holdouts are small by design and the effects they chase are small, so they need far more traffic than most teams have. For a 4% baseline conversion rate, 80% power and a 5% significance level:

An even A/B split:

| Relative lift to detect | Users in the smaller group | Total users needed |
|---|---|---|
| 1% | 3,785,510 | 7,571,020 |
| 2% | 950,887 | 1,901,774 |
| 5% | 154,304 | 308,608 |
| 10% | 39,475 | 78,950 |

A 5% holdout:

| Relative lift to detect | Users in the smaller group | Total users needed |
|---|---|---|
| 1% | 1,995,777 | 39,915,532 |
| 2% | 502,164 | 10,043,262 |
| 5% | 81,886 | 1,637,702 |
| 10% | 21,108 | 422,151 |

(Generated with `python3 sample_size.py --baseline 0.04 --table` and `--holdout-share 0.05`.) For scale, [a Netflix-authored paper](https://arxiv.org/abs/2608.21274) describes a periodic "cumulative holdback" test with 8.5 million users over 60 days that measured a view-hours gain of 0.37%. A higher baseline helps a lot: at a 20% baseline, a 5% lift needs far fewer users than at 4%. Variance-reduction techniques that use each user's pre-experiment behaviour can cut the requirement further.

If you cannot reach these numbers, a holdout will produce noise and a worse experience for the held-out users. Rely on well-run A/B tests instead, and be sceptical of any claim that adds up their lifts.

To analyse a holdout, use `check_results.py` with the holdout as the control. The statistics are the same two-group comparison.

## Test it on a real model

Six cases in [`evals/cases`](evals/cases) each check one rule of the skill: use the computed numbers verbatim, flag a sample-ratio problem, never claim significance without a computed result, never recommend a holdout for an ordinary test, raise one when someone adds up lifts, and call a weak test inconclusive instead of "no effect".

```sh
ollama pull qwen2.5:7b
LLM_MODEL=qwen2.5:7b python3 evals/run_evals.py          # PASS/FAIL per check
LLM_MODEL=qwen2.5:7b python3 evals/run_evals.py --show   # also print each answer
```

The checks use simple text matching, so a FAIL means "read this answer", not "this model is bad". Run it with two or three models to compare them.

## What it does not do

- It handles conversion-style metrics (users and conversions). It does not cover revenue-per-user or other continuous metrics, sequential testing, or multiple-comparison corrections. The skill flags multiple metrics and peeking as caveats, but it does not correct for them.
- The sample-ratio check flags a mismatch at p < 0.001, the usual convention. It cannot tell you why the split is off.

## What is and is not tested

- `sample_size.py` is unit tested, including that the sample it computes gives the target power when fed back through the power calculation.
- `check_results.py` is unit tested against hand-computed values and textbook critical values (`python3 -m unittest discover -s tests`). The runner is tested with a fake OpenAI-compatible server.
- The eval runner is tested with canned good and bad answers and end to end against a fake server. No real model has been run through it yet, so the prompt has not been benchmarked across models. Treat the readout as a draft for you to review.

## License

[MIT](LICENSE)
