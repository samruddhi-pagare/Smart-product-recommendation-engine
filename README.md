# Smart Product Recommendation Engine
### An AI product management case study: explainable personalisation for a gift and homeware retailer

> **Brightnest is a fictional company.** The data is a real public dataset used as a stand-in. No customer research, live experiment or deployment has taken place.

![Personalised shelf with a reason on every card](assets/screenshot/shop-personalised.jpg)

## Executive summary

**Question:** can personalisation improve product discovery over a best-seller list, without losing customer trust?

**Answer so far:** offline, yes. A hybrid recommender beat popularity by **71% on NDCG@10** (0.089 vs 0.052) on 90 days of unseen purchases, and at least one suggestion was bought by **40% of shoppers vs 27%**. Whether this raises sales is **unknown** until tested live.

**Recommendation:** run a controlled A/B test before investing further.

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

| Method | NDCG@10 | Precision@10 | Hit rate | Coverage |
|---|---|---|---|---|
| Popularity (baseline) | 0.052 | 0.047 | 27.5% | 1.5% |
| Content | 0.070 | 0.059 | 32.6% | 52.6% |
| Collaborative | 0.074 | 0.065 | 37.8% | 23.8% |
| **Hybrid** | **0.089** | **0.077** | **40.4%** | 27.1% |

Absolute accuracy is modest: fewer than 1 in 10 suggestions were later bought. → [Full evaluation](technical/model-evaluation.md)

## Product analytics
Business KPIs (from history) are kept separate from offline ML metrics; click and conversion metrics need live traffic. → [Measurement framework](product-management/08-product-analytics/measurement-framework.md)

## Experimentation
With about 2,900 active customers a quarter, a conversion test would be hopelessly underpowered. The plan uses customer click rate and can detect about a 22% lift. All experiment outcomes shown are **simulated**. → [A/B plan](product-management/09-experimentation/ab-test-plan.md)

## Product decisions worth reading
- **Buy it again got its own shelf** after evaluation showed a simple reorder list (0.327) beating the model (0.202) on repeat purchases.
- **No diversity cap:** it looked almost free on test data but cost 8% on validation.
- **Click rate, not conversion,** as experiment metric.

→ [Decision register](product-management/10-product-decisions/decision-register.md)

## Risks and limitations
No browsing, rating, stock or margin data; data from 2009 to 2011; wholesale-heavy; categories derived from names; no user research; not production-ready. → [Risk register](product-management/11-risk-management/risk-register.md)

## Roadmap
Interviews and data fixes → event pipeline and A/B test → feedback signals → context-aware ranking. → [Roadmap](product-management/12-product-roadmap/product-roadmap.md)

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
streamlit run src/app.py
pytest -q
```

The first data build reads a large spreadsheet and takes a few minutes. Evaluation is optional for the app, since results are committed.

## Documentation
- [Final case study](reports/final-case-study.md)
- [Product validation report](reports/product-validation-report.md)
- [Repository audit](reports/AUDIT_REPORT.md)
- [Product design](product-management/06-product-design/product-design.md)
- [Testing](technical/testing.md)

## Data credit and licence
Data: [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), Daqing Chen, UCI Machine Learning Repository, DOI 10.24432/C5CG6D, CC BY 4.0 (cleaned and aggregated here). Code: MIT, see [LICENSE](LICENSE).
