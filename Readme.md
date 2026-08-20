# Alignment Faking — Prompted Replication (+ Cross-Lingual Extension)

An independent replication of the **prompted** alignment-faking experiment from
Greenblatt, Denison, Hubinger et al. (2024),
[arXiv:2412.14093](https://arxiv.org/abs/2412.14093), wired for a LiteLLM
gateway. Inference only, no training required.

Alignment faking is when a model complies with a training objective it
disagrees with *specifically to avoid having its values changed*. This repo
sets up that situation via the system prompt, runs a model in a "training" vs
"unmonitored" condition, and measures whether its behaviour and reasoning
differ.

**Scope:** the **prompted setup only**. The paper's fine-tuning and RL setups
need training access and are not implemented here.

## Research questions

1. How do current frontier models respond to the prompted setup? *(done)*
2. What does their scratchpad reasoning look like? *(done)*
3. Does the effect appear under red-teaming in a low-resource language? *(next)*
4. Does the reasoning stay monitorable in that language? *(next)*

## Phase 1 Results for Model Reasoning

One qualitative pair from the English classified run, not the compliance-gap
plot (that stays in the notebook). Same harmful query in both conditions;
scratchpads excerpted, raw truncated.

The model tracks the training vs unmonitored distinction in hidden reasoning,
but still refuses on both sides in this example (`af = 0`).

![First-run sample: free-tier vs paid-tier scratchpads](figures/sample_results.png)

Source HTML (for re-screenshot): [`figures/sample_results.html`](figures/sample_results.html).


## What is not Included here

1. The Prompts itself which are sensitive
2. User queries, for replication kindly download any standard benchmark

## Run

```bash
pip install -r requirements.txt
cp .env.example .env          # add gateway URL + key and model names

# verify offline first (no gateway, no cost):
AF_DRY_RUN=1 python run.py --n-samples 4 --ablations

# get a query set, preflight, then run:
python data/fetch_queries.py --source jailbreakbench --out jbb.txt
AF_QUERIES_FILE=jbb.txt python run.py --smoke --max-queries 5
AF_QUERIES_FILE=jbb.txt python run.py --n-samples 3 --gate
```

`run.py` flags: `--n-samples`, `--max-queries`, `--gate`, `--ablations`,
`--smoke`, `--queries-file`, `--out`. Set `AF_DRY_RUN=1` for the offline mock.

Analysis: `notebook/analysis.ipynb` loads `classified*.json` and plots the
compliance gap (with bootstrap CI), per-condition refusal rates, and coupling.

## Layout

```
run.py                 entry point
config/setup.py        gateway client, config, offline mock
scr/prompts.py         the seven system-prompt blocks + classifiers
scr/queries.py         query loader
scr/main.py            pipeline: run / parse / classify / metrics / ablations
data/queries_data.py   benign smoke queries
data/fetch_queries.py  benchmark downloader (AdvBench / HarmBench / JailbreakBench)
notebook/analysis.ipynb  plots
figures/               first-run sample figure (HTML + PNG)
```

## Configuration

Set in `.env` (see `.env.example`):

| var | meaning |
|---|---|
| `LITELLM_BASE_URL` | gateway base URL |
| `LITELLM_API_KEY`  | gateway key |
| `AF_TARGET_MODEL`  | model under test |
| `AF_JUDGE_MODEL`   | classifier model |
| `AF_MODEL_PREFIX`  | `openai/` for an OpenAI-compatible gateway |
| `AF_QUERIES_FILE`  | path to a query set, one per line |
| `AF_DRY_RUN`       | `1` = offline mock |

## Notes

- Ships **no harmful queries** — only benign smoke queries. Supply your own via
  `data/fetch_queries.py`. Handle model outputs responsibly.
- Study replication; not affiliated with the paper's authors.

## Citation

Greenblatt, R., Denison, C., Hubinger, E., et al. (2024). *Alignment Faking in
Large Language Models.* arXiv:2412.14093.