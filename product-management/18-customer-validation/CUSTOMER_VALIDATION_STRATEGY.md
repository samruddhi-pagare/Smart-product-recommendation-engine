# Customer Validation Strategy

> **Status: PENDING. No participant has been recruited or interviewed.** This file holds materials only. Do not commit names, contact details, recordings or raw notes to this public repository.

## 1. Objectives
1. Find out whether discovering relevant products is a real, frequent problem.
2. Learn how shoppers and small shop owners find products today.
3. Test whether recommendations, reasons and controls would change behaviour.
4. Decide which segment to serve first.

## 2. Research questions and hypotheses
Each hypothesis states what would reject it. Thresholds count participants, not mentions.

| ID | Question | Hypothesis | Rejected if |
|---|---|---|---|
| H1 / RQ1 | When do people struggle to find something relevant? | Discovery failures are frequent for online shoppers | Fewer than 4 of the first 10 consumers describe one in the last month |
| H2 / RQ2 | New suggestions, faster reordering, or neither? | Trade buyers mainly reorder; consumers mainly discover | Trade buyers mostly describe looking for new lines, or consumers mostly reorder |
| H3 / RQ3 | What makes a suggestion credible? | A short, accurate reason increases trust | Most participants do not notice or use the reason in the demo task |
| H4 / RQ4 | What data use is acceptable? | Using past purchases in the same shop is accepted | A third or more object |
| H5 / RQ5 | Do trade and gift buyers differ? | One experience cannot serve both | Both describe the same journey and needs |
| H6 | How do gift buyers choose? | By recipient, occasion and budget more than by their own history | Most start from what they bought before |
| H7 | What happens after a bad suggestion? | People want to dismiss it and see the effect | Nobody has tried, or wants, to dismiss a suggestion |

## 3. Participants and recruitment

| Profile | Target | Include if | Exclude if |
|---|---|---|---|
| P-A Frequent online shopper | 4 | Ordered online 3+ times in the last 3 months | Works in e-commerce product, marketing or UX |
| P-B Online gift buyer | 4 | Bought a gift online in the last 6 months | Same |
| P-C Struggles to find suitable products | 3 | Describes, in the screener, a recent search that they gave up on or settled for | Same |
| P-D Small e-commerce or gift-shop owner | 3 to 5, if available | Buys stock online at least quarterly | Sells only own-made goods |

One person may qualify for several profiles; assign the one that brought them in.

**Recruitment:** personal networks (not close friends who know the project), local business groups, community forums with permission to post, and referrals (at most two per referrer). Aim to invite about twice the target.

**Invitation:** "I'm doing a portfolio study on how people find things to buy online. It is a 30-minute chat, nothing is sold, and your name is not recorded. Would you be willing?"

**Screener:** How often do you buy online? When did you last buy a gift online? Tell me about a recent time you could not find what you wanted. Do you buy stock for a business? What area do you work in? All participants are 18 or over.

**Consent script:** "I'm studying how people find products online, as a portfolio project. It takes about 30 minutes. I'll take notes without your name. Skip anything or stop whenever you like. May I continue? May I record? (Recordings are deleted after notes are written.)"

## 4. Methodology
1. Semi-structured interviews, 30 minutes, remote or in person.
2. Then a 10-minute think-aloud with the demo (after the interview, so it does not lead the answers).
3. A short survey, only after interviews, to see how common the themes are. A convenience sample cannot give population percentages.

Run a pilot with one person and fix unclear questions before counting sessions.

The first usability round with 5 to 8 shoppers uses the [customer testing package](../19-usability-testing/README.md), which replaces the demo tasks in section 8a for that round.

## 5. Interview script (15 questions)
1. Tell me about the last thing you bought online. How did you find it?
2. Tell me about a recent time you could not find what you wanted. What did you do?
3. When you shop without a specific item in mind, where do you start?
4. *Gift:* walk me through the last gift you bought online. *Trade:* walk me through your last stock order.
5. How did you decide between the options?
6. How often do you buy the same thing again? How do you find it?
7. Think of a suggestion a shop showed you that you acted on. What was it?
8. Think of one that annoyed you or missed. Why?
9. What, if anything, do you assume a shop uses to make suggestions?
10. How do you feel about that?
11. What have you done, if anything, to change or stop suggestions?
12. When have you trusted or distrusted a suggestion, and what made the difference?
13. If one thing about finding products online could change, what would it be?
14. Think of the last time you chose not to buy after browsing. What stopped you?
15. Is there anything I should have asked?

