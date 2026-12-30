"""Brightnest (fictional retailer) storefront demo and product analytics.

Run: streamlit run src/app.py

Usability testing: ?participant=P01 is the shopper's view, ?moderator=1 controls it.
These addresses tidy the screen; they are not access control.
"""
from __future__ import annotations

import html
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import plotly.express as px
import streamlit as st

from src import analytics, experiment
from src.backtest import RESULTS as BACKTEST
from src.data_processing import CATEGORY_RULES, OTHER_CATEGORY, load_transactions
from src.evaluation import RESULTS
from src.recommendation import Config, Recommender

ACCENT = "#1F6F5C"
CATEGORIES = [name for name, _ in CATEGORY_RULES] + [OTHER_CATEGORY]
ICONS = dict(zip(CATEGORIES, ["🎄", "👜", "🕯️", "🍽️", "✉️", "🧸", "🌿", "🖼️", "🎁"]))

METRIC_READINESS = [
    ("Repeat purchase rate, average order value", "Historical baseline", "Already in the data"),
    ("Recommendation coverage and relevance (NDCG)", "Offline estimate", "Already measured on past orders"),
    ("Click, add-to-basket and dismissal rates", "Logged in this demo", "Real shoppers"),
    ("Product discovery from recommendations", "Not measurable yet", "Impressions joined to orders"),
    ("Purchase conversion, revenue per visitor", "Not measurable yet", "Checkout, visitor traffic, control group"),
]

