"""Cost and QALY calculations for screening outputs."""

from __future__ import annotations

import pandas as pd

from fh_screener.config import EconomicsConfig


def lookup_age_bracket(age: int, values: dict[str, float]) -> float:
    for label, value in values.items():
        lower_text, upper_text = label.split("-", maxsplit=1)
        if int(lower_text) <= age <= int(upper_text):
            return float(value)
    return 0.0


def lifetime_treatment_cost(age: int, config: EconomicsConfig) -> float:
    return lookup_age_bracket(age, config.lifetime_treatment_cost_by_age)


def lifetime_qaly_gain(age: int, config: EconomicsConfig) -> float:
    return lookup_age_bracket(age, config.lifetime_qaly_gain_by_age)


def add_economic_outputs(results: pd.DataFrame, config: EconomicsConfig) -> pd.DataFrame:
    results = results.copy()
    results["screening_cost"] = results["index_tested"] * config.screening_test_cost
    results["genetic_testing_cost"] = results["relatives_tested"] * config.genetic_test_cost
    results["false_positive_cost"] = results["false_positives"] * config.false_positive_followup_cost
    results["treatment_cost"] = results["new_true_positives"] * 0.0
    results["qalys_gained"] = results["new_true_positives"] * 0.0
    results["total_cost"] = (
        results["screening_cost"]
        + results["genetic_testing_cost"]
        + results["false_positive_cost"]
        + results["treatment_cost"]
    )
    results["cumulative_cost"] = results["total_cost"].cumsum()
    results["cumulative_qalys"] = results["qalys_gained"].cumsum()
    results["cost_per_qaly"] = results.apply(
        lambda row: row["cumulative_cost"] / row["cumulative_qalys"]
        if row["cumulative_qalys"] > 0
        else 0.0,
        axis=1,
    )
    return results


def incremental_cost_effectiveness(
    intervention: pd.DataFrame,
    comparator: pd.DataFrame | None = None,
) -> dict[str, float]:
    comparator_cost = 0.0
    comparator_qalys = 0.0
    if comparator is not None and not comparator.empty:
        comparator_cost = float(comparator["cumulative_cost"].iloc[-1])
        comparator_qalys = float(comparator["cumulative_qalys"].iloc[-1])
    cost = float(intervention["cumulative_cost"].iloc[-1]) if not intervention.empty else 0.0
    qalys = float(intervention["cumulative_qalys"].iloc[-1]) if not intervention.empty else 0.0
    incremental_cost = cost - comparator_cost
    incremental_qalys = qalys - comparator_qalys
    return {
        "incremental_cost": incremental_cost,
        "incremental_qalys": incremental_qalys,
        "icer": incremental_cost / incremental_qalys if incremental_qalys else 0.0,
    }
