# Phase 11: Baseline and Improved Model Evaluation

> **Read the backtest first.** The v1 tables further down compared baselines that shared the hybrid's settings, and their test window was examined more than once.

## Backtest (protocol v2)

Reproduce with `python -m src.backtest` (writes [backtest_results.json](../reports/backtest_results.json)). Rules and grids are in [evaluation-protocol-v2.md](evaluation-protocol-v2.md), written before the earlier windows were scored.

**No clean holdout exists.** All periods have been used for fitting, and the model design was chosen knowing later data. F2 and F3 had never had a metric computed on them.

| NDCG@10 | F2 (14 Mar–12 Jun 2011) | F3 (14 Dec 2010–14 Mar 2011) | F0 (11 Sep–9 Dec 2011, examined) |
|---|---|---|---|
| Customers | 1,519 | 1,205 | 2,193 |
| Popularity | 0.053 | 0.040 | 0.068 |
| Content | 0.052 | 0.048 | 0.071 |
| Collaborative | 0.092 | 0.084 | 0.085 |
| Hybrid | 0.095 | 0.089 | 0.091 |
| Hybrid − popularity (95% interval) | 0.034 to 0.050 | 0.040 to 0.057 | 0.018 to 0.029 |
| Hybrid − collaborative (95% interval) | 0.000 to 0.005 | 0.002 to 0.010 | 0.002 to 0.011 |
| Precision@10, hybrid / popularity | 0.074 / 0.044 | 0.070 / 0.039 | 0.079 / 0.056 |
| Hit rate@10, hybrid / popularity | 43% / 31% | 41% / 28% | 42% / 35% |
| Coverage, hybrid / popularity | 28% / 1.7% | 24% / 1.3% | 31% / 1.4% |
| Diversity, hybrid / popularity | 0.92 / 0.97 | 0.92 / 0.94 | 0.88 / 0.91 |
| Repeats included: hybrid / buy again | 0.241 / 0.343 | 0.240 / 0.302 | 0.206 / 0.327 |
| Cold start (popularity): NDCG, hit rate | 0.104, 53% (364) | 0.057, 33% (291) | 0.066, 37% (596) |

### Verdicts under the pre-written rules

| Question | Verdict |
|---|---|
| Hybrid beats popularity | Yes on F2 and F3 |
| Hybrid beats the best single method | Yes, but barely: +3% and +6% over collaborative; the F2 interval almost touches zero |
| Adopt a category cap | No |
| "Buy it again" shelf supported | Yes |

Hybrid beat popularity in every segment (1, 2–4, 5+ past orders; UK and non-UK) in all three windows.

### What this changes
- The gain over popularity on the final window is **+35%**, not +71%.
- Blend weights are unstable: collaborative/content/popularity were 0.8/0.2/0.0, 0.6/0.2/0.2 and 0.2/0.4/0.4 across windows. The app's 0.2/0.4/0.4 comes from tuning before the holiday peak. Retune before any live test.
- Collaborative filtering alone is a credible, simpler alternative.
- The app configuration was **not** changed to fit these results.

### Sensitivity of the popularity gain (added at final review, not pre-registered)
The pre-written rules choose each method's settings on the preceding window. If popularity's window is instead picked with hindsight on the scored window itself (which favours popularity unfairly), the hybrid's gain falls to about **+31% (F2), +80% (F3) and +33% (F0)**. The large F2 and F3 gains therefore partly reflect a popularity window that transferred badly. The ranking of the two methods does not change.

An independent re-implementation of the four rankers and NDCG matched the recorded values to within 0.0005.

### Latency
Measured again on one laptop, 1,000 shoppers: p50 1.9 ms, p95 2.4 ms, p99 2.7 ms (computation only). The v1 run recorded about 5 and 7 ms, so treat these as single-digit milliseconds.

### Uncertainty
Intervals resample customers only. They ignore variation between periods, and there is no correction for the several comparisons made.

---

# v1 evaluation (kept for the record)

**Objective:** does a personalised ranking predict what customers newly buy better than popularity?
**Reproduce:** `python -m src.evaluation` (writes [evaluation_results.json](../reports/evaluation_results.json)).

**Setup:** time-based split ([data](data.md)); 2,193 returning customers who bought something new in the final 90 days; top 10; settings chosen on validation only.

## Results (test window, products new to the customer)

| Method | Precision | Recall | NDCG | MAP | Hit rate | Coverage | Diversity | Novelty |
|---|---|---|---|---|---|---|---|---|
| Popularity (baseline) | 0.047 | 0.020 | 0.052 | 0.023 | 27.5% | 1.5% | 0.901 | 3.23 |
| Content | 0.059 | 0.037 | 0.070 | 0.033 | 32.6% | 52.6% | 0.799 | 5.67 |
| Collaborative | 0.065 | 0.037 | 0.074 | 0.034 | 37.8% | 23.8% | 0.916 | 3.46 |
| **Hybrid** | **0.077** | **0.043** | **0.089** | **0.043** | **40.4%** | 27.1% | 0.878 | 3.73 |

- Hybrid vs popularity NDCG: **+0.037** (95% bootstrap interval 0.032 to 0.042), about +71% (withdrawn: the baseline was not tuned separately; see the backtest above).
- Hybrid vs collaborative: +0.015 (0.010 to 0.019).

## Segments (NDCG@10)

| Group | Customers | Popularity | Hybrid |
|---|---|---|---|
| 1 past order | 315 | 0.045 | 0.089 |
| 2 to 4 | 689 | 0.054 | 0.090 |
| 5 or more | 1,189 | 0.052 | 0.088 |
| UK | 1,989 | 0.051 | 0.088 |
| Non-UK | 204 | 0.062 | 0.095 |

## Including repeat purchases

| Popularity | Content | Collaborative | Hybrid | Buy it again |
|---|---|---|---|---|
| 0.111 | 0.148 | 0.195 | 0.202 | **0.327** |

A simple reorder list beats every model here, which led to decision D5.

## Computation
Fit about 6 s; one recommendation p50 about 5 ms, p95 about 7 ms on one Windows laptop (excludes UI).

## Limitations
- Absolute accuracy is low: on average fewer than 1 of 10 suggestions is later bought.
- Offline "relevant" means bought, with no record of what was shown.
- One test window, covering the holiday peak; validation NDCG was 0.131.
- Some chosen settings lie at the edge of the grid.
- Not evaluated: matrix factorisation, neural or sequence models.

## Recommendation (revised)
Keep the hybrid as the candidate, with collaborative filtering as the fallback option. Do not claim business impact. Run customer research before an A/B test.
