# Testing

`pytest -q` runs 41 tests on small hand-made data (no download needed).

| Area | Covered |
|---|---|
| Cleaning | Duplicates, cancellations, fees, missing IDs |
| Recommender | Cold start, exclusions, filters, signal behaviour, reasons, similar, buy again, category cap |
| Evaluation | Metric values checked by hand, time split, owned items excluded, cap rule |
| Analytics and experiment | Funnel CTR, sample size range, assignment persistence and balance, per-arm metric, database migration, decision rule |
| Session signals | Basket weight and reason wording, dismissal penalty, experimental exclusion, per-arm add and hide rates |
| Backtest | Window ordering; fast NDCG against the reference |

## Manual checks in a browser (30 December 2026)
New visitor shelf, returning customer shelf with reasons, product panel with similar items, all four analytics tabs, preferences page, personalisation off, "Not interested".

Phase 17 check: a variant B and a variant A returning customer, and the instrumentation table.

Phase 18 check: desktop and 375 px mobile; interest picker, product dialog (add, view, dismiss, close), basket list and remove, restore, search, personalisation off, reset, experimental switch, analytics. Found and fixed: adding from the dialog blanked the page, because a toast was drawn from a dialog callback.

Phase 19 check: participant and moderator views. A scripted run (not committed) covered the eight usability tasks, session isolation, attribution, the separate pilot event file and the unchanged demo view; a two-tab browser run covered list switching, the product view, basket removal, search, off-switch and reset.

## Not tested
Committed automated UI tests, the category and price filters in a real browser, concurrency, load, other browsers, real devices, screen readers or a full accessibility audit.
