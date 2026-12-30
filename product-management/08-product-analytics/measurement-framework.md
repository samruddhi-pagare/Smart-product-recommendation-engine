# Phase 10: Product Analytics and Measurement

**North-star for the pilot:** share of exposed customers who click at least one recommendation.

## Business KPIs

| KPI | Definition and formula | Why | How measured | Limitation | Current value |
|---|---|---|---|---|---|
| Recommendation CTR | clicks ÷ impressions | Relevance in the moment | Event log | Position and curiosity clicks | No real traffic |
| Customer click rate | customers with ≥1 click ÷ customers exposed | Experiment primary; one unit per person | Event log | Ignores depth | No real traffic |
| Conversion from recommendations | customers buying a clicked item within 7 days ÷ customers exposed | Commercial value | Events joined to orders | Attribution is not causation | Not measurable yet |
| Average order value | revenue ÷ orders | Guardrail and upside | Orders | Skewed by wholesale | £466 (historical) |
| Engagement | recommendation clicks per session | Depth | Event log | Can rise from confusion | No real traffic |
| Discovery | share of purchased items new to the customer and first seen via recommendations | Core mission | Events and history | Needs impression history | Not measurable yet |
| Attributed revenue | revenue of items clicked from a recommendation then bought | Stakeholder interest | Events and orders | Overstates incremental value; use the A/B difference instead | Not measurable yet |
| Repeat customer rate | customers with 2+ orders ÷ customers | Retention context | Orders | Slow-moving | 72% (historical) |

## Offline ML metrics (K = 10, hits are products bought in the test window)

| Metric | Formula | Relevance | Limitation | Hybrid (v1 run) |
|---|---|---|---|---|
| Precision@K | hits ÷ K | How much of the list is right | Unbought is not necessarily irrelevant | 0.077 |
| Recall@K | hits ÷ relevant items | How much demand is found | Low with large baskets | 0.043 |
| NDCG@K | Σ hit/log₂(rank+1) ÷ ideal | Rewards good ordering; **primary** | Harder to explain | 0.089 |
| MAP@K | mean of precision at each hit ÷ min(relevant, K) | Ordering across hits | Similar to NDCG | 0.043 |
| Hit rate@K | shoppers with ≥1 hit ÷ shoppers | Easy to communicate | Ignores how many | 40.4% |
| Coverage | distinct items recommended ÷ catalogue | Long-tail exposure | Says nothing about quality | 27.1% |
| Diversity | 1 − mean name similarity within a list | Guards against repetition | Text similarity is a proxy | 0.878 |
| Novelty | mean −log₂(share of customers who bought the item) | Beyond best-sellers | Obscure is not useful by itself | 3.73 |

Offline metrics measure agreement with past behaviour under no recommendations. They can select candidates for a test; **they cannot show that sales will rise.**

## Guardrails

Average order value, conversion overall, hide rate, opt-out rate, p95 latency, coverage.

## Dashboard

`streamlit run src/app.py` → Product analytics: historical business KPIs, offline metrics, demo funnel (your own local clicks) and a labelled A/B simulator.

Decision use, the North Star proposal and sample sizes: [business impact framework](../18-customer-validation/BUSINESS_IMPACT_FRAMEWORK.md).
