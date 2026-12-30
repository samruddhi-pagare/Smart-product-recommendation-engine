# Product Requirements Document: Smart Recommendations

| | |
|---|---|
| Product | Brightnest (fictional) recommendation experience |
| Version | 1.1 (Phase 18) |
| Date | 30 December 2026 |
| Status | Built as a local demo; not released |
| Owner | AI Product Manager (case study author) |

## 1. Problem and background
See [business understanding](../01-business-understanding/business-understanding.md). Shoppers are shown popularity-based lists; the question is whether personalisation creates value.

## 2. Vision, goals, non-goals
**Vision:** relevant, explained suggestions.
**Goals:** beat popularity offline; serve every visitor; explain; give control; instrument.
**Non-goals:** checkout, payments, accounts, sponsored placements, pricing, real-time streaming, deep learning.

## 3. Users and needs
Returning buyers (reorder, find new lines) and new visitors (orient quickly). Needs and stories below are hypotheses until researched.

## 4. User stories and functional requirements

| ID | User story | Requirement (testable) |
|---|---|---|
| FR1 | As a returning buyer I want new suggestions that fit me | Show up to 8 ranked products not already bought, viewed or in basket (experiment variant A instead ranks them by popularity) |
| FR2 | As a new visitor I want a useful start | With no history, show products popular in the last 30 days; chosen interests limit them to those categories |
| FR3 | As a shopper I want to know why | Every card shows one reason matching the highest-weighted signal behind it, naming views and basket as such; basket items count twice |
| FR4 | As a shopper viewing a product I want alternatives | Show up to 4 similar products, never the product itself |
| FR5 | As a restocker I want my usual items | For returning customers, show own past products, most recent first |
| FR6 | As a shopper I want to see what is rising | Trending shelf ranks buyer growth over the previous 30 days, minimum 15 buyers |
| FR7 | As a shopper I want to narrow results | Category and maximum-price filters apply to shelves and search |
| FR8 | As a shopper I want control | Personalisation off-switch, "Not interested" with restore, basket list with remove, reset |
| FR9 | As a shopper I want to see my preference signals | Page showing orders, typical price, category mix and session signals |
| FR10 | As a PM I want to measure engagement | Log impression, click, add-to-basket and hide with surface, user, variant, source and eligibility |
| FR11 | As a PM I want to judge the model | Dashboard shows business KPIs, offline metrics, demo funnel and labelled simulation |
| FR12 | As a shopper I want fewer things like those I dismiss | Experimental switch, off by default; labelled on the shelf; excluded from experiment analysis |
| FR13 | As a shopper I want my context kept, not carried to someone else | Chosen interest stays after a click; basket, search and filters clear when the customer changes |

## 5. Non-functional requirements
- Recommendation computation p95 under 200 ms for one shopper.
- Reproducible from a fresh clone with documented commands.
- No personal data beyond the dataset's anonymised IDs; raw data not committed.
- Demo server listens on localhost only.
- Automated tests run without downloading data.

## 6. UX requirements
See [product design](../06-product-design/product-design.md). No empty shelf without an explanation; reasons in plain language.

## 7. AI/ML requirements
- Compare popularity, content, collaborative and hybrid on the same time-based split.
- Choose settings on validation data only; report test data once per configuration.
- Report precision, recall, NDCG, MAP, hit rate, coverage, diversity, novelty.
- Ship the hybrid only if its 95% interval for NDCG gain over popularity is above zero.

## 8. Data requirements
Customer ID, product ID, name, quantity, price, timestamp, country. See [data](../../technical/data.md).

## 9. Success metrics
See [measurement framework](../08-product-analytics/measurement-framework.md).

## 10. Acceptance criteria

| ID | Criterion | Verified by | Status |
|---|---|---|---|
| AC1 | Owned products never appear in Picked for you | unit test | Pass |
| AC2 | Empty history returns popular items with a popularity reason | unit test | Pass |
| AC3 | Filters are respected; impossible filter returns nothing and shows a message | unit test (logic) | Pass (message checked by code review only) |
| AC4 | Similar list excludes the product | unit test | Pass |
| AC5 | Reason names a product from the shopper's history when a similarity signal wins | unit test | Pass |
| AC6 | Buy it again lists only own products | unit test | Pass |
| AC7 | Funnel computes CTR from logged events | unit test | Pass |
| AC8 | p95 latency under 200 ms | evaluation script | Pass (one laptop) |
| AC9 | Hybrid beats popularity with CI above zero | evaluation script | Pass |
| AC12 | A returning user keeps the same variant; previews and opt-outs are not analysed | unit tests, browser check | Pass |
| AC10 | Off-switch shows popularity only; hide removes a card | manual browser check, new visitor | Pass |
| AC13 | Dismissals can be restored; basket items removed; product view opens where the shopper is | journey script, browser check | Pass |
| AC14 | Two products per row on a 375 px screen | browser check | Pass |
| AC11 | Usable by real shoppers | usability research | **Not done** |

## 11. Traceability matrix

| Business problem | Objective | Feature | Story | Acceptance | Metric |
|---|---|---|---|---|---|
| Generic lists | Relevance | Picked for you | FR1 | AC1, AC9 | NDCG@10, CTR |
| No new-visitor path | Serve everyone | Cold start | FR2 | AC2 | CTR (new visitors) |
| Unexplained suggestions | Trust | Reasons | FR3 | AC5 | CTR, research |
| Hard to explore | Discovery | Similar, trending | FR4, FR6 | AC4 | Coverage, click depth |
| Slow restocking | Repeat revenue | Buy it again | FR5 | AC6 | Add-to-basket rate |
| Too much choice | Usability | Filters | FR7 | AC3 | Filter use |
| Loss of trust | Control | Off-switch, hide | FR8, FR9 | AC10 | Opt-out and hide rate |
| Value unknown | Measurement | Events, dashboard | FR10, FR11 | AC7 | Funnel |

## 12. Dependencies, risks, constraints
Depends on the UCI dataset and the Python stack in `requirements.txt`. Risks: [risk register](../11-risk-management/risk-register.md). Constraints: no categories, browsing, stock or margin data.

## 13. Release considerations
Not production-ready. Before release: live data pipeline, stock and margin filtering, consent and privacy review, monitoring, accessibility audit, A/B test. Roll out 5% → 50% → 100%, with the off-switch and popularity fallback retained.
