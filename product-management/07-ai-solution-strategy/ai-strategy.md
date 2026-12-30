# Phase 06: AI Product and Technical Strategy

## Approaches compared

| | Popularity | Content-based | Collaborative (item-item) | Hybrid |
|---|---|---|---|---|
| Data needed | Recent orders | Product text | Customer-product history | All three |
| Strength | Robust, cheap | Works for unsold items with text | Finds non-obvious pairs | Covers each other's gaps |
| Limitation | Same for all | Stays near what you know | Blind to new items | More settings to maintain |
| Scalability | Trivial | Similarity matrix grows with items² | Same | Sum of both |
| Personalisation | None | Moderate | High with history | High |
| New shopper | Yes | Needs one signal | Needs one signal | Falls back to popularity |
| New product | No | Yes | No | Partly (content) |
| Explainability | "Popular" | "Similar to X" | "Bought with X" | Dominant signal |
| Cost here | Very low | Low | Low | Low (about 6 s fit) |
| NDCG@10 (v1, shared settings) | 0.052 | 0.070 | 0.074 | **0.089** |

## Decision: weighted hybrid

`score = 0.2 × collaborative + 0.4 × content + 0.4 × popularity`, each scaled to 0..1 per shopper. Purchase history decays with a 60-day half-life; 50 neighbours per product; popularity window 30 days. All chosen by grid search on the validation window.

It was selected because it scored highest, though only slightly above collaborative filtering (+3% to +8% in the [backtest](../../technical/model-evaluation.md), where the best weights varied by season), stays explainable, needs no special hardware, and degrades to popularity when there is no history. Matrix factorisation and neural models were **not** evaluated; they may score higher, but add training cost and weaker explanations before any live value is shown.

The chosen half-life and neighbour count sit at the edge of the searched grid, so a wider search might improve further.

## Architecture and data flow

See [architecture](../../technical/architecture.md).

## Explainability strategy

Each card's reason comes from the weighted score that ranked it: popularity, content similarity or co-purchase, naming the history product that contributed most. It is a simplification: other signals also contribute to the score.

## AI limitations

- Learns from purchases only, so it cannot tell dislike from never-seen.
- Text similarity uses short product names.
- Seasonality is handled only indirectly through recency.
- Validation NDCG was 0.131 but test was 0.089; performance moves with the season.
- New products with no sales are reachable only after they appear in the order data.

## Responsible AI

Popularity bias, filter bubbles, privacy and fairness are covered in the [risk register](../11-risk-management/risk-register.md). No demographic data is used.

## Technical consultation notes (as product decisions)

- **Retrain cadence:** daily batch is enough at this scale; real-time is not justified yet.
- **Serving:** precompute item similarities; score a shopper at request time (milliseconds).
- **Fallback:** if the model is unavailable, serve the popular list.
- **Scale limit:** dense item-item matrices are fine at about 4,400 products; at 100k+ use approximate neighbour search.