st.set_page_config(page_title="Brightnest", page_icon="🪺", layout="wide")
st.markdown("""<style>
.block-container {max-width: 1180px; padding-top: 2.5rem;}
.tile {font-size: 2.6rem; text-align: center; background: rgba(31,111,92,.10);
       border-radius: 10px; padding: .9rem 0;}
.name {font-weight: 600; line-height: 1.3; height: 3.9em; overflow: hidden; margin-top: .5rem;}
.meta {font-size: .8rem; opacity: .7;}
.why {font-size: .8rem; color: #1F6F5C; line-height: 1.3; height: 5.2em; overflow: hidden;}
.stButton button {padding-left: .2rem; padding-right: .2rem; min-width: 0;}
@media (max-width: 640px) {  /* two products per row on phones */
  [data-testid="stHorizontalBlock"]:has(.tile) {flex-direction: row; flex-wrap: wrap; gap: .5rem;}
  [data-testid="stColumn"]:has(.tile) {min-width: calc(50% - .5rem) !important;
                                       flex: 1 1 calc(50% - .5rem) !important;}
  .why {height: 7.8em;}
}
</style>""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Preparing the catalogue (first run takes a few minutes)...")
def load():
    df = load_transactions()
    config = Config()
    if RESULTS.exists():
        saved = json.loads(RESULTS.read_text(encoding="utf-8"))["config"]
        config = Config(**{**saved, "weights": tuple(saved["weights"])})
    cap = saved.get("category_cap") if RESULTS.exists() else None
    return df, Recommender(config).fit(df), cap


@st.cache_resource
def study_store() -> dict:
    """Scenario per participant code, shared between the moderator and participant tabs."""
    return {}


df, model, category_cap = load()
state = st.session_state
SCENARIOS = {"personalised": "List P: personalised (tasks T1 to T7)",
             "popular": "List Q: popular (relevance check)",
             "returning": "Sample returning customer (T8)"}


def returning_customers() -> list:
    counts = df.groupby("customer_id")["invoice"].nunique()
    return counts[counts.between(3, 15)].index[:200].tolist()


# ------------------------------------------------------------------ moderator
def set_scenario(code: str, scenario: str) -> None:
    study_store()[code]["scenario"] = scenario


@st.fragment(run_every=2)
def moderator_panel(code: str) -> None:
    entry = study_store().get(code)
    if entry is None:
        st.info(f"No participant page is open for {code}. Open it first; this panel updates by itself.")
        return
    st.write(f"**Requested:** {SCENARIOS[entry['scenario']]}")
    st.write(f"**On the participant's screen:** {SCENARIOS[entry['applied']]}")
    for key, label in SCENARIOS.items():
        st.button(label, key=f"sc-{key}", on_click=set_scenario, args=(code, key))
    st.write(f"**Events logged for p-{code}, all sessions:** {analytics.unit_events(f'p-{code}') or 'none'}")


if "moderator" in st.query_params:
    st.header("Moderator controls")
    st.caption("Keep this tab away from the participant.")
    st.markdown(f"Events are saved to **`{analytics.EVENTS_DB.name}`**")
    code = st.text_input("Participant code", placeholder="P01").strip().upper()
    if code and not experiment.PARTICIPANT_CODE.fullmatch(code):
        st.error("Use letters, numbers, - or _ only, up to 16 characters.")
    elif code:
        st.write("Participant address:")
        st.code(f"http://localhost:8501/?participant={code}", language=None)
        moderator_panel(code)
    st.stop()

# ---------------------------------------------------------------- participant
participant = st.query_params.get("participant")
if participant is not None:
    participant = participant.strip().upper()
    if not experiment.PARTICIPANT_CODE.fullmatch(participant):
        st.error("This test link is incomplete. Please ask the moderator.")
        st.stop()
state.setdefault("session", uuid.uuid4().hex)
state.setdefault("basket", [])
state.setdefault("viewed", [])
state.setdefault("hidden", set())
state.setdefault("open_item", None)
state.setdefault("seen", set())
state.setdefault("open_from", None)
state.setdefault("max_price", 50)
# What one shopper typed or chose; cleared when the shopper changes.
SHOPPER_WIDGETS = {"categories": [], "max_price": 50, "query": "", "interests": []}
# Streamlit forgets a widget that is not drawn, so keep interests across pages.
if "interests" in state:
    state.interests = state.interests
state.setdefault("personalise", True)
if participant:
    if "scenario" not in state:  # a new session always starts personalised
        state.scenario = "personalised"
        study_store()[participant] = {"scenario": "personalised", "applied": "personalised"}
    entry = study_store().setdefault(participant, {"scenario": state.scenario, "applied": state.scenario})
    if entry["scenario"] != state.scenario:
        state.scenario = entry["scenario"]
        state.open_item = None
        if state.scenario == "returning":  # "Buy it again" needs it
            state.personalise = True
    entry["applied"] = state.scenario
# A visitor ID kept in the address bar survives page reloads.
elif "visitor" not in st.query_params:
    st.query_params["visitor"] = uuid.uuid4().hex[:12]


# ----------------------------------------------------------------- components
def log(surface: str, item_ids: list[str], event: str) -> None:
    who = state.context
    analytics.log_events(state.session, who["variant"], surface, item_ids, event, unit=who["unit"],
                         source=who["source"], eligible=who["eligible"])


def notify(message: str) -> None:
    # Drawn by the next full run: drawing from a dialog callback crashes the page.
    state.flash = message
    state.refresh = True


def open_item(item_id: str, surface: str) -> None:
    log(surface, [item_id], "click")
    state.open_item = item_id
    state.open_from = surface
    state.viewed = [item_id] + [i for i in state.viewed if i != item_id][:19]


def add_item(item_id: str, surface: str) -> None:
    log(surface, [item_id], "add_to_basket")
    state.basket.append(item_id)
    notify("Added to basket")


def hide_item(item_id: str, surface: str) -> None:
    log(surface, [item_id], "hide")
    state.hidden.add(item_id)
    notify("Hidden. Undo under Your preferences.")


def close_item() -> None:
    state.open_item = None


def reset_session() -> None:
    for key in ("basket", "viewed", "hidden", "open_item", "seen"):
        state.pop(key, None)
    state.update(SHOPPER_WIDGETS, penalise=False)


def shelf(title: str, cards: list[dict], surface: str, note: str = "", limit: int = 8) -> None:
    cards = [c for c in cards if c["item_id"] not in state.hidden][:limit]
    st.subheader(title)
    if note:
        st.caption(note)
    if not cards:
        st.info("No products match these filters. Try removing a category or raising the price limit.")
        return
    who = (state.context["unit"], state.context["variant"], state.context["source"], surface)
    fresh = [c["item_id"] for c in cards if (*who, c["item_id"]) not in state.seen]
    if fresh:  # one impression per user, variant, surface and product
        log(surface, fresh, "impression")
        state.seen.update((*who, i) for i in fresh)
    for start in range(0, len(cards), 4):
        for column, card in zip(st.columns(4), cards[start:start + 4]):
            with column.container(border=True):
                st.markdown(
                    f"<div class='tile' aria-hidden='true'>{ICONS[card['category']]}</div>"
                    f"<div class='name'>{html.escape(card['name'].title())}</div>"
                    f"<div class='meta'>£{card['price']:.2f} · {card['category']}</div>"
                    f"<div class='why'>{html.escape(card['reason'])}</div>", unsafe_allow_html=True)
                key = f"{surface}-{card['item_id']}"
                a, b = st.columns(2, gap="small")
                a.button("View", key=f"v-{key}", on_click=open_item, args=(card["item_id"], surface),
                         width="stretch")
                b.button("Add", key=f"a-{key}", on_click=add_item, args=(card["item_id"], surface),
                         type="primary", width="stretch")
                st.button("Not interested", key=f"h-{key}", on_click=hide_item, args=(card["item_id"], surface),
                          type="tertiary", width="stretch")


state.refresh = False
if "flash" in state:
    st.toast(state.pop("flash"))

# -------------------------------------------------------------------- sidebar
with st.sidebar:
    st.title("🪺 Brightnest")
    st.caption("Fictional retailer for a product case study. Product data: UCI Online Retail II (CC BY 4.0).")
    pages = ["Shop", "Your preferences"] + ([] if participant else ["Product analytics"])
    page = st.radio("Page", pages, label_visibility="collapsed")
    st.divider()
    customer = None
    if participant:
        if state.scenario == "returning":
            customer = returning_customers()[0]
    elif st.radio("Browsing as", ["New visitor", "Returning customer"]) == "Returning customer":
        customer = st.selectbox("Anonymised customer ID", returning_customers())
    personalise = st.toggle("Personalised recommendations", key="personalise",
                            help="Off shows popular products and ignores your history.")
    penalise = not participant and st.toggle("Fewer like dismissed (experimental)", key="penalise", disabled=not personalise,
                         help="Pushes down products named like ones you dismissed, in 'Picked for you' only. "
                              "Not validated with shoppers, so it is left out of experiment data.")
    if participant:
        state.context = experiment.study_context(participant, popular=state.scenario == "popular",
                                                 opted_out=not personalise)
    else:
        mode = st.selectbox("Home shelf", ["Experiment assignment", "Preview variant A", "Preview variant B"],
                            help="Previews are logged but never counted as experiment data.")
        state.context = experiment.context(
            customer, st.query_params["visitor"],
            preview=None if mode == "Experiment assignment" else mode[-1], opted_out=not personalise,
            experimental=penalise and personalise)
        st.caption(f"Variant {state.context['variant']} · {state.context['source'].replace('_', ' ')}")
    # Session signals belong to one shopper and must not follow a switch.
    if state.get("unit") != state.context["unit"]:
        if "unit" in state:
            state.update(basket=[], viewed=[], hidden=set(), open_item=None, seen=set())
            state.update(SHOPPER_WIDGETS)
        state.unit = state.context["unit"]
    st.divider()
    chosen = st.multiselect("Categories", CATEGORIES, key="categories", help="Derived from product names")
    max_price = st.slider("Maximum price (£)", 1, 50, key="max_price")
    price_cap = None if max_price == 50 else max_price
    st.caption(f"Basket: {len(state.basket)} item(s)")
    if state.basket:
        with st.expander("View basket"):
            for n, item_id in enumerate(state.basket):
                name = model.items.at[item_id, "name"].title()
                st.write(f"{name} · £{model.items.at[item_id, 'price']:.2f}")
                st.button(f"Remove {name}", key=f"rm-{n}", on_click=state.basket.pop, args=(n,),
                          type="tertiary")
    st.button("Reset session", on_click=reset_session)
    if participant:
        @st.fragment(run_every=2)
        def watch_moderator() -> None:
            if study_store().get(participant, {}).get("scenario", state.scenario) != state.scenario:
                st.rerun()

        watch_moderator()

filters = {"categories": chosen or None, "max_price": price_cap}

@st.dialog("Product", width="large", on_dismiss=close_item)
def product_dialog() -> None:
    if state.pop("refresh", False):  # the basket or shelves changed behind the dialog
        st.rerun()
    item = model.items.loc[state.open_item]
    st.subheader(item["name"].title())
    st.write(f"£{item['price']:.2f} · {item['category']}")
    # Credited to the shelf the shopper came from, so add-to-basket rates include it.
    st.button("Add to basket", key="detail-add", type="primary",
              on_click=add_item, args=(state.open_item, state.open_from))
    related = [c for c in model.similar(state.open_item, 40)
               if (not chosen or c["category"] in chosen)
               and (price_cap is None or c["price"] <= price_cap)]
    shelf("Similar products", related, "similar", limit=4)


# ----------------------------------------------------------------------- shop
if page == "Shop":
    history = model.customer_history(customer) if customer else model.history_vector([])
    history = model.session_history(history, state.viewed, state.basket)
    if state.open_item:
        product_dialog()

    query = st.text_input("Search products", key="query", placeholder="e.g. lunch bag, lantern, wrapping paper")
    if query:
        items = model.items[model.items["name"].str.contains(query, case=False, regex=False)]
        if chosen:
            items = items[items["category"].isin(chosen)]
        if price_cap:
            items = items[items["price"] <= price_cap]
        items = items.drop(index=list(state.hidden), errors="ignore")
        ranked = sorted(items.index, key=lambda i: -model.popularity[model.index[i]])
        shelf(f"Results for “{query}”",
              [{"item_id": i, **items.loc[i][["name", "price", "category"]].to_dict(),
                "reason": "Matches your search"} for i in ranked[:8]], "search")

    wanted = chosen
    if personalise and not customer:  # stays put after the first click
        st.markdown("#### Tell us what you are shopping for")
        interests = st.pills("Interests", CATEGORIES, selection_mode="multi", key="interests",
                             label_visibility="collapsed")
        wanted = chosen or list(interests or [])
    picks = {"categories": wanted or None, "max_price": price_cap, "exclude": state.hidden,
             "viewed": state.viewed, "basket": state.basket}

    if not personalise:
        shelf("Popular right now",
              model.recommend(model.history_vector([]), 12, exclude=state.hidden, **filters), "main",
              "Personalisation is off.")
    else:
        variant_b = state.context["variant"] == "B"
        if history.nnz == 0:  # identical in both arms
            shelf("Popular in your interests" if wanted else "Popular right now",
                  model.recommend(history, 12, **picks), "main",
                  "You have no history yet, so these are ranked by recent popularity.")
        else:
            dismissed = state.hidden if penalise and variant_b else ()
            note = ("Based on purchases, views and basket. New to you only." if variant_b
                    else "What other shoppers are buying. New to you only.")
            if dismissed:
                note += f" Experimental: fewer like the {len(dismissed)} you dismissed."
            shelf("Picked for you" if variant_b else "Popular right now",
                  model.recommend(history, 12, method="hybrid" if variant_b else "popularity",
                                  max_per_category=category_cap, dismissed=dismissed, **picks),
                  "main", note)
        if customer:  # both arms keep it, so only the home shelf differs
            own = model.buy_again(model.customer_history(customer), 4, exclude=state.hidden, **filters)
            if own:
                shelf("Buy it again", own, "buy_again", limit=4)

    shelf("Trending this month", model.trending(12, **filters), "trending",
          f"Fastest-growing buyer numbers. Data ends {model.as_of:%d %B %Y}.", limit=4)

# ---------------------------------------------------------------- preferences
elif page == "Your preferences":
    st.header("What shapes your recommendations")
    if customer:
        prefs = analytics.customer_preferences(df, model.items, customer)
        a, b = st.columns(2)
        a.metric("Past orders", prefs["orders"])
        b.metric("Typical item price", f"£{prefs['typical_price']:.2f}")
        mix = prefs["category_mix"].sort_values()
        fig = px.bar(x=mix.values, y=mix.index, orientation="h", title="Share of purchased lines by category",
                     color_discrete_sequence=[ACCENT])
        fig.update_layout(xaxis_tickformat=".0%", xaxis_title=None, yaxis_title=None)
        st.plotly_chart(fig, width="stretch")
        st.write("**Bought most often:** " + ", ".join(n.title() for n in prefs["top_products"]))
    else:
        st.info("New visitors have no purchase history. Views and basket items in this session are used.")
    st.write(f"**This session:** {len(state.viewed)} viewed, {len(state.basket)} in basket, "
             f"{len(state.hidden)} hidden.")
    if state.hidden:
        st.subheader("Products you dismissed")
        st.caption("Kept for this session only.")
        for item_id in sorted(state.hidden):
            name = model.items.at[item_id, "name"].title()
            st.button(f"Show {name} again", key=f"u-{item_id}", on_click=state.hidden.discard,
                      args=(item_id,))
    st.caption("Turn off “Personalised recommendations” in the sidebar to stop using history, views and basket. Dismissed products stay hidden.")

# ------------------------------------------------------------------ analytics
else:
    st.header("Product analytics")
    business, ml, demo, ab = st.tabs(["Business (historical)", "Model quality (offline)",
                                      "Demo engagement", "A/B simulator"])
    with business:
        k = analytics.business_kpis(df)
        cols = st.columns(4)
        cols[0].metric("Revenue", f"£{k['revenue'] / 1e6:.2f}m")
        cols[1].metric("Orders", f"{k['orders']:,}")
        cols[2].metric("Average order value", f"£{k['average_order_value']:.0f}")
        cols[3].metric("Repeat customer rate", f"{k['repeat_customer_rate']:.0%}")
        trend = analytics.monthly_trend(df)
        st.plotly_chart(px.bar(trend, x="month", y="revenue", title="Monthly revenue (£)",
                               color_discrete_sequence=[ACCENT]), width="stretch")
        st.caption(f"Identified, completed product purchases only. Final month is partial. The top 10% of "
                   f"products earn {analytics.revenue_concentration(df):.0%} of revenue. These figures "
                   "describe the past; none is attributable to this recommender.")
        st.subheader("What can be measured today")
        st.dataframe(pd.DataFrame(METRIC_READINESS, columns=["Metric", "Status", "What is needed"]),
                     hide_index=True, width="stretch")
        size = analytics.revenue_test_size(df, 0.05)
        st.caption(f"Spend per customer is very uneven (mean £{size['mean']:,.0f}, median £{size['median']:,.0f} "
                   f"in the last 90 days). Detecting a 5% change in revenue per customer would need about "
                   f"{size['per_group']:,} customers per group; only {size['customers']:,} bought in that window.")
    with ml:
        if not RESULTS.exists():
            st.warning("Run `python -m src.evaluation` to compute model metrics.")
        else:
            saved = json.loads(RESULTS.read_text(encoding="utf-8"))
            table = pd.DataFrame(saved["test"]).T
            st.dataframe(table.style.format("{:.4f}"), width="stretch")
            st.plotly_chart(px.bar(x=table.index, y=table["ndcg"], title="NDCG@10 on the final 90 days",
                                   color_discrete_sequence=[ACCENT]).update_layout(xaxis_title=None, yaxis_title=None),
                            width="stretch")
            st.caption(f"{saved['split']['evaluated_customers']:,} customers, products new to each customer. "
                       "This window was examined more than once, and the baselines here reuse the hybrid's "
                       "settings, which flatters the hybrid; see the backtest below. "
                       "Offline accuracy does not show that the business will benefit.")
            if BACKTEST.exists():
                folds = json.loads(BACKTEST.read_text(encoding="utf-8"))["folds"]
                st.subheader("Backtest (NDCG@10, each method tuned separately)")
                st.dataframe(pd.DataFrame(
                    [{"window": f"{f['window'][0]} to {f['window'][1]}",
                      **{m: round(v["ndcg"], 4) for m, v in f["scored"].items()}}
                     for f in (folds["F0"], folds["F2"], folds["F3"])]), hide_index=True, width="stretch")
    with demo:
        table = analytics.funnel()
        if table.empty:
            st.info("No events yet. Browse the shop, then return here.")
        else:
            st.dataframe(table.style.format({"ctr": "{:.1%}", "add_rate": "{:.1%}"}, na_rep="-"),
                         hide_index=True, width="stretch")
        st.caption("Events from people clicking this local demo, including rehearsals and usability sessions. "
                   "This is not behaviour from a live shop.")
        st.subheader("Experiment instrumentation check")
        st.dataframe(analytics.experiment_summary().style.format(
            {"click_rate": "{:.0%}", "add_rate": "{:.0%}", "hide_rate": "{:.0%}"}, na_rep="-"),
            hide_index=True, width="stretch")
        st.caption("Eligible users under real assignment, home shelf only. Click rate is the primary metric; "
                   "add and hide rates are secondary and guardrail. These are local test clicks, "
                   "NOT experiment results.")
    with ab:
        st.warning("SIMULATION. No real experiment has been run. Rates below are assumptions you choose.")
        a, b, c, d = st.columns(4)
        baseline = a.number_input("Assumed control click rate", 0.005, 0.5, 0.20, 0.01, format="%.3f")
        mde = b.number_input("Detectable lift (for sizing)", 0.01, 0.5, 0.25, 0.01)
        worthwhile = c.number_input("Minimum worthwhile lift", 0.01, 0.5, 0.10, 0.01)
        lift = d.number_input("Assumed true lift", -0.2, 0.5, 0.25, 0.01)
        n = experiment.sample_size_per_group(baseline, mde)
        st.metric("Customers needed per group (80% power, 5% significance)", f"{n:,}")
        st.caption("This data has only about 650 to 1,150 returning customers per group in a 90-day window.")
        out = experiment.simulate(baseline, lift, n, min_lift=worthwhile)
        low, high = out["ci95"]
        st.write(f"Simulated control {out['rate_a']:.2%}, treatment {out['rate_b']:.2%}, difference "
                 f"95% CI [{low:+.2%}, {high:+.2%}], p = {out['p_value']:.3f}")
        st.write(f"**Simulated decision: {out['decision']}.** {out['why']}")
