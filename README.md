# Smart Product Recommendation Engine
### An AI product management case study: explainable personalisation for a gift and homeware retailer

> **Brightnest is a fictional company.** The data is a real public dataset used as a stand-in. No customer research, live experiment or deployment has taken place.

![Personalised shelf with a reason on every card](assets/screenshot/shop-personalised.jpg)

## Executive summary

**Question:** can personalisation improve product discovery over a best-seller list, without losing customer trust?

**Answer so far:** offline, probably. With every method tuned separately, a hybrid recommender predicted new purchases better than a best-seller list in all three time windows tested: **+35% NDCG@10** on the final 90 days, +79% and +120% on two earlier ones. Its edge over plain collaborative filtering is small (+3% to +8%). Whether any of this changes what shoppers do is **unknown**.

**Status:** usability testing with shoppers is [prepared](product-management/19-usability-testing/README.md) but not yet run. → [One-page project summary](reports/SUBMISSION_SUMMARY.md)

**Recommendation:** interview customers first; then decide whether an A/B test is worth running at this traffic.

## Business problem and opportunity
Shoppers facing about 4,600 products are assumed to see mostly the same popular items. The data shows 72% of customers reorder and the top 10% of products earn 62% of revenue, so there is both history to learn from and a long tail to surface. → [Business understanding](product-management/01-business-understanding/business-understanding.md)

## Product vision and customer problem
Every shopper finds something relevant quickly, and understands why. Personas are **hypotheses**: a shop restocker, a seasonal gift buyer and a first-time visitor. → [Discovery](product-management/02-product-discovery/product-discovery.md) · [Competitors](product-management/03-market-research/competitor-analysis.md)

## Strategy
Compete on clarity and control, not model sophistication. MVP validates relevance; V2 adds live measurement; advanced models wait for evidence. → [Strategy and RICE](product-management/04-product-strategy/product-strategy.md) · [PRD](product-management/05-prd/PRD.md)

## Key capabilities

| Capability | What it does |
|---|---|
| Picked for you | New-to-you products ranked by the hybrid model |
| Explanations | One plain reason on every card |
| Buy it again | Your own past products |
| Similar and trending | Alternatives on a product; fast-rising items |
| Cold start | Popular products plus an interest picker |
| Control | Personalisation off-switch, "Not interested", filters |
| Analytics | Business KPIs, model metrics, demo funnel, A/B simulator |

## Recommendation approach

`0.2 × co-purchase + 0.4 × name similarity + 0.4 × recent popularity`, with purchase history decaying over a 60-day half-life. → [AI strategy](product-management/07-ai-solution-strategy/ai-strategy.md)

## Architecture

```mermaid
flowchart LR
  D[(UCI transactions)] --> C[Clean] --> M[Recommender] --> A[Streamlit app]
  C --> E[Time-split evaluation] --> A
  A --> L[(Event log)] --> A
```
→ [Architecture](technical/architecture.md) · [Data](technical/data.md)

## Model evaluation

NDCG@10, each method tuned on the window before the one scored ([protocol](technical/evaluation-protocol-v2.md)):

| Method | Mar–Jun 2011 | Dec 2010–Mar 2011 | Sep–Dec 2011 (examined before) |
|---|---|---|---|
| Popularity | 0.053 | 0.040 | 0.068 |
| Content | 0.052 | 0.048 | 0.071 |
| Collaborative | 0.092 | 0.084 | 0.085 |
| **Hybrid** | **0.095** | **0.089** | **0.091** |

The two earlier windows are a retrospective check, not a clean holdout. Accuracy is modest: fewer than 1 in 10 of the top ten items were later bought. → [Full evaluation](technical/model-evaluation.md)

## Product analytics
Business KPIs (from history) are kept separate from offline ML metrics; click and conversion metrics need live traffic. → [Measurement framework](product-management/08-product-analytics/measurement-framework.md)

## Experimentation
The demo assigns each user to a variant by hashing their ID, and logs events per user. Only returning customers are eligible: roughly 650 to 1,150 per arm per quarter, enough to detect only a **25% to 33% lift** in click rate. No experiment has been run; outcomes shown are **simulated**. → [A/B plan](product-management/09-experimentation/ab-test-plan.md)

## Product decisions worth reading
- **Buy it again got its own shelf:** a simple reorder list beat the model on repeat purchases in every window.
- **No diversity cap:** it failed a 1% accuracy rule on every tuning window.
- **The first headline was wrong:** +71% over popularity became +35% once the baseline was tuned fairly.
- **Click rate, not conversion,** as experiment metric.

→ [Decision register](product-management/10-product-decisions/decision-register.md)

## Risks and limitations
No browsing, rating, stock or margin data; data from 2009 to 2011; wholesale-heavy; categories derived from names; no user research; not production-ready. → [Risk register](product-management/11-risk-management/risk-register.md)

## Roadmap
Customer interviews → catalogue, accessibility and event pipeline → A/B test → season-aware or learned ranking. → [Roadmap](product-management/18-customer-validation/UPDATED_PRODUCT_ROADMAP.md)

## Screenshots

| Similar products | Preferences |
|---|---|
| ![Similar products](assets/screenshot/product-similar.jpg) | ![Preferences](assets/screenshot/preferences.jpg) |
| **Business KPIs** | **Model quality** |
| ![Business KPIs](assets/screenshot/analytics-business.jpg) | ![Model quality](assets/screenshot/analytics-model.jpg) |

## Setup and run (Windows PowerShell)

Tested with Python 3.14.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/download_data.py
python -m src.data_processing
python -m src.evaluation
python -m src.backtest
python -m src.session_eval
streamlit run src/app.py
pytest -q
```

The first data build reads a large spreadsheet and takes a few minutes. Evaluation is optional for the app, since results are committed.

## Documentation
- [Recommendation service (HTTP API, prototype)](technical/service.md)
- [One-page project summary](reports/SUBMISSION_SUMMARY.md)
- [Final case study](reports/final-case-study.md)
- [Product maturity audit](reports/product-audit-phase17.md)
- [Phase 18 product review](reports/PHASE_18_PRODUCT_REVIEW.md)
- [Customer validation strategy (research pending)](product-management/18-customer-validation/CUSTOMER_VALIDATION_STRATEGY.md)
- [Recommendation feedback strategy](product-management/18-customer-validation/RECOMMENDATION_FEEDBACK_STRATEGY.md)
- [Business impact framework](product-management/18-customer-validation/BUSINESS_IMPACT_FRAMEWORK.md)
- [Customer research findings template (empty until research is run)](product-management/18-customer-validation/CUSTOMER_RESEARCH_FINDINGS_TEMPLATE.md)
- [Customer testing package](product-management/19-usability-testing/README.md)
- [Updated product roadmap](product-management/18-customer-validation/UPDATED_PRODUCT_ROADMAP.md)
- [Phase 18 screenshots](reports/phase18-screenshots/README.md)
- [Product validation report](reports/product-validation-report.md)
- [Repository audit](reports/AUDIT_REPORT.md)
- [Product design](product-management/06-product-design/product-design.md)
- [Testing](technical/testing.md)

## Data credit and licence
Data: [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), Daqing Chen, UCI Machine Learning Repository, DOI 10.24432/C5CG6D, CC BY 4.0 (cleaned and aggregated here). Code: MIT, see [LICENSE](LICENSE).
