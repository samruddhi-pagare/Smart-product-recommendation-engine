# Phase 02: Product Discovery and Customer Research

> **No customer interviews or surveys have been conducted.** Personas, journeys and pain points below are **hypotheses** to be tested with the research plan at the end.

## Target audience

Returning trade and gift buyers of a gift and homeware retailer, plus first-time visitors.

## Illustrative personas

| | Priya, the shop restocker | Daniel, the seasonal gift buyer | Mei, first-time visitor |
|---|---|---|---|
| Situation | Runs a small gift shop, orders monthly | Buys a few times a year, mostly before Christmas | Arrived from a search |
| Wants | Reorder fast and spot new lines that will sell | A suitable gift within budget | To judge whether the shop has anything for her |
| Pain | Re-finding past items; same best-sellers shown | Too much choice, unsure what goes together | Generic home page |
| Signals available | Rich purchase history | Sparse, seasonal history | None |
| Served by | Buy it again, Picked for you | Trending, price filter, similar items | Interest picker, popular |

## Jobs to Be Done

1. *When I restock, I want my usual items at hand so I can order in minutes.*
2. *When I look for new lines, I want suggestions that fit what already sells for me.*
3. *When I shop for a gift, I want to narrow choices by interest and budget.*
4. *When something is suggested, I want to know why so I can decide whether to trust it.*
5. *When a suggestion is wrong, I want to dismiss it.*

## Journey map (returning buyer)

| Stage | Action | Thinking | Pain hypothesis | Opportunity |
|---|---|---|---|---|
| Arrive | Opens home page | "What's new for me?" | Same list as everyone | Picked for you |
| Restock | Searches past items | "What did I order?" | Repeated searching | Buy it again |
| Explore | Browses | "Will this sell with the rest?" | No link between items | Reasons, similar items |
| Narrow | Filters | "Within budget?" | No categories | Derived categories, price filter |
| Decide | Adds to basket | "Anything that goes with it?" | Missed add-ons | Co-purchase suggestions |

## Pain-point analysis

| Pain | Evidence today | Confidence |
|---|---|---|
| Generic recommendations | Scenario premise | Low |
| Re-finding past purchases | Data: buy-again ranking predicts repeat purchases far better than popularity (v1 NDCG@10 0.327 vs 0.111, baseline not separately tuned). Shows repetition, not that finding items is painful | Medium |
| New visitors get nothing relevant | Data: 21% of recent customers are new. Pain itself untested | Low |
| Distrust of unexplained suggestions | None | Low |

## Research plan

Research questions, participant criteria, interview script, survey, templates and the decision framework are in [research-plan.md](research-plan.md). **Status: pending, no participants yet.** Replace these personas with observed ones before any commercial decision.

## Discovery opportunities

Reorder shortcut · explainable picks · interest-based cold start · trending · similar items · price and category filtering.
