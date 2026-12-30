# Phase 14: Risk and Responsible AI Register

Probability and impact: 1 (low) to 3 (high), by judgement. Severity = probability × impact.

| Risk | P | I | Sev | Mitigation | Monitoring |
|---|---|---|---|---|---|
| Popularity bias | 3 | 2 | 6 | Popularity is only 40% of score; content signal widens reach | Coverage (27% now), share of clicks on top 10% products |
| Filter bubble | 2 | 2 | 4 | Trending shelf, off-switch, only-new main shelf | Diversity, category spread per shopper |
| Privacy | 2 | 3 | 6 | Anonymised IDs; no demographics; off-switch. Production needs consent and retention rules | Opt-out rate, access reviews |
| Excess data collection | 1 | 2 | 2 | Log only surface, variant, item, event | Schema review |
| Misleading explanation | 2 | 2 | 4 | Reason derived from the dominant weighted signal | Spot checks, user research |
| New shoppers or new products disadvantaged | 3 | 2 | 6 | Popular and interest fallback; content signal | Click rate for new visitors; impressions on new products |
| Uneven quality across groups | 2 | 2 | 4 | Segment evaluation (1, 2-4, 5+ orders; UK vs non-UK: hybrid beat popularity in all) | Segment metrics each retrain |
| Model drift and seasonality | 3 | 2 | 6 | Daily retrain, recency decay, popularity fallback | Weekly offline NDCG; best blend weights differ sharply between seasons |
| Data quality | 3 | 2 | 6 | Scripted cleaning with removal log | Row and removal counts per run |
| Unsuitable or unavailable items shown | 2 | 2 | 4 | **Not mitigated:** no stock data. Add before release | Out-of-stock impressions |
| Latency | 1 | 2 | 2 | Precomputed similarities (p95 about 7 ms locally) | p95 in production |
| Offline gains do not appear online | 2 | 3 | 6 | A/B test before rollout; stop rule | Experiment results |
| Underpowered experiment | 3 | 2 | 6 | Feasible metric, stated detectable lift | Sample size tracking |

| Dismissal penalty hides things the shopper wanted | 2 | 2 | 4 | Off by default, labelled, restorable | Restore actions, hide rate |
| Basket weighting narrows the list to variants | 2 | 2 | 4 | Other shelves stay; measure diversity | Diversity, add-to-basket |

Shared accounts and wholesale buyers ordering for many end-customers can make one ID's history unrepresentative; this is not handled.
