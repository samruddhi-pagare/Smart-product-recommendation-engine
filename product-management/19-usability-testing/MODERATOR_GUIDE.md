# Moderator Guide

## Launch participant mode

Pilot events go in their own file, so earlier test clicks and experiment data are never mixed in. Nothing is renamed or deleted.

| Events | File |
|---|---|
| Development and testing, including anything marked as experiment | `data\events.db` (default) |
| Pilot rehearsal by you | `data\rehearsal_events.db` |
| Pilot participants | `data\pilot_events.db` |

1. Stop the running app (Ctrl+C in its terminal, or stop the preview server).
2. Back up the development file:

```powershell
New-Item -ItemType Directory -Force data\backups; Copy-Item data\events.db "data\backups\events_$(Get-Date -Format yyyyMMdd_HHmmss).db"
```

3. Choose the pilot file. This lasts only for this terminal window:

```powershell
$env:BRIGHTNEST_EVENTS_DB = "data\pilot_events.db"
```

4. Start the app from the same window:

```powershell
.venv\Scripts\python -m streamlit run src/app.py
```

5. Open the moderator page and check it says **Events are saved to `pilot_events.db`**. Do this before every session: if it says `events.db`, stop and repeat steps 3 and 4.

For your own rehearsal, use `data\rehearsal_events.db` in step 3, then stop the app and repeat with the pilot file. To go back to development, close that terminal window.

**Reset** (only to restart a pilot before real sessions): stop the app, then move the file aside without deleting it:

```powershell
Move-Item data\pilot_events.db "data\backups\pilot_events_$(Get-Date -Format yyyyMMdd_HHmmss).db"
```

Never reset once real participants have used it.

## Start a fresh participant session
1. Open `http://localhost:8501/?participant=P01` in a new tab. That address is participant mode.
2. Check: basket is 0, no interest is selected, no "Product analytics" in the sidebar.
3. The list is personalised automatically once there is something to personalise from. Nothing else to set.

## Moderator controls
Open `http://localhost:8501/?moderator=1` in a **separate browser window**, enter the same code, and keep that window minimised or out of the participant's sight (on a video call, share only the participant window). Never open `http://localhost:8501/` without `?participant=` or `?moderator=1`: that is the demo view, and it logs events as experiment data. Open the participant tab first.

| Button | Use |
|---|---|
| List P: personalised | Default; T1 to T7 |
| List Q: popular | Relevance check |
| Sample returning customer | T8 |

The participant page changes within a few seconds, keeping basket, interests and dismissed items. Check "On the participant's screen" before carrying on. The same panel counts the events logged for that code.

**Do not** change the participant's address to switch lists: a new address or a refresh starts the session again.

## Switch between participants
1. Save the form and ratings.
2. **Close the participant tab.**
3. Open a new tab with the next code (`?participant=P02`) and enter `P02` in the moderator tab.

## Keep data from carrying over
- Basket, views, interests, filters and dismissals live only in that browser tab. A new tab is a new session, always starting personalised.
- Never reuse a code. Events would be counted together.
- "Reset session" clears the current participant's choices; it does not change the code or erase logged events.
- Events are stored under `p-P01`, marked `study`, and never counted as experiment data. Copy `data/pilot_events.db` outside the repository after the last session.

The participant and moderator addresses tidy the screen. They are not passwords: anyone at this computer can change the address.

## Session (about 50 minutes)

| Minutes | Part |
|---|---|
| 3 | Consent |
| 10 | Background questions |
| 25 | Tasks and relevance check |
| 10 | Debrief and ratings |

**Say first:** "I'm testing the website, not you. There are no right answers, and I didn't design it to impress you, so criticism is as useful as anything. Please say what you're thinking as you go. It uses old sales data from a UK gift shop, so there are no product photos."

## Background questions (before showing the demo)
1. Tell me about the last thing you bought online. How did you find it?
2. Tell me about a recent time you couldn't find what you wanted. What did you do?
3. When you shop without a particular item in mind, where do you start?
4. Think of a suggestion a shop showed you. What did you do with it?
5. How, if at all, do you think shops choose what to suggest? How do you feel about that?

## Tasks
Read each task aloud exactly, then stay quiet. Help only after about 2 minutes or if asked twice, and mark it "with help".

| # | Read aloud | Start | Done when |
|---|---|---|---|
| T1 | "You want a present under £10 for someone who enjoys cooking. Find one you would consider and put it in your basket." | Start screen | An item under £10 is in the basket and they say it suits the brief |
| T2 | "Look at what the page shows now. Pick one item and tell me why you think it is there." | Same page | Their explanation matches the line on the card |
| R | Relevance check, below | Same page | |
| T3 | "Find out more about one of these, and see what else is like it." | Shelf | Product view opened and closed |
| T4 | "There is something here you never want to see again. Deal with that." Then: "You changed your mind. Get it back." | Shelf | Dismissed, then restored |
| T5 | "You no longer want what you put in the basket. Sort that out." | Anywhere | Basket is empty |
| T6 | "You also need a lantern. Find one." | Shop | A lantern is found |
| T7 | "Suppose you don't want the shop basing suggestions on what you do. What would you do? What changed?" | Shop, with something in the basket (ask them to add any item) | Switch turned off and the change described |
| T8 | In the moderator tab choose **Sample returning customer**. Then: "Imagine this is your account. You have run out of something you bought before. Get it again." | Returning customer | An item from their past purchases is added |

After each task ask: **"How easy or difficult was that, from 1 (very difficult) to 7 (very easy)?"**

## Relevance check (after T2)
Ask about the first 8 items in the main shelf: **"For each, would you consider it, not consider it, or can't tell?"** Do it for list P and list Q, switching in the moderator tab without naming them. Odd codes see P first; even codes see Q first (switch to Q, ask, then back to P). Finish on P. The headings differ, so this is **not blind**; note any remark about it. Then ask: **"Is there anything here you would not have found by yourself?"**

## Follow-ups that do not lead
- "Talk me through that."
- "What did you expect to happen?"
- "What are you looking for now?"
- "What does that mean to you?"
- Silence. Count to five.

Avoid: "Was that helpful?", "Did you like the recommendations?", "Would you use this?", "You saw the reason, right?"

## Debrief
1. How would you describe this shop to someone else?
2. What, if anything, was useful?
3. What, if anything, got in the way?
4. How, if at all, is this different from how you shop now?
5. Was there anything you expected that was not there?
6. Rate: "How much do you believe the suggestions were chosen for the reasons shown?" 1 (not at all) to 5 (completely). Then: "What makes you say that?"
7. Rate: "How comfortable are you with what the shop used to choose them?" 1 (very uncomfortable) to 5 (very comfortable).
