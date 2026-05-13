import numpy as np

from fh_screener.config import FHConfig
from fh_screener.fh_inheritance import inherit_fh


def test_one_heterozygous_parent_probability_is_approximately_half():
    rng = np.random.default_rng(1)
    values = [inherit_fh(1, 0, FHConfig(), rng) for _ in range(20_000)]
    assert 0.47 < (sum(v > 0 for v in values) / len(values)) < 0.53


def test_two_heterozygous_parents_probabilities():
    rng = np.random.default_rng(2)
    values = [inherit_fh(1, 1, FHConfig(), rng) for _ in range(40_000)]
    hefh = sum(v == 1 for v in values) / len(values)
    hofh = sum(v == 2 for v in values) / len(values)
    assert 0.47 < hefh < 0.53
    assert 0.23 < hofh < 0.27
