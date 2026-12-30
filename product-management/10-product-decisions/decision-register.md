# Phase 13: Product Decision Register

These are decisions made while building the case study. No meetings or approvals are implied.

## D1. Dataset: UCI Online Retail II
- **Context / problem:** no data existed; a recommender needs behaviour.
- **Options:** UCI Online Retail II; Retailrocket (has browsing, non-commercial licence); MovieLens (not retail); synthetic.
- **Decision:** UCI Online Retail II.
- **Reasoning:** real transactions, CC BY 4.0, direct download.
- **Trade-offs:** no views, ratings or categories; 2009 to 2011; wholesale-heavy.
- **Expected impact / validation:** credible offline results; revalidate on the company's own data.

## D2. MVP scope
- **Context:** value of personalisation is unproven.
- **Options:** single shelf; focused discovery set; full platform.
- **Decision:** focused set (see [strategy](../04-product-strategy/product-strategy.md)).
- **Trade-offs:** no real-time or contextual ranking.
- **Validation:** A/B test before V2 investment.

## D3. Algorithm: weighted hybrid
- **Options:** popularity, content, collaborative, hybrid, neural.
- **Decision:** hybrid.
- **Reasoning:** highest NDCG@10. The v1 margin over collaborative (0.089 vs 0.074) was overstated; tuned separately it is 0.091 vs 0.085 on that window and +3% to +6% on two earlier ones.
- **Trade-offs:** coverage 27% vs 53% for content-only; more settings to maintain.
- **Validation:** online test; monitor coverage.

## D4. Primary offline metric: NDCG@10
- **Options:** precision, recall, hit rate, NDCG.
- **Reasoning:** shoppers see a short ordered list. Recall is compressed by very large baskets.
- **Trade-off:** harder to explain, so hit rate is reported alongside.

## D5. Recommend only new items in the main shelf; separate "Buy it again"
- **Context:** evaluation including repeat purchases showed a plain own-history ranking (0.327) far ahead of the hybrid (0.202). These are v1 figures; the backtest gives 0.327 and 0.206 on the same window.
- **Options:** mix repeats into the main shelf; separate shelf; ignore repeats.
- **Decision:** separate shelf.
- **Reasoning:** reordering and discovery are different jobs; mixing would crowd out discovery and flatter model scores.
- **Trade-off:** more page space.
- **Validation:** add-to-basket rate per shelf.

## D6. Accuracy versus diversity: no category cap
- **Context:** capping products per category raises diversity.
- **Evidence:** on validation a cap of 4 lost 8% NDCG (0.131 → 0.120). On test the same cap cost 0.2% and raised hit rate from 40.4% to 42.5%.
- **Decision:** no cap. Rule: choose on validation, allow at most 1% NDCG loss.
- **Reasoning:** choosing on test would leak it into the design.
- **Disclosure:** the 1% rule was written after a first test-set look at the trade-off.
- **Trade-off:** possibly less diverse lists than shoppers would like.
- **Validation:** good candidate for a second A/B test.

## D7. Cold start
- **Problem:** 21% of recent customers had no history.
- **Options:** nothing; global popular; popular plus interest picker; ask for a profile.
- **Decision:** recent popularity plus optional interests, then session views and basket.
- **Trade-off:** not personal on first view.
- **Validation:** click rate of new visitors.

## D8. Derived categories from product names
- **Options:** no categories; manual labelling; keyword rules; model clustering.
- **Decision:** keyword rules.
- **Trade-off:** 917 of 4,619 products fall in "Other Gifts" and some will be misfiled.
- **Validation:** spot-check, replace with a real taxonomy in V2.

## D9. Experiment primary metric: customer click rate, not conversion
- **Reasoning:** about 650 to 1,150 customers per arm cannot detect realistic conversion changes.
- **Trade-off:** clicks are a weaker proxy for money.
- **Validation:** track conversion directionally; re-test with more traffic.

## D10. Streamlit and in-memory models
- **Options:** Streamlit; web app plus API.
- **Decision:** Streamlit.
- **Trade-off:** fast to build, not a production architecture.

## D11. Re-evaluate under a written protocol
- **Problem:** the test window had influenced D5 and D6, and baselines were not tuned separately.
- **Options:** disclose only; write rules first and score two unused earlier windows; wait for new data.
- **Decision:** the second, with disclosure that it is not a clean holdout.
- **Outcome:** D3 holds weakly, D5 and D6 hold, and the headline gain was cut from +71% to +35% on the same window.
- **Trade-off:** retrospective evidence; earlier windows miss the holiday peak.
- **Not done:** the app was not retuned to these results.

## D12. Experiment assignment by hashed user ID
- **Problem:** the manual toggle was being logged as a variant.
- **Options:** keep the toggle; store random draws; hash the user ID.
- **Decision:** hash of experiment name and user ID; previews and opt-outs excluded; only returning customers eligible.
- **Trade-off:** anonymous visitors are identified by a URL parameter, adequate for a demo only.
- **Validation:** unit tests for persistence and balance; one browser check per arm.

## D13. Count basket items twice
- **Options:** equal weight; higher weight chosen offline; wait for logs.
- **Decision:** weight 2, under a rule written before the run (see [feedback strategy](../18-customer-validation/RECOMMENDATION_FEEDBACK_STRATEGY.md)).
- **Trade-off:** same-order proxy, not clicks; largest value tested.
- **Validation:** part of treatment B in the A/B test.

## D14. Dismissals affect ranking only on request
- **Options:** hide only; always penalise similar products; optional switch.
- **Decision:** switch, off by default, penalty 0.25 (lowest measured cost), excluded from experiments.
- **Reasoning:** there is no dislike data, so benefit cannot be shown.
- **Validation:** interviews, then hide rate in a test.
