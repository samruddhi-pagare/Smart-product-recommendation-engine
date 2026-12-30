# Phase 07: Data Strategy

## Source and licence
[UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), D. Chen, DOI 10.24432/C5CG6D, **CC BY 4.0**. Accessed 30 December 2026. The raw file is downloaded by `scripts/download_data.py` and is not committed.

## Schema
Invoice, StockCode, Description, Quantity, InvoiceDate, Price, Customer ID, Country.

## Signals

| Signal | Available |
|---|---|
| Purchases | Yes |
| Product names and prices | Yes |
| Categories | No, derived by keyword rules |
| Browsing, ratings, stock, margin, images | No |

## Cleaning

| Step | Rows removed |
|---|---|
| Raw | 1,067,371 rows |
| Exact duplicates (includes the overlap between the two yearly sheets) | 34,335 |
| Missing customer ID | 235,151 |
| Cancellations | 18,390 |
| Non-positive quantity or price | 70 |
| Non-product codes (postage, fees, adjustments) | 2,848 |
| **Clean** | **776,577** |

Dropping rows without a customer ID removes about a fifth of the data, possibly guest or unusual orders, so results describe identified customers only. Cancellations are dropped, but the original purchase they reverse remains.

## Profile
5,852 customers · 4,619 products · 36,594 orders · 41 countries · 1.8% of customer-product pairs observed · median 3 orders per customer · 28% ordered once.

## Train / validation / test

| Window | Period ends | Use |
|---|---|---|
| Train | 12 June 2011 | Fit |
| Validation (90 days) | 9 September 2011 | Choose settings |
| Test (90 days) | 9 December 2011 | Report |

## Leakage controls
This table is the v1 split; the later [backtest](evaluation-protocol-v2.md) scores two earlier windows as well.

Time-ordered split; similarities, popularity, names and prices are computed only from data before the evaluated window. Test users without prior history are excluded from ranking metrics (596) and reported. 7.2% of test rows are products unseen in training and cannot be recommended.

## Representativeness
One UK gift retailer, 90% UK, wholesale-heavy, 2009 to 2011.

| Supported decisions | Not supported |
|---|---|
| Which algorithm to test first | Expected revenue or conversion lift |
| Need for cold-start and reorder paths | Behaviour of today's consumers |
| Offline trade-offs | UI, explanation or trust effects |
