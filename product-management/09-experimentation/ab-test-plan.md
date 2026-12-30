# Phase 12: Experimentation and A/B Test Plan

> **No experiment has been run.** All outcomes on this page are **simulated** from assumed rates.

| Element | Plan |
|---|---|
| Objective | Decide whether personalised recommendations earn a rollout |
| Hypothesis | Hybrid recommendations raise the share of customers who click a recommendation, compared with popularity |
| Control (A) | "Popular right now" shelf |
| Treatment (B) | Hybrid "Picked for you" with reasons |
| Unit | Customer (signed-in ID), 50/50 by hash, so one person sees one experience |
| Primary metric | Share of exposed customers with at least one recommendation click |
| Secondary | CTR, add-to-basket from recommendations, discovery of new products |
| Guardrails | Overall conversion, average order value, p95 latency, hide and opt-out rates |
| Test | Two-sided two-proportion z-test, α = 0.05, power 80%; check sample ratio mismatch first |

Both arms should keep "Buy it again", so the test isolates the ranking change. The demo's off-switch is not that control: it also hides "Buy it again", so an experiment flag must be built separately.

## Sample size

Baseline click rate is unknown; 20% is an **assumption** to replace with two weeks of control-only logging.

| Baseline | Relative lift to detect | Customers per group |
|---|---|---|
| 5% | 5% | 122,124 |
| 5% | 10% | 31,234 |
| 20% | 10% | 6,510 |
| 20% | 22% | 1,400 |

The dataset had about **2,900 active customers in its last 90 days** (about 1,450 per arm). So:

- A small lift in conversion **cannot be detected** at this size; conversion is a guardrail only, and even as a guardrail it will only catch large harm.
- The feasible design detects about a **22% relative lift** in click rate.
- **Duration:** about 90 days, assumed. That window spanned the holiday peak, so a quieter quarter may need longer. Run whole weeks and do not stop early on a promising p-value.

## Decision framework

Minimum worthwhile lift: 10% relative.

| Outcome | Rule |
|---|---|
| **Invalid** | Sample ratio mismatch p < 0.001 |
| **Stop** | Guardrail breached, or the 95% interval rules out a 10% lift |
| **Ship** | Interval above zero and observed lift at least 10% |
| **Iterate** | Anything else |

## Simulated decision behaviour

2,000 simulated experiments per row, 1,400 customers per group, 20% baseline, guardrails assumed healthy:

| True lift (assumed) | Ship | Iterate | Stop |
|---|---|---|---|
| −10% | 0.1% | 24.6% | 75.2% |
| 0% | 2.8% | 72.1% | 25.2% |
| +10% | 25.7% | 71.5% | 2.9% |
| +22% | 81.4% | 18.6% | 0% |
| +30% | 96.7% | 3.3% | 0% |

**Reading:** the design rarely ships a feature that does nothing, but will often say "Iterate" for a real but modest gain. Leadership should agree to that before the test, or extend its duration.
