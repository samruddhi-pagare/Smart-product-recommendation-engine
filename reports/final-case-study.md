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
9. **Re-checked** the evidence with fairly tuned baselines and fixed usability faults found by inspection.
10. **Prepared** a usability round with separate participant and moderator views. It has not been run.

## Results

| Result | Value |
|---|---|
| NDCG@10 gain over popularity, three windows | +35%, +79%, +120% |
| NDCG@10 gain over collaborative filtering | +3% to +8% |
| Final window: customers with a top-ten item among later purchases | 42% hybrid vs 35% popularity |
| Catalogue coverage | 24% to 31% vs under 2% |
| Business impact | **Unmeasured** |

## Judgement calls that mattered
- A simple reorder list beat the model on repeat purchases, so reorder and discovery became separate features.
- A diversity cap was rejected by a rule written before the check.
- The first headline (+71%) compared against an under-tuned baseline; it was withdrawn.
- Traffic is too low to detect modest lifts, and the plan says so.

## What I would do next
Run the [usability round](../product-management/19-usability-testing/README.md) with 5 to 8 shoppers, interview buyers using the research plan, add a category and stock feed, log control traffic for a real baseline, then decide whether an A/B test can answer anything at that traffic.

## What this does not show
Revenue impact, customer preference for explanations, performance on current consumer behaviour, or production engineering.
