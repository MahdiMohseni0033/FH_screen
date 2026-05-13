import pandas as pd

from fh_screener.config import EconomicsConfig
from fh_screener.economics import add_economic_outputs, incremental_cost_effectiveness, lookup_age_bracket


def test_age_bracket_lookup():
    assert lookup_age_bracket(34, {"20-34": 10.0}) == 10.0
    assert lookup_age_bracket(35, {"20-34": 10.0}) == 0.0


def test_economic_columns_added():
    results = pd.DataFrame(
        [{"index_tested": 2, "relatives_tested": 3, "false_positives": 1, "new_true_positives": 4}]
    )
    config = EconomicsConfig(screening_test_cost=5, genetic_test_cost=10, false_positive_followup_cost=2)
    out = add_economic_outputs(results, config)
    assert out["total_cost"].iloc[0] == 42
    assert incremental_cost_effectiveness(out)["incremental_cost"] == 42
