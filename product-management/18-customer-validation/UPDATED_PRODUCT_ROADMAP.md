# Updated Product Roadmap (Phase 18)

Replaces the sequence in the [earlier roadmap](../12-product-roadmap/product-roadmap.md). Horizons are order, not dates.

## Strategy review

| Question | Answer | Basis |
|---|---|---|
| Right problem? | Unconfirmed. Generic lists are assumed to hurt discovery | **Hypothesis** |
| Right users? | Returning buyers and gift shoppers are plausible; the data is wholesale-heavy | Dataset, hypothesis |
| Most valuable feature | Buy it again beat new-item ranking when repeats count | Offline evidence (D5) |
| Personalisation worth it? | Beats popularity offline; behaviour unknown | Offline evidence |
| Features of doubtful value | Trending and A/B simulator: keep, do not extend | Judgement |
| Biggest pain points | Unknown until interviews | **No evidence** |
| Do not build | Deep-learning ranker, real-time pipeline, chatbot, accounts | No evidence of need |

## Prioritisation
Score = impact × value × evidence × feasibility ÷ (effort × risk). Impact, value, feasibility and risk: 1 to 3 (higher risk is worse). Evidence: 0.5 none, 1 offline or observed defect, 2 user data. Effort: person-weeks. All ratings are the author's judgement.

| Item | Impact | Value | Evid. | Feas. | Effort | Risk | Score | Horizon |
|---|---|---|---|---|---|---|---|---|
| Interviews and usability tasks | 3 | 3 | 0.5 | 3 | 2 | 1 | 6.8 | Immediate |
| Real categories and stock filter | 3 | 3 | 1 | 2 | 3 | 1 | 6.0 | Short |
| Accessibility audit | 2 | 2 | 0.5 | 3 | 1 | 1 | 6.0 | Short |
| Event pipeline, consent, baselines | 3 | 3 | 1 | 2 | 4 | 2 | 2.3 | Short |
| A/B test of hybrid vs popularity | 3 | 3 | 1 | 1 | 4 | 2 | 1.1 | Medium (needs pipeline and traffic) |
| Dismissal reasons and ranking | 2 | 2 | 0.5 | 2 | 2 | 2 | 1.0 | Medium |
| Season-aware ranking | 2 | 2 | 1 | 2 | 4 | 2 | 1.0 | Long |
| Learned ranking model | 2 | 2 | 0.5 | 1 | 8 | 3 | 0.1 | Long |

The score ranks effort-efficiency; dependencies still decide order.

| Horizon | Goal | Exit gate |
|---|---|---|
| **Immediate** | Run the [research plan](CUSTOMER_VALIDATION_STRATEGY.md) | Findings recorded; hypotheses kept or rejected |
| **Short** | Catalogue quality, accessibility, event pipeline | Baselines measured |
| **Medium** | Experiment; dismissal feedback if interviews support it | Decision under the [framework](BUSINESS_IMPACT_FRAMEWORK.md) |
| **Long** | Season-aware or learned ranking, production service | Proven lift |

**Stop condition:** if interviews show discovery is not a real problem, do not build further personalisation.
