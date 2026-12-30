# Business Impact Framework

**Nothing here is a result.** No live traffic, experiment or revenue effect exists. Metric formulas are in the [measurement framework](../08-product-analytics/measurement-framework.md) and the test design in the [A/B plan](../09-experimentation/ab-test-plan.md); this page connects them to decisions.

## Metric hierarchy

```mermaid
flowchart TD
  O[Business objective<br/>profitable repeat custom] --> P[Product outcome<br/>shoppers find things they want]
  P --> C1[Customer behaviour<br/>opens a recommendation]
  P --> C2[adds it to the basket]
  P --> C3[buys it and comes back]
  C1 --> M1[CTR, customer click rate]
  C2 --> M2[add-to-basket rate, hide rate]
  C3 --> M3[conversion, order value, revenue per visitor, repeat rate]
```

## North Star proposal
**Weekly share of active shoppers who add at least one recommended, never-bought product to the basket.** It needs intent, not curiosity, and reflects discovery. It is a *proposal*: the app logs the parts, but there is no weekly traffic. The pilot experiment keeps customer click rate as primary ([decision D9](../10-product-decisions/decision-register.md)) because it needs the fewest customers.

## KPI readiness

| KPI | Readiness | Blocker |
|---|---|---|
| Repeat purchase rate, average order value | Historical baseline | none |
| Relevance (NDCG@10), coverage | Offline estimate | does not show behaviour |
| CTR, add-to-basket, hide rate | Logged in the demo | real shoppers |
| Discovery from recommendations | Not measurable | impressions joined to orders |
| Purchase conversion, revenue per visitor | Not measurable | checkout, traffic, control group |

## Experiment definitions

| | |
|---|---|
| Control (A) | Home shelf ranked by popularity |
| Treatment (B) | Hybrid home shelf with reasons; basket items now count twice |
| Eligible | Returning customers on their assigned variant |
| Excluded | Previews, opt-outs, sessions using the experimental dismissal ranking, new visitors |
| Guardrails | Conversion, order value, hide rate, opt-out rate, p95 latency |

The treatment changed in this phase (basket weight). No traffic had been collected, so no data is mixed. Freeze the treatment before any real test.

## Sample size (two-sided, α 0.05, power 80%; baselines are assumptions)

| Assumed add-to-basket baseline | +5% relative | +10% | +20% |
|---|---|---|---|
| 2% | 315,206 | 80,682 | 21,109 |
| 5% | 122,124 | 31,234 | 8,158 |
| 10% | 57,763 | 14,751 | 3,841 |

Figures are customers **per group**. Revenue per customer is far harder. Over the last 90 days of data: 2,885 buyers, mean £1,171, median £493, coefficient of variation 4.55. Detecting +5% needs about **130,000 per group**; +10% about 32,500. This dataset's shop could not measure revenue effects in a quarter.

## Success criteria and decision

| Outcome after the planned sample | Decision |
|---|---|
| Sample ratio mismatch | Invalid: fix and rerun |
| A guardrail is breached, or the interval rules out a 10% lift | Stop |
| Interval above zero, lift at least 10%, guardrails hold | Ship in stages (5%, 50%, 100%) |
| Otherwise | Iterate; do not claim a win |

Do not stop early because a result looks good.

## How a retailer would find out the value
1. Log two to four weeks of control traffic to get real baselines.
2. Check that the traffic can detect a lift worth having. If not, say so.
3. Randomise by customer and keep a holdout.
4. Incremental contribution = (revenue per visitor B − A) × eligible visitors × margin − running cost.
5. Report the interval, not only the midpoint. Revenue from clicked recommendations alone overstates the effect.
