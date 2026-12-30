# Phase 12: Experimentation and A/B Test Plan

> **No experiment has been run.** All outcomes on this page are **simulated** from assumed rates.

| Element | Plan |
|---|---|
| Objective | Decide whether personalised recommendations earn a rollout |
| Hypothesis | Hybrid recommendations raise the share of customers who click a recommendation, compared with popularity |
| Control (A) | Home shelf ranked by popularity |
| Treatment (B) | Hybrid "Picked for you" with reasons |
| Unit | Customer (signed-in ID), 50/50 by hash, so one person sees one experience |
| Primary metric | Share of exposed customers with at least one recommendation click |
| Secondary | CTR, add-to-basket from recommendations, discovery of new products |
| Guardrails | Overall conversion, average order value, p95 latency, hide and opt-out rates |
| Test | Two-sided two-proportion z-test, α = 0.05, power 80%; check sample ratio mismatch first |

Since Phase 18, treatment B counts basket items twice. No traffic had been collected. Click, add and hide rates per arm are now shown in the demo.

Both arms keep "Buy it again", similar products and trending; only the home shelf ranking and its reasons differ.

## Assignment and instrumentation (implemented in the demo)

| Item | Implementation |
|---|---|
| Unit | Returning customer ID |
| Assignment | SHA-256 of experiment name and unit ID; the same ID always gets the same variant |
| Eligibility | Returning customers only. New visitors see identical lists in both arms |
| Excluded | Manual previews, opted-out users and sessions using the experimental dismissal ranking |
| Events | Unit, variant, source, eligibility, surface, item, event |
| Primary metric | Eligible users who clicked the home shelf ÷ eligible users who saw it |

Not implemented: authentication, a cross-device identity, traffic ramp, automated sample ratio check on live data, conversion, order value and latency guardrails, and analysis of the logged data. No experiment has been run.

## Sample size

Baseline click rate is unknown; 20% is an **assumption** to replace with two weeks of control-only logging.

| Baseline | Relative lift to detect | Customers per group |
|---|---|---|
| 5% | 5% | 122,124 |
| 5% | 10% | 31,234 |
| 20% | 10% | 6,510 |
| 20% | 25% | 1,094 |

Returning customers who bought in a 90-day window numbered **1,290 to 2,289** across the last four windows, or about **650 to 1,150 per arm**. That is an upper bound: not all of them will see the shelf.

- At a 20% baseline the test can detect only a **25% to 33% relative lift**.
- Conversion changes are undetectable; guardrails would catch only large harm.
- 180 days gives at most 2,572 eligible customers (about 1,290 per arm).

**Recommendation:** run it only if a lift of 25% or more is plausible, or accept an inconclusive result in advance.

## Decision framework

Minimum worthwhile lift: 10% relative.

| Outcome | Rule |
|---|---|
| **Invalid** | Sample ratio mismatch p < 0.001 |
| **Stop** | Guardrail breached, or the 95% interval rules out a 10% lift |
| **Ship** | Interval above zero and observed lift at least 10% |
| **Iterate** | Anything else |

## Simulated decision behaviour

2,000 simulated experiments per row, 1,144 customers per group, 20% baseline, guardrails assumed healthy:

| True lift (assumed) | Ship | Iterate | Stop |
|---|---|---|---|
| 0% | 2.8% | 75.3% | 21.9% |
| +10% | 22.4% | 74.2% | 3.3% |
| +25% | 84.3% | 15.7% | 0% |
| +35% | 98.1% | 1.9% | 0% |

**Reading:** a modest real gain will usually come out as "Iterate". The app's simulator draws a single example and is not a forecast.
