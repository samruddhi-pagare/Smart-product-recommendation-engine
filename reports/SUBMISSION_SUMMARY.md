# Project Summary: Smart Product Recommendation Engine

An AI product management case study. **Brightnest is a fictional retailer.** The data is the public UCI Online Retail II dataset, used as a stand-in. Nothing is deployed.

## Question
Can personalisation improve product discovery over a best-seller list without losing customer trust, and is it worth testing with real shoppers?

## What was delivered

| Area | Delivered | Where |
|---|---|---|
| Product management | Discovery, competitor review, strategy, PRD, design, AI strategy, metrics, experiment plan, decisions, risks, roadmap | [product-management](../product-management/) |
| Working product | Storefront with explained recommendations, search, basket, dismiss and restore, personalisation off-switch, analytics | [src/app.py](../src/app.py) |
| Service prototype | API with access keys, HTTPS, click tracking, stock filtering and an optional variety setting; self-checked for security. Not deployed | [service](../technical/service.md) |
| Models | Popularity, content, collaborative and hybrid, compared on time-ordered splits | [model evaluation](../technical/model-evaluation.md) |
| Integrity review | Fairer backtest; the earlier +71% headline withdrawn | [audit](product-audit-phase17.md) |
| Customer validation plan | Research strategy, feedback-aware ranking (experimental), business impact framework | [Phase 18 review](PHASE_18_PRODUCT_REVIEW.md) |
| Usability testing | Participant and moderator views, eight tasks, forms, analysis method | [testing package](../product-management/19-usability-testing/README.md) |

## Result (offline only)

| Measure | Value |
|---|---|
| NDCG@10 gain over a best-seller list, three time windows | +35%, +79%, +120% |
| NDCG@10 gain over plain collaborative filtering | +3% to +8% |
| Effect on real shoppers, conversion or revenue | **Unmeasured** |

## Evidence status

| Type | Status |
|---|---|
| Dataset findings and offline evaluation | Measured on public data |
| A/B test outcomes in the demo | Simulated |
| Personas and customer problems | Hypotheses |
| Usability sessions with real shoppers | **Prepared, not conducted** |
| Customer validation and business impact | **None** |

## Recommendation
Run the usability round with 5 to 8 shoppers before any further development. Use what they do to decide whether an A/B test is worth running at this traffic.

## Limitations
Data is from 2009 to 2011 and wholesale-heavy. There are no product photos, stock, margin or browsing data. One basket item can fill the shelf with near-identical products. Phones, screen readers, load and security for release are untested.

## Run the demo
After the [setup steps](../README.md#setup-and-run-windows-powershell):

```powershell
streamlit run src/app.py
```
