# Market and Competitor Analysis

**Research date:** 30 December 2026. Desk research only, from public pages. No accounts were used and no product was tested hands-on, so "not stated" means the page read did not mention it, **not** that the capability is missing.

## What was observed

### Amazon
- **Observed:** Amazon Science describes item-to-item collaborative filtering: items are related when buyers of one are unusually likely to buy the other. [Source](https://www.amazon.science/the-history-of-amazons-recommendation-algorithm)
- **Not observed:** shopper controls and explanations. Amazon's help pages returned errors on the research date.
- **Customer value (interpretation):** scales to large catalogues and gives an intuitive "bought together" logic.

### eBay
- **Observed:** recommendations in search, merchandising areas and a personalised homepage, using signals such as past searches, purchases, watched items, activity of similar shoppers and expected monetisation. The page lists criteria but shows no per-item explanation and describes no switch to turn personalisation off (it links to AdChoice for sponsored content). [Source](https://www.ebay.ie/help/account/recommender-services-ebay/recommender-systems-ebay?id=5415)
- **Limitation (interpretation):** a criteria page is transparency, but it does not tell a shopper why *this* item appeared.

### Shopify (Search & Discovery app, a platform used by merchants)
- **Observed:** "related" and "complementary" products on product pages; automatic logic uses purchase history, product descriptions (English) or related collections; merchants can add manual picks; sold-out and in-cart items are filtered; generated recommendations cannot be edited. [Source](https://help.shopify.com/en/manual/online-store/storefront-search/search-and-discovery-recommendations)
- **Limitation (interpretation):** no shopper-facing controls are described.

### Etsy
- **Observed:** shoppers can clear recently viewed listings in privacy settings. The page read does not discuss recommendation logic. [Source](https://help.etsy.com/hc/en-us/articles/115015567427-How-to-Update-Your-Account-Privacy-Settings)

## Comparison matrix

✔ stated on the page read · M merchant control only · – not stated

| Capability | Amazon | eBay | Shopify | Etsy | Brightnest MVP |
|---|---|---|---|---|---|
| Personalised recommendations | ✔ | ✔ | – | – | Yes |
| Similar / related products | ✔ | – | ✔ | – | Yes |
| Recently viewed | – | – | – | ✔ | Session signal only |
| Cross-sell (bought together) | ✔ | – | ✔ | – | Partly (co-purchase) |
| Per-item explanation | – | – | – | – | **Yes** |
| Shopper personalisation off-switch | – | – | – | – | **Yes** |
| Hide an item | – | – | – | – | **Yes** |
| Filtering rules on output | – | – | ✔ (M) | – | Yes |

## Opportunities for Brightnest

These are hypotheses, not proven market gaps: large competitors may well offer these features on pages that were not read.

1. **Explain each recommendation** in the shopper's terms, derived from the signal that actually ranked it.
2. **Give visible, cheap control:** off-switch, "not interested", reset.
3. **Treat new visitors deliberately** with an interest picker instead of an unexplained generic list.
4. **Do not compete on model sophistication.** A mid-sized gift retailer cannot match marketplace-scale data; clarity and relevance are more achievable.

**Not copied, on purpose:** monetisation-weighted ranking and sponsored slots. They would confuse the test of whether relevance alone helps.
