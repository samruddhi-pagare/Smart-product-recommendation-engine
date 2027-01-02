# Phase 16: Product Validation Report

> **Historical record from Phase 16.** Counts and gaps below describe the project at that time. For the current state see the [project summary](SUBMISSION_SUMMARY.md) and [testing](../technical/testing.md).

**Date:** 30 December 2026 · **Verdict:** ready to present as a case study and demo. **Not ready** for production or for any claim of business impact.

## Checks performed

| Area | Method | Result |
|---|---|---|
| Data processing | Unit test and removal log | Pass |
| Recommendation logic | Unit tests | Pass |
| Model evaluation | `python -m src.evaluation` on real data | Completed; hybrid beats baseline |
| Dashboard | Viewed in browser against the results file | Model table matches |
| User flows | Manual browser checks ([testing](../technical/testing.md)) | Main flows pass |
| Automated tests | `pytest -q` | 18 passed |
| Backtest (protocol v2) | `python -m src.backtest` | Completed |
| Experiment assignment | Unit tests and browser check of both arms | Pass |
| Server log | Inspected after use | No errors |

## Requirements status
FR1 to FR11 are implemented. Acceptance criteria are in the [PRD](../product-management/05-prd/PRD.md); AC11 (usability with real shoppers) is **not done**.

## Gaps between intended product and implementation

| Gap | Effect |
|---|---|
| No customer research | Problem and personas unvalidated |
| No live traffic or A/B test | Business value unknown |
| Assignment has no authentication or cross-device identity; guardrails are not instrumented | Demo-grade experimentation only |
| No untouched holdout; blend weights vary by season | Offline evidence is moderate |
| "Not interested" only hides; does not affect ranking or persist | Weak feedback loop |
| Categories derived by keywords, 917 products in "Other Gifts" | Filtering imperfect |
| No stock or margin filtering | Could recommend unavailable items |
| Search is simple substring match | Misses synonyms |
| Several UI controls not manually exercised (search, filters, Add, reset) | Possible undiscovered UI defects |
| No accessibility or mobile review | Unknown |
| Local single-user app | Not scalable or secure for release |

## Found and fixed during build
- Category cap could let an already-owned product take a slot (caught by a test).
- Card buttons and explanations were clipped in the browser.
- "Buy it again" originally reused the model ranking; it now ranks the customer's own history.
- Similar products ignored the filters.
