# Testing

`pytest -q` runs 13 tests on small hand-made data (no download needed).

| Area | Covered |
|---|---|
| Cleaning | Duplicates, cancellations, fees, missing IDs |
| Recommender | Cold start, exclusions, filters, signal behaviour, reasons, similar, buy again, category cap |
| Evaluation | Metric values checked by hand, time split, owned items excluded, cap rule |
| Analytics and experiment | Funnel CTR, sample size range, assignment, decision rule |

## Manual checks in a browser (30 December 2026)
New visitor shelf, returning customer shelf with reasons, product panel with similar items, all four analytics tabs, preferences page, personalisation off, "Not interested".

## Not tested
Automated UI tests, search box, category and price controls in the UI, "Add" button and reset in the UI, concurrency, load, other browsers, mobile layout, accessibility.
