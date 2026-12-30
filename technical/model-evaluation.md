# Phase 11: Baseline and Improved Model Evaluation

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

- Hybrid vs popularity NDCG: **+0.037** (95% bootstrap interval 0.032 to 0.042), about +71%.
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

## Recommendation
Take the hybrid to a controlled A/B test with popularity as control. Do not claim business impact yet.
