"""
v2_common.py  -  helpers shared by the version 2 analyses (spec.md section 18.2).

Version 2 changes no version 1 data, definition or output. Events, returns and the narrowed
definition come from analysis.py; the scripts write only to data/clean/analysis/v2/ and figures/v2/.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import analysis as A

OUT = A.ROOT / "data/clean/analysis/v2"
FIG = A.ROOT / "figures/v2"
H = A.PRIMARY_H
N_BOOT = 10_000
SEED = 42
MIN_WEEKS = 10                                 # fewer calendar weeks than this: underpowered
OUTCOMES = [f"RP_{H}", f"RN_{H}", f"dg_{H}"]


def load_kept_events(panel_path=A.PANEL) -> tuple[pd.DataFrame, int]:
    """The primary events left after the Treasury exclusion, and how many lacked an outcome."""
    panel = pd.read_csv(panel_path, parse_dates=["date"])
    events = A.event_table(A.add_returns(panel), "event")
    return drop_missing_outcomes(A.price_share_population(events))


def drop_missing_outcomes(events: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """NOTE: analysis.closure_group labels a missing outcome "narrowed", so remove those first."""
    is_missing = events[OUTCOMES].isna().any(axis=1)
    return events[~is_missing].reset_index(drop=True), int(is_missing.sum())


def narrowed(events: pd.DataFrame) -> pd.DataFrame:
    if events[OUTCOMES].isna().any(axis=None):
        raise ValueError("events with a missing outcome must be removed before grouping")
    is_narrowed = A.closure_group(events[f"dg_{H}"], events["log_gap"]) == "narrowed"
    return events[is_narrowed].reset_index(drop=True)


def percentile_ci(draws) -> tuple[float, float]:
    draws = np.asarray(draws, float)
    low, high = np.percentile(draws[np.isfinite(draws)], [2.5, 97.5])
    return float(low), float(high)


def bootstrap_p(draws) -> float:
    draws = np.asarray(draws, float)
    draws = draws[np.isfinite(draws)]
    return float(min(1.0, 2 * min((draws <= 0).mean(), (draws >= 0).mean())))


def format_p(p: float, n_boot: int = N_BOOT) -> str:
    if p == 0:
        return f"p < {2 / n_boot:.4f}"
    return f"p = {p:.4f}" if p < 0.001 else f"p = {p:.3f}"


def verdict(is_condition_met: bool, week_counts: list[int]) -> str:
    if min(week_counts) < MIN_WEEKS:
        return "underpowered"
    return "held" if is_condition_met else "failed"
