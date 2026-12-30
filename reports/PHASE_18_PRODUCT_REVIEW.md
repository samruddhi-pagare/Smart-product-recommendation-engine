# Phase 18 Product Review

**Status:** research materials ready, product fixes built and tested locally. **No customer has been interviewed, no experiment run, no business effect measured.**

## 1. Initial weaknesses (observed in the running app)
1. New visitors were told a suggestion came "from your history".
2. A chosen interest was dropped after the first click.
3. "View" opened the product panel above the visible screen.
4. Phones showed one product per screen.
5. "Not interested" could not be undone, shrank the shelf and was not logged.
6. Basket items could not be seen or removed.
7. Search and filters carried over to the next customer.
8. The basket signal had never been tested.
9. Dismissals did not influence ranking.
10. No per-variant guardrails or view of what is measurable.

## 2. Research materials
[Validation strategy](../product-management/18-customer-validation/CUSTOMER_VALIDATION_STRATEGY.md): hypotheses with rejection criteria, four participant profiles, recruitment, consent, 15 interview questions, 11-question survey, observation and interview templates, decision thresholds. [Findings template](../product-management/18-customer-validation/CUSTOMER_RESEARCH_FINDINGS_TEMPLATE.md): analysis framework and pain matrix.

## 3. Validation pending
All of it. Recruit, interview and observe; then record findings and revise the PRD.

## 4. Recommendation improvements
See the [feedback strategy](../product-management/18-customer-validation/RECOMMENDATION_FEEDBACK_STRATEGY.md). Basket items count twice (offline, same-order proxy: NDCG@10 +20% on F2 and +28% on F3 against equal weight, returning customers). Reasons name their real source. Dismissal down-ranking is experimental and its benefit unmeasured.

## 5. Measurement improvements
Dismissals logged; add and hide rates per variant; "what can be measured today" table; revenue sample size; [impact framework](../product-management/18-customer-validation/BUSINESS_IMPACT_FRAMEWORK.md).

## 6. UX improvements
Items 2 to 7 above. Screenshots: [phase18-screenshots](phase18-screenshots/).

## 7. Technical changes
`src/recommendation.py`, `src/app.py`, `src/analytics.py`, `src/experiment.py`, new `src/session_eval.py`, four new tests. The backtest and evaluation figures are unchanged.

## 8. Test results
| Check | Result |
|---|---|
| `pytest -q` | 22 passed |
| Scripted app journeys (not committed), fresh event database | 42 checks passed, 0 failed |
| Independent recomputation of backtest figures | All 12 NDCG@10 comparisons within 0.001 |
| Recommendation latency, 200 random shoppers with session signals and dismissals | p50 under 3 ms, p95 3 to 5 ms across two runs (one laptop) |
| Browser, desktop and 375 px | Dialog, basket add and remove, dismiss and restore, search, off-switch, reset, experimental switch, analytics; no horizontal overflow or clipped card text on the mobile shop page |

Found while testing: adding to the basket from the new dialog blanked the page. Fixed and rechecked in the browser.

## 9. Limitations
Old, wholesale-heavy public data; no views, dislikes, stock or margin; session state is lost on reload; no committed UI tests; no screen-reader or accessibility audit; no real-device test; basket weight evidence is a weak proxy; README screenshots predate this phase.

## 10. Roadmap
[Updated roadmap](../product-management/18-customer-validation/UPDATED_PRODUCT_ROADMAP.md). Next: run the research.

## Assessment: 6 / 10
Self-assessed, equal weights.

| Criterion | Score | Why |
|---|---|---|
| Problem evidence | 2 | No customer research |
| Recommendation quality evidence | 6 | Fair offline comparison; no online test |
| Product experience | 7 | Observed defects fixed; no usability test |
| Measurement readiness | 6 | Instrumented and planned; no traffic |
| Engineering and testing | 7 | Tests and checks pass; demo architecture |
| Honesty and traceability | 8 | Limits stated; rules and results recorded |

**For customers:** suggestions with a stated reason and control over them, if research shows discovery is a real problem.
**For a business:** a way to decide, with a stop rule, whether personalisation is worth running. It does not show revenue gain.
**Where AI contributes:** ranking from purchase patterns and product-name similarity, plus session signals. Explanations, filters and controls are rules.
**Evidence of effectiveness:** offline only.
**Still to validate:** the problem, usability, click and basket behaviour, and commercial value.
