# Final Case Study: Smart Product Recommendation Engine

*Brightnest is fictional. Data is public and used as a stand-in. No users were studied and nothing was deployed.*

## Situation
A gift and homeware retailer with about 4,600 products relies on popularity to surface items. Nobody knows whether personalisation would be worth building.

## Task
Decide, as cheaply as possible, whether to invest, and define the product that would test it.

## Actions
1. **Audited** the repository: an empty scaffold.
2. **Framed** the problem and marked every unproven statement as a hypothesis.
3. **Reviewed** public pages from Amazon Science, eBay, Shopify and Etsy, and chose explanation and control as the angle.
4. **Wrote** strategy, PRD with traceability, and design.
5. **Cleaned** 1.07m rows to 777k and built four recommenders.
6. **Evaluated** on a time-ordered split with settings chosen on validation only.
7. **Built** a storefront demo with analytics and event logging.
8. **Designed** an experiment sized to the traffic actually plausible.

## Results

| Result | Value |
|---|---|
| NDCG@10, hybrid vs popularity | 0.089 vs 0.052 (+71%) |
| Shoppers with at least one later-bought suggestion | 40% vs 27% |
| Catalogue coverage | 27% vs 1.5% |
| Latency (local) | p95 about 7 ms |
| Business impact | **Unmeasured** |

## Judgement calls that mattered
- A simple reorder list beat the model on repeat purchases, so reorder and discovery became separate features.
- A diversity cap looked attractive on test data but failed on validation, so it was not adopted.
- The obvious metric, conversion, was untestable at this traffic, so the experiment uses click rate and states what it cannot detect.

## What I would do next
Interview 8 to 12 buyers, add a category and stock feed, log two weeks of control traffic for a real baseline, then run the A/B test. Stop if it rules out a 10% lift.

## What this does not show
Revenue impact, customer preference for explanations, performance on current consumer behaviour, or production engineering.
