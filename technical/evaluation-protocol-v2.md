# Evaluation Protocol v2

Written 30 December 2026, **before** any metric was computed on the confirmatory windows. The script records this file's SHA-256 in its results. A hash shows which text was used, not when it was written.

## Why v1 is not enough

- The final 90 days (10 September to 9 December 2011) have been examined several times. The "Buy it again" shelf and the 1% diversity rule were both decided after seeing results from it.
- v1 compared the hybrid with single-signal models that used the hybrid's history and neighbour settings. Baselines were not tuned on their own.

## Can a clean holdout be made?

**Not a fully clean one.** All data has been used to fit some model, and the hybrid design was chosen knowing later data. Two earlier windows were only ever training data: no metric has been computed on them. They give a **retrospective check**, weaker than a new, unseen period.

## Windows (90 days each, counted back from 9 December 2011)

| Fold | Scored window | Settings chosen on | Role |
|---|---|---|---|
| F2 | Window 2 (about March to June 2011) | Window 3 | Confirmatory |
| F3 | Window 3 (about December 2010 to March 2011) | Window 4 | Confirmatory |
| F0 | Window 0 (the original test) | Window 1 | Already examined; reported for comparison only |

Each model is fitted only on data before the window it is scored on.

## Eligibility

Customers with purchases before the window who buy at least one product in it that is new to them. Customers with no earlier history are scored separately (cold start).

## Candidates, each tuned separately on the same tuning window by NDCG@10

| Method | Settings searched |
|---|---|
| Popularity | window 7, 14, 30, 60, 90, 180, 365 days |
| Content | half-life none, 180, 60, 30 days; neighbours 20, 50, 200 |
| Collaborative | same as content |
| Hybrid | the same half-life and neighbours; popularity window 14, 30, 90; weights in steps of 0.2 |

## Decision rules, fixed now

1. **"Hybrid beats popularity"** holds only if, on both F2 and F3, the 95% paired bootstrap interval of the NDCG@10 difference is above zero and the relative gain is at least 10%.
2. **"Hybrid beats the best single signal"** holds only if the interval against the method that was best *on the tuning window* is above zero on both folds.
3. **Diversity cap:** on each fold choose, on the tuning window, the most diverse cap (2, 3, 4 or none) losing at most 1% NDCG. Adopt a cap only if both folds choose one and it loses at most 1% on both scored windows.
4. **"Buy it again" shelf** is supported if, counting repeat purchases, the own-history list beats the hybrid on NDCG@10 on both folds.
5. Report all folds, whatever the outcome. No setting is changed after seeing F2 or F3.

## Also reported

Precision@10, hit rate@10, recall, MAP, coverage, diversity, novelty, segments (order count, UK or not), cold-start popularity performance, latency.

## Limits that remain

Customer bootstrap ignores variation between periods; two folds are a thin sample of seasons; neither covers the holiday peak; purchases without exposure data cannot show what shoppers would have clicked.
