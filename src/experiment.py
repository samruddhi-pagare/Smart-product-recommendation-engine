"""A/B test design tools and a clearly simulated experiment.

No real traffic exists. `simulate` draws outcomes from rates chosen by the
analyst; it shows how the decision rule behaves, not how customers behave.
"""
from __future__ import annotations

import hashlib
import math
import re

import numpy as np
from scipy.stats import chi2, norm


EXPERIMENT = "reco-home-v1"
PARTICIPANT_CODE = re.compile(r"[A-Z0-9_-]{1,16}")


def context(customer_id: int | None, visitor_id: str, preview: str | None = None,
            opted_out: bool = False, experimental: bool = False) -> dict:
    """Who is shopping, which variant they get and whether it counts for analysis.

    The variant is a pure function of the unit ID, so it persists without being
    stored. Only returning customers are eligible: with no history the two
    arms show the same popular list.
    """
    unit = f"c-{customer_id}" if customer_id is not None else f"v-{visitor_id}"
    if opted_out:
        variant, source = "A", "opted_out"
    elif preview:
        variant, source = preview, "preview"
    elif experimental:  # an untested ranking change must not enter the analysis
        variant, source = assign(unit), "experimental"
    else:
        variant, source = assign(unit), "experiment"
    return {"unit": unit, "variant": variant, "source": source,
            "eligible": customer_id is not None and source == "experiment"}


def study_context(code: str, popular: bool = False, opted_out: bool = False) -> dict:
    """A usability-test participant: fixed list, own ID, never experiment data.

    Personalised (B) unless the moderator asks for the popular list or the
    participant switches personalisation off.
    """
    return {"unit": f"p-{code}", "variant": "A" if popular or opted_out else "B",
            "source": "study", "eligible": False}


def assign(customer_id: str, experiment: str = EXPERIMENT) -> str:
    """Stable 50/50 assignment by hashing the randomisation unit."""
    digest = hashlib.sha256(f"{experiment}:{customer_id}".encode()).digest()
    return "B" if digest[0] % 2 else "A"


def sample_size_per_group(baseline: float, relative_lift: float,
                          alpha: float = 0.05, power: float = 0.8) -> int:
    """Two-sided two-proportion z-test."""
    p1, p2 = baseline, baseline * (1 + relative_lift)
    if not (0 < p1 < 1 and 0 < p2 < 1) or p1 == p2:
        raise ValueError("Rates must be different and between 0 and 1")
    pooled = (p1 + p2) / 2
    a = norm.ppf(1 - alpha / 2) * math.sqrt(2 * pooled * (1 - pooled))
    b = norm.ppf(power) * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return math.ceil(((a + b) / abs(p2 - p1)) ** 2)


def two_proportion_test(success_a: int, n_a: int, success_b: int, n_b: int) -> dict:
    pa, pb = success_a / n_a, success_b / n_b
    pooled = (success_a + success_b) / (n_a + n_b)
    se0 = math.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    se = math.sqrt(pa * (1 - pa) / n_a + pb * (1 - pb) / n_b)
    p_value = 2 * norm.sf(abs(pb - pa) / se0) if se0 else 1.0
    z = norm.ppf(0.975)
    return {"rate_a": pa, "rate_b": pb, "difference": pb - pa, "p_value": float(p_value),
            "ci95": (pb - pa - z * se, pb - pa + z * se)}


def sample_ratio_mismatch(n_a: int, n_b: int) -> float:
    """p-value for the planned 50/50 split; below 0.001 means do not trust results."""
    expected = (n_a + n_b) / 2
    stat = ((n_a - expected) ** 2 + (n_b - expected) ** 2) / expected
    return float(chi2.sf(stat, 1))


def decide(primary: dict, guardrails_ok: bool, min_lift: float, srm_p: float) -> tuple[str, str]:
    """Ship, Iterate or Stop, following docs/experimentation plan."""
    low, high = primary["ci95"]
    target = primary["rate_a"] * min_lift
    if srm_p < 0.001:
        return "Invalid", "Sample ratio mismatch: fix assignment or logging and rerun."
    if not guardrails_ok:
        return "Stop", "A guardrail was breached."
    if low > 0 and primary["difference"] >= target:
        return "Ship", "Significant gain that meets the minimum worthwhile lift."
    if high < target:
        return "Stop", "The data rule out the minimum worthwhile lift."
    return "Iterate", "Inconclusive: the worthwhile lift is neither shown nor ruled out."


def simulate(baseline: float, true_lift: float, n_per_group: int, seed: int = 42,
             min_lift: float = 0.05, guardrails_ok: bool = True) -> dict:
    rng = np.random.default_rng(seed)
    a = int(rng.binomial(n_per_group, baseline))
    b = int(rng.binomial(n_per_group, baseline * (1 + true_lift)))
    primary = two_proportion_test(a, n_per_group, b, n_per_group)
    decision, why = decide(primary, guardrails_ok, min_lift, sample_ratio_mismatch(n_per_group, n_per_group))
    return {**primary, "decision": decision, "why": why, "simulated": True}
