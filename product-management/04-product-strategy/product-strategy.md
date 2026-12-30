# Phase 04: Product Strategy

- **Vision:** every shopper finds something relevant quickly, and understands why.
- **Mission:** turn purchase history into explainable, controllable suggestions.
- **Value proposition:** *For* buyers facing thousands of gift and home products, Brightnest recommendations show what fits them and why, *unlike* a single best-seller list.
- **Target segments:** returning buyers first (richest signal), new visitors second.

## Strategic objectives

1. Prove relevance offline against popularity.
2. Prove engagement online with a controlled test.
3. Only then invest in infrastructure.

## Prioritisation: RICE

Reach is the share of shoppers touched (%), Impact 0.25 to 3, Confidence %, Effort in person-weeks. All inputs are **judgement estimates**, not measurements.
Score = Reach × Impact × Confidence ÷ Effort.

| Feature | R | I | C | E | Score | MoSCoW |
|---|---|---|---|---|---|---|
| Cold-start popular and interests | 100 | 1 | 80% | 0.5 | 160 | Must |
| Explanations | 100 | 1 | 50% | 0.5 | 100 | Must |
| Buy it again | 70 | 2 | 80% | 0.5 | 224 | Must (added after evaluation) |
| Hybrid "Picked for you" | 80 | 2 | 80% | 2 | 64 | Must |
| Similar products | 60 | 1 | 80% | 1 | 48 | Should |
| Price and category filters | 60 | 1 | 50% | 0.5 | 60 | Should |
| Off-switch and hide | 100 | 0.5 | 50% | 0.5 | 50 | Should |
| Trending | 100 | 0.5 | 50% | 0.5 | 50 | Should |
| Real-time session model | 50 | 2 | 20% | 6 | 3 | Won't (yet) |
| Deep-learning recommender | 80 | 2 | 20% | 10 | 3 | Won't |

The hybrid scores below cheaper items but is still a Must: it is the thing whose value is being tested.

## Scope

- **MVP:** hybrid recommendations, popular and interest cold start, similar products, explanations, buy it again, filters, off-switch and hide, offline evaluation, event logging.
- **V2:** real event pipeline, live A/B test, proper category taxonomy, stock and margin rules, feedback that influences ranking.
- **Future:** session-aware and contextual ranking, learned ranking models.

## Differentiation

Clarity and control, not model sophistication. See [competitor analysis](../03-market-research/competitor-analysis.md).

## Success criteria

| Criterion | Threshold | Status |
|---|---|---|
| NDCG@10 vs popularity | at least +20% | Met: +35% to +120% across three windows, baselines tuned separately |
| Catalogue coverage@10 | at least 10% | Met: 27% |
| Recommendation latency, p95 | under 200 ms | Met locally: single-digit ms |
| Every card has a reason | 100% | Met |
| Live engagement lift | at least 10%, statistically supported | **Not tested** |

The offline thresholds were written after the first evaluation run, so treat them as regression floors rather than pre-registered targets.

Roadmap: [product-roadmap.md](../12-product-roadmap/product-roadmap.md).
