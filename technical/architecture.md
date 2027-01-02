# Architecture

```mermaid
flowchart LR
  U[(UCI zip)] --> C[data_processing.py<br/>clean, derive categories]
  C --> T[(transactions.csv.gz)]
  T --> R[recommendation.py<br/>popularity, content, co-purchase, hybrid]
  T --> E[evaluation.py<br/>time split, tuning, metrics]
  E --> J[(evaluation_results.json)]
  J --> A[app.py Streamlit]
  R --> A
  T --> K[analytics.py]
  K --> A
  A --> DB[(events.db SQLite)]
  DB --> K
  X[experiment.py<br/>assignment, sizing, simulation] --> A
```

| Module | Responsibility |
|---|---|
| `src/data_processing.py` | Load, clean, catalogue, profile |
| `src/recommendation.py` | Fit and score the four methods, reasons, similar, trending, buy again |
| `src/evaluation.py` | Split, tune, metrics, segments, latency |
| `src/analytics.py` | KPIs, preferences, event log |
| `src/experiment.py` | Assignment, sample size, tests, decision rule |
| `src/backtest.py` | Multi-window evaluation under protocol v2 |
| `src/session_eval.py` | Offline check of basket weight and dismissal cost |
| `src/service.py` | HTTP recommendation service; see [service](service.md) |
| `src/app.py` | Storefront and dashboard; `?participant=` and `?moderator=1` views for usability testing |

**Request path:** history vector (past purchases plus session views and basket, basket weighted 2) → multiply by precomputed item similarities → weighted sum → filter → rank → attach reason.

**Note:** the app fits on all available data; offline metrics come from a model fitted only on data before the test window.

**Not production-grade:** no API, authentication, scheduling, monitoring or concurrency design.
