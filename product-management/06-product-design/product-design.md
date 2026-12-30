# Product Design and User Experience

## Design principles

1. **Every suggestion says why.** One plain sentence on the card.
2. **The shopper stays in charge.** Off-switch, "not interested", reset.
3. **Never an empty or unexplained shelf.** Cold start and empty filters have their own states.
4. **Discovery first.** The main shelf shows products new to the shopper; repeat purchases get their own shelf.

## Information architecture

```mermaid
flowchart TD
  App[Brightnest] --> Shop
  App --> Prefs[Your preferences]
  App --> Analytics[Product analytics - internal]
  Shop --> Detail[Product panel + Similar products]
  Shop --> Search[Search results]
  Shop --> Main[Picked for you / Popular]
  Shop --> Again[Buy it again]
  Shop --> Trend[Trending this month]
```

The analytics page is an internal tool. It sits in the same demo app for convenience and would not ship to shoppers.

## User flows

```mermaid
flowchart TD
  A[Visitor arrives] --> B{Personalisation on?}
  B -- No --> P[Popular right now]
  B -- Yes --> C{Any history or session signal?}
  C -- No --> D[Interest picker + popular in interests]
  C -- Yes --> E[Picked for you with reasons]
  D --> F[View or add an item]
  F --> E
  E --> G[View] --> H[Similar products]
  E --> I[Not interested] --> E
```

For returning customers in the local experiment, variant A replaces "Picked for you" with popular products new to them; variant B is the flow above. Both keep "Buy it again".

## Wireframe: shop page

```
┌ Sidebar ────────┐ ┌ Search products ─────────────────────────────┐
│ Brightnest      │ │ [ "View" opens a dialog over the page ]      │
│ Page            │ │ Picked for you                               │
│ Browsing as     │ │ ┌────┐ ┌────┐ ┌────┐ ┌────┐                  │
│ Personalise (●) │ │ │icon│ │icon│ │icon│ │icon│                  │
│ Categories      │ │ │name│ │name│ │name│ │name│                  │
│ Max price       │ │ │£ · │ │£ · │ │£ · │ │£ · │                  │
│ Basket          │ │ │why │ │why │ │why │ │why │                  │
│ Reset           │ │ └View·Add·✕┘ ...                             │
└─────────────────┘ │ Buy it again · Trending this month           │
                    └──────────────────────────────────────────────┘
```

## Interface states and interactions

| State / action | Behaviour |
|---|---|
| Loading | Spinner with a message that the first run takes a few minutes |
| New visitor | Interest picker; popular products in chosen interests |
| Personalisation off | "Popular right now" with a note that it is off; history ignored |
| View | Opens a dialog over the current position with similar products; counts as a session signal |
| Add | Adds to session basket; counts as a session signal |
| Not interested | Removes the product for the session and refills the shelf; restore under Your preferences |
| Filters leave nothing | Message suggesting which filter to relax |
| View basket | Lists items with a remove button |
| Phone width | Two products per row |
| Reset session | Clears views, basket and hidden items |

## Known design limitations

- No product photography (the dataset has none); category icons stand in.
- No checkout, accounts or stock levels.
- "Not interested" lasts for the session only; down-ranking similar products is an experimental switch.
- Accessibility has not been audited.
