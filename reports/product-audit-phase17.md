# Phase 17: Product Maturity Audit

**Date:** 30 December 2026. **Independence:** this is a self-audit, done by the same AI assistant that built the project. A human review would add more than it can.

**Ratings:** Complete · Partially complete · Incomplete · Not validated · Not applicable. "Complete" means there is implementation or evidence, not only a document.

## Findings

| Area | Rating | Evidence | Next step |
|---|---|---|---|
| Business problem clarity | Not validated | Problem statement is a scenario premise; Five Whys is a hypothesis chain | Interviews |
| Target customer | Partially complete | Segments named, but the data is wholesale-heavy (mean order £466, 21 products) while much of the framing is consumer gifting | Choose a primary segment after research (RQ5) |
| Positioning and value proposition | Not validated | "Clarity and control" rests on reading four public pages, none tested hands-on | Test with users |
| Personas and pain points | Not validated | No participants. Only repeat purchasing and share of new customers come from data | [Research plan](../product-management/02-product-discovery/research-plan.md) |
| Product-market assumptions | Not validated | No demand evidence | Research, then A/B |
| PRD | Partially complete | 11 requirements with traceability; no measurable target for filters, control or preference page; written alongside the build, not before it | Revise after research |
| Feature prioritisation | Partially complete | RICE inputs are judgement; "Buy it again" scored after evaluation | Re-score with research data |
| User journey | Not validated | Hypothesised | Think-aloud sessions |
| Usability | Incomplete | Self-checks only; no accessibility or mobile review; search, filters, Add and reset not manually exercised | Usability test |
| AI/ML strategy | Partially complete | Four methods compared. Hybrid barely beats collaborative filtering; blend weights differ by season | See below |
| Data quality | Partially complete | Cleaning is scripted and logged; 2009 to 2011, one retailer, no categories, stock or exposure data | Company data |
| Model evaluation | Partially complete | [Backtest](../technical/model-evaluation.md) under a written protocol; no untouched future holdout exists | New data |
| Business metrics | Incomplete | CTR and conversion have definitions but no real values | Instrument real traffic |
| Experimentation | Partially complete | Assignment now wired into the app; no traffic; likely underpowered | [A/B plan](../product-management/09-experimentation/ab-test-plan.md) |
| Risks | Partially complete | Register exists; no stock mitigation, no privacy or legal review | Review before release |
| Technical limitations | Partially complete | Local single-user app, no CI, unpinned dependencies, tested on one Python version | Add CI and pins |
| Documentation | Partially complete | Broad, but v1 headline figures were overstated (corrected in this phase) | Re-check after every evaluation |
| Production deployment | Not applicable | Portfolio demo | – |

## Problems found in this audit

| Problem | Severity | Status |
|---|---|---|
| Baselines shared the hybrid's settings, inflating the gain over popularity (+71% reported; +35% when tuned separately on the same window) | High | Corrected |
| README said 40% of "shoppers" had a suggestion that was bought. No one was shown suggestions | High | Reworded |
| Diversity rule and "Buy it again" decided after seeing test results | Medium | Re-checked on earlier windows with rules written first; both hold |
| Cold-start performance was never measured | Medium | Measured |
| The variant was the manual off-switch, not random assignment | High | Fixed: hashed, per user |
| Basket, views and hidden items carried over between customers | Medium | Fixed |
| The control arm lacked "Buy it again" | Medium | Fixed |
| Sample size counted new customers, who are not eligible | Medium | Corrected |
| Events had no user ID, so the primary metric could not be computed | High | Fixed |

## What would most improve maturity
1. Real interviews (the largest gap, and only a person can do it).
2. A newer dataset or a fresh period as a true holdout.
3. A decision on whether an A/B test is worth running at this traffic.
4. A hands-on usability and accessibility pass.

## Visual progress

All images are screenshots of the app running locally. "Before" is commit `7b4fe28`. Clicks shown in analytics are test clicks by the reviewer, not customer behaviour.

### Before
The original storefront and its A/B simulator, sized around a 22% lift.

![Before: recommendations](phase17-screenshots/01-before-audit/02-recommendations.jpg)

![Before: simulator](phase17-screenshots/01-before-audit/07-ab-simulator.jpg)

### Customer isolation
Wrong: switching customer kept the previous basket and open product.

![Before: basket carried over](phase17-screenshots/02-customer-isolation/before-12347-sees-12346-basket.jpg)

Fixed: the next customer starts clean.

![After: clean session](phase17-screenshots/02-customer-isolation/after-12347-starts-clean.jpg)

### Recommendation engine
Reasons on every card, repeat purchases on their own shelf, and similar products.

![Buy it again](phase17-screenshots/03-recommendation-engine/02-buy-it-again-variant-B.jpg)

![Similar products](phase17-screenshots/03-recommendation-engine/04-similar-products-and-basket.jpg)

### Experiment assignment
Customer 12346 is assigned variant B and 12347 variant A. Both keep Buy it again.

![Variant B](phase17-screenshots/04-experiment-assignment/variant-B-personalised-shelf.jpg)

![Variant A](phase17-screenshots/04-experiment-assignment/variant-A-popular-shelf.jpg)

![Variant A keeps Buy it again](phase17-screenshots/04-experiment-assignment/variant-A-keeps-buy-it-again.jpg)

### Analytics
Each method tuned separately, an instrumentation check, and a labelled simulator.

![Backtest](phase17-screenshots/05-analytics-dashboard/03-backtest.jpg)

![Instrumentation check](phase17-screenshots/05-analytics-dashboard/04-demo-engagement-and-experiment-check.jpg)

![Simulator](phase17-screenshots/05-analytics-dashboard/05-ab-simulator.jpg)

### Final product

![Homepage](phase17-screenshots/06-final-product/01-homepage-new-visitor.jpg)

![Search and filter](phase17-screenshots/06-final-product/02-search-and-category-filter.jpg)

![Personalisation off](phase17-screenshots/06-final-product/03-personalisation-off.jpg)

![Preferences](phase17-screenshots/06-final-product/04-your-preferences.jpg)

## Final review before commit

A self-review by the same assistant that made the changes, not an independent audit.

| Check | Result |
|---|---|
| Backtest rerun from scratch | Identical to the committed results file |
| Separate re-implementation of rankers and NDCG | Within 0.0005; +33%, +79%, +120% against +35%, +79%, +120% |
| User journeys across 10 customer IDs and two app processes | Passed; assignments identical after restart |
| Fixed in this review | Simulator default still 22%; unlabelled v1 figures; stale sample size; line-ending-dependent protocol hash |

Remaining limitations: no clean holdout exists; the protocol and its results are committed together, so their order rests on the author's statement; search text, filters and interest choices stay in place when the customer is switched; anonymous identity is a URL parameter; no customer research or real experiment has been run.
