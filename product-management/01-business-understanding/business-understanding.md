# Phase 01: Business Understanding and Problem Definition

**Labels used in this case study:** *Scenario* = fictional assumption · *Data* = computed from the public dataset · *Hypothesis* = not yet validated.

## Business context

**Brightnest** *(scenario; not a real company)* is an online gift and homeware retailer serving independent shop owners and individual gift buyers. It earns margin on product sales; there is no advertising or marketplace revenue.

To ground the scenario, transactions from a real UK online gift retailer stand in for Brightnest's history (UCI Online Retail II, Dec 2009 to Dec 2011).

| Fact (*Data*) | Value |
|---|---|
| Revenue from identified, completed product purchases | £17.07m |
| Customers / products / orders | 5,852 / 4,619 / 36,594 |
| Mean / median order value | £466 / £303 |
| Distinct products per order (mean) | 20.9 |
| Customers with more than one order | 72% |
| Revenue earned by the top 10% of products | 62% |
| UK share of rows | 90% |

Large baskets indicate many wholesale buyers, so this is closer to a B2B-leaning retailer than a consumer marketplace. That shapes the personas and limits what can be generalised.

## Customer segments *(Hypothesis)*

1. **Trade restockers**: repeat buyers with large baskets.
2. **Seasonal gift buyers**: concentrated in September to November (monthly revenue roughly doubles, *Data*).
3. **New visitors**: no history. 21% of customers in the final 90 days were new (596 of 2,885, *Data*).

## Problem statement

> Shoppers facing a catalogue of thousands of items are mostly shown what is already popular *(scenario)*. They may miss relevant products, and the business may leave demand for the long tail unmet *(hypothesis)*.

## Problem tree

```mermaid
flowchart BT
  C1[Same popular list for everyone] --> P[Relevant products are hard to discover]
  C2[Large catalogue with thin metadata: no categories] --> P
  C3[No use of past purchases] --> P
  C4[No path for brand-new visitors] --> P
  P --> E1[Effort to find products]
  P --> E2[Demand concentrates on few products]
  P --> E3[Possible lost repeat revenue]
```

## Five Whys *(Hypothesis chain to test, not findings)*

1. Why do shoppers miss relevant products? They see generic lists.
2. Why generic? Ranking uses only aggregate popularity.
3. Why only popularity? Behaviour is stored as orders, not turned into signals.
4. Why not? There is no recommendation capability or measurement of its value.
5. Why no investment? Nobody has shown whether personalisation beats popularity here.

**Root question this project answers first:** does personalisation beat popularity on this data?

## Opportunity solution tree

```mermaid
flowchart TD
  O[Outcome: more shoppers engage with relevant products]
  O --> A[Surface relevant items for returning buyers]
  O --> B[Help new visitors start]
  O --> C[Make suggestions trustworthy]
  O --> D[Speed up restocking]
  A --> A1[Hybrid ranking]
  A --> A2[Similar products]
  B --> B1[Interest picker]
  B --> B2[Trending]
  C --> C1[Explanations]
  C --> C2[Off-switch and hide]
  D --> D1[Buy it again]
```

## Problem prioritisation (impact versus effort, judgement)

| Problem | Impact | Effort | Call |
|---|---|---|---|
| Returning buyers see generic lists | High | Medium | **Do first** |
| No new-visitor path | Medium-high | Low | **Do first** |
| No explanations or control | Medium | Low | **Do** |
| Restocking is slow | Medium-high | Low | Do (added after evaluation) |
| No real-time behaviour signals | Unknown | High | Later |

## Why this deserves investment

The data contains repeat behaviour (72% of customers reorder) that popularity ranking ignores, and the cheapest test of value is offline and needs no new infrastructure. Further investment should depend on a live experiment; offline accuracy alone does not prove revenue.

## Vision, objectives and goals

- **Vision:** every shopper finds something relevant quickly, and understands why it was suggested.
- **Business objectives:** (1) raise engagement with recommendations, (2) widen discovery beyond best-sellers, (3) do so without harming trust or order value.
- **Product goals:** (1) beat popularity offline, (2) give every shopper a sensible list, (3) explain every recommendation, (4) instrument engagement for a live test.

## Assumptions and constraints

| Item | Type |
|---|---|
| Past purchases signal future interest | Hypothesis (offline results support it) |
| Shoppers value explanations | Hypothesis (untested) |
| No browsing, ratings, stock, margin or category data | Constraint |
| Data is from 2009 to 2011 | Constraint |
| No real traffic or users | Constraint |
| One contributor, local demo, no budget | Constraint |
