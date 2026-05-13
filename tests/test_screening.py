from fh_screener.config import ModelConfig
from fh_screener.screening import UniversalChildScreening, cascade_test_relatives, classify_index_screen, run_screening_simulation


def test_screening_classification_deterministic(toy_family):
    import numpy as np

    config = ModelConfig()
    config.screening.sensitivity = 1.0
    config.screening.specificity = 1.0
    rng = np.random.default_rng(5)
    _, tp, fp, tn, fn = classify_index_screen(toy_family, config, rng)
    assert tp == {1, 3, 6, 8}
    assert not fp
    assert fn == set()
    assert 99 in tn


def test_cascade_testing_finds_living_relatives(toy_family):
    import numpy as np

    config = ModelConfig()
    config.screening.cascade_degree = 3
    rng = np.random.default_rng(6)
    tested, tp, tn = cascade_test_relatives({6}, toy_family, 2025, config, rng)
    assert 3 in tested
    assert 8 in tp
    assert 99 not in tested
    assert tested == tp | tn


def test_screening_prevents_double_counting(toy_family):
    config = ModelConfig()
    config.screening.screening_start_year = 2021
    config.screening.screening_duration_years = 3
    config.screening.universal_child_age_min = 1
    config.screening.universal_child_age_max = 5
    results = run_screening_simulation(toy_family, UniversalChildScreening(1, 5), config)
    assert results["detected_fh_cumulative"].is_monotonic_increasing
    assert results["new_true_positives"].sum() == results["detected_fh_cumulative"].iloc[-1]
