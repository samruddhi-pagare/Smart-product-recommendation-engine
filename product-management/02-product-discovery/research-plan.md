# Customer Research Plan

> **Status: PENDING. No participant has been recruited or interviewed.** This file holds materials only. Do not commit names, contact details, recordings or raw notes to this public repository.

## 1. Objectives
1. Find out whether discovering relevant products is a real, frequent problem.
2. Learn how shoppers and small shop owners find products today.
3. Test whether recommendations, reasons and controls would change behaviour.
4. Decide which segment to serve first.

## 2. Research questions
| ID | Question | Assumption at risk |
|---|---|---|
| RQ1 | When and how often do people struggle to find something relevant? | Discovery is a significant pain |
| RQ2 | Do they want new suggestions, faster reordering, or neither? | Personalised picks are the main need |
| RQ3 | What makes a suggestion credible or off-putting? | Reasons build trust |
| RQ4 | What data use is acceptable? | Purchase-history use is welcome |
| RQ5 | How do trade buyers differ from gift buyers? | One experience serves both |

## 3. Participants and recruitment

| Profile | Target | Include if | Exclude if |
|---|---|---|---|
| Regular online shopper | 5 | Ordered online 3+ times in the last 3 months | Works in e-commerce product, marketing or UX |
| Online gift buyer | 5 | Bought a gift online in the last 6 months | Same |
| Small e-commerce or gift-shop owner | 3 to 5, if available | Buys stock online at least quarterly | Sells only own-made goods |

Recruit through personal networks (no close friends who know the project), local business groups and community forums, with permission to post. Screener: how often you buy online; last gift bought online and when; do you buy stock for a business; your job area. All participants are 18 or over.

**Consent script:** "I'm studying how people find products online, as a portfolio project. It takes about 30 minutes. I'll take notes without your name. Skip anything or stop whenever you like. May I continue? May I record? (Recordings are deleted after notes are written.)"

## 4. Methodology
1. Semi-structured interviews, 30 minutes, remote or in person.
2. Then a 10-minute think-aloud with the demo (after the interview, so it does not lead the answers).
3. A short survey, only after interviews, to see how common the themes are. A convenience sample cannot give population percentages.

Run a pilot with one person and fix unclear questions before counting sessions.

## 5. Interview script (14 questions)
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
14. Is there anything I should have asked?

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

## 8. Note-taking template
```
Participant: P__      Profile:        Date:
Context (what they buy, how often):
Per question:  Q__  | What they did (facts) | Direct words | My interpretation
Demo task:     where they looked | what they clicked | what confused them
Three strongest observations:
What surprised me / contradicts our assumptions:
```

## 9. Analysis framework
1. Within a day, split notes into one observation per line, tagged with participant ID and type: behaviour, pain, workaround, opinion.
2. Group lines into themes (affinity mapping).
3. Count **participants**, not mentions, per theme, split by profile.
4. Weigh recent behaviour above opinions and predictions.
5. Actively list evidence against each assumption.

## 10. Insight synthesis template
| Insight | Participants (n of N) | Profiles | Evidence (observations) | Counter-evidence | Confidence | Decision affected |
|---|---|---|---|---|---|---|
| | | | | | | |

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

Afterwards, update personas, problem statement, PRD section 4, the RICE inputs and the decision register, and mark each assumption confirmed, contradicted or still open.