Follow-up probes: "What happened next?", "How often?", "Show me." Do not ask "Would you use...?"

## 6. Survey questionnaire
| # | Question | Type |
|---|---|---|
| S1 | How often do you buy online? | Weekly / monthly / few times a year / rarely |
| S2 | Mainly for? | Self / gifts / business stock |
| S3 | In your last shopping visit, did you find what you wanted? | Yes / partly / no / was only browsing |
| S4 | If not, what got in the way? | Open text |
| S5 | How do you usually find new products? | Multi-select: search, categories, shop suggestions, social, people, other |
| S6 | In the last month, did you buy something because a shop suggested it? | Yes / no / not sure |
| S7 | How often are shop suggestions relevant? | 1 never to 5 almost always, plus "I don't notice" |
| S8 | Where have you bought the same item again, how did you find it? | Multi-select |
| S9 | Which would you want? | Pick up to 2: reorder list, new suggestions, popular items, gift finder, none |
| S10 | How comfortable are you with a shop using your past purchases to suggest items? | 1 to 5 |
| S11 | Anything else? | Open text |

## 7. Data collection template
| participant_id | profile | date | channel | consent (notes / recording) | session length | notes file |
|---|---|---|---|---|---|---|
| P01 | | | | | | |

## 8. Interview documentation template
```
Participant: P__      Profile:        Date:
Context (what they buy, how often):
Per question:  Q__  | What they did (facts) | Direct words | My interpretation
Three strongest observations:
What surprised me / contradicts our assumptions:
```

## 8a. Customer observation template (demo think-aloud)
Give the task, then stay silent. Record what happens, not what you hoped for.

| Task | Start point | Completed? (yes / with help / no) | Seconds | Where they looked first | What confused them | Direct words |
|---|---|---|---|---|---|---|
| T1 Find a gift under £10 for someone who cooks | Home, new visitor | | | | | |
| T2 Say why the first item was suggested | Home, returning customer | | | | | |
| T3 Stop seeing a product you dislike, then get it back | Any shelf | | | | | |
| T4 Reorder something bought before | Home, returning customer | | | | | |
| T5 Remove an item from the basket | Sidebar | | | | | |
| T6 Turn personalisation off and say what changed | Sidebar | | | | | |

## 9. Analysis framework
1. Within a day, split notes into one observation per line, tagged with participant ID and type: behaviour, pain, workaround, opinion.
2. Group lines into themes (affinity mapping).
3. Count **participants**, not mentions, per theme, split by profile.
4. Weigh recent behaviour above opinions and predictions.
5. Actively list evidence against each assumption.

## 10. Recording findings
Use the [findings template](CUSTOMER_RESEARCH_FINDINGS_TEMPLATE.md). It holds the insight table, the pain-point prioritisation matrix and the assumption verdicts.

## 11. Product decision framework
Thresholds are set now, before any data. They guide a small qualitative study; they are not statistics.

| If interviews show | Then change |
|---|---|
| Fewer than 4 of the first 10 consumers describe a recent discovery failure | Stop treating discovery as the core problem; pause the A/B test and reframe the PRD problem statement |
| Most trade buyers mainly reorder | Lead with "Buy it again"; make trade buyers the primary segment and discovery secondary |
| Gift buyers choose by recipient, occasion or budget, not their own history | Add a gift finder; do not personalise gift journeys on the buyer's past purchases |
| Reasons are ignored | Shorten or drop them; remove "explanations" as a differentiator |
| Many are uncomfortable with history use | Make personalisation opt-in |
| Discovery pain is confirmed | Proceed to instrumentation and the A/B test |

Afterwards, update [personas](../02-product-discovery/product-discovery.md), problem statement, [PRD](../05-prd/PRD.md) section 4, the RICE inputs and the decision register, and mark each assumption confirmed, contradicted or still open.
