# Recommendation Feedback Strategy

**Evidence labels:** *Measured* = computed from the public dataset offline. *Built* = implemented and tested in the demo. *Proposal* = not built. No shopper has given feedback; none of this is measured customer behaviour.

## What feeds a recommendation

```mermaid
flowchart LR
  P[Purchase history<br/>recency-weighted] --> S[Shopper profile]
  V[Viewed this session<br/>weight 1] --> S
  B[In basket this session<br/>weight 2] --> S
  S --> R[Hybrid ranking]
  D[Not interested] -->|always| H[Product hidden]
  D -.->|experimental switch only| Q[Similar products ranked lower]
  Q -.-> R
  H --> R
```

The model is fitted once when the app starts. Session signals change **what is looked up**, not the model. Nothing is learned across sessions or shoppers from clicks.

## Audit

| Signal or control | Before Phase 18 | Now |
|---|---|---|
| Purchase history | Used | Unchanged |
| Views and basket | Used with equal weight; explained as "from your history", even to new visitors | Basket weighted 2; the reason says "which you viewed" or "in your basket" |
| Not interested | Hid the card; not logged; could not be undone | Logged, shelf refills, can be restored |
| Influence of dismissals | None | Optional, labelled experimental, off by default |
| Personalisation off | Popularity only | Same; dismissed products stay hidden |
| Similar products, Buy it again | Present | Unchanged; dismissed products are left out |

## Basket weight (*Measured*)

`python -m src.session_eval` (results: `reports/session_signal_results.json`). One new item from a later order stands in for "in the basket"; the order's other new items are the target. The rule was written before the run: pick the weight on window F1, change it only if NDCG@10 rises at least 5% on both F2 and F3.

| Window (returning customers) | Popularity | History only | Weight 1 | Weight 2 |
|---|---|---|---|---|
| F1 (choose) | 0.069 | 0.098 | 0.128 | 0.141 |
| F2 (check) | 0.056 | 0.067 | 0.107 | 0.128 |
| F3 (check) | 0.020 | 0.057 | 0.077 | 0.099 |

For new customers, one basket item beat popularity on NDCG@10 (for example 0.085 to 0.189 on F2), with less diverse lists (0.958 to 0.879).

**Limits.** Items in one order are often colour variants of each other, which makes this task easy. It says nothing about later purchases or clicks. The chosen weight is the largest tested, so a higher one might score better. Views were not tested.

## Dismissals (*Built*, benefit unmeasured)

The data holds no dislikes, so whether shoppers are better served **cannot be tested offline**. Only the cost was measured: dismissing one not-bought item from the top 10, a similarity penalty of 0.25 changed NDCG@10 little (F1 .1411 to .1404, F2 .0959 to .0978, F3 .0778 to .0777) while replacing about 11% to 13% of the list. Larger penalties cost more. It stays behind a switch, and sessions that use it are excluded from experiment analysis.

**To validate:** interviews (does "Not interested" mean this item, this kind, or not now?), then an experiment on hide rate and add-to-basket.

## Cold start

New visitors get recent popularity, narrowed by chosen interests, then session signals. New *products* rely on name similarity only; this is unchanged and untested.

## Proposals, not built

| Proposal | Needs first |
|---|---|
| Ask why on dismissal (own it / not my taste / too expensive) | Interview evidence that shoppers would answer |
| Keep preferences between visits | Accounts, consent, retention rule |
| Weight views from data | Real view logs |
| Learned ranking from clicks | Impression and click volume far beyond the demo |

## Privacy
Session signals live in memory and end with the session. The event log records product, surface, action and pseudonymous ID. No demographics are used.
