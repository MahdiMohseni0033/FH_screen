"""Probability distributions used by population generation."""

from __future__ import annotations

import numpy as np

from fh_screener.config import FertilityConfig, MortalityConfig


def normalise(values: np.ndarray) -> np.ndarray:
    values = np.asarray(values, dtype=float)
    total = values.sum()
    if total <= 0:
        raise ValueError("Cannot normalise a distribution with non-positive total.")
    return values / total


def gaussian_distribution(ages: np.ndarray, k: float, c: float, amplitude: float = 1.0) -> np.ndarray:
    return amplitude * np.exp(-k * (ages - c) ** 2)


def annual_birth_probabilities(config: FertilityConfig, simulation_year: int) -> dict[int, float]:
    ages = np.arange(config.female_fertile_age_min, config.female_fertile_age_max + 1)
    raw = gaussian_distribution(
        ages,
        k=config.birth_gaussian_k,
        c=config.birth_gaussian_c,
        amplitude=config.birth_gaussian_amplitude,
    )
    profile = normalise(raw)
    tpfr = (
        config.stabilised_total_period_fertility_rate
        if simulation_year >= config.stabilised_tpfr_after_year
        else config.total_period_fertility_rate
    )
    return dict(zip(ages.tolist(), (profile * tpfr).tolist()))


def mortality_probabilities(config: MortalityConfig, max_age: int, fh: bool = False) -> np.ndarray:
    ages = np.arange(0, max_age + 1)
    if fh:
        raw = gaussian_distribution(ages, config.fh_k, config.fh_c)
    else:
        raw = gaussian_distribution(ages, config.general_k, config.general_c)
    return normalise(raw)


def sample_death_year(
    birth_year: int,
    fh_status: int,
    mortality: MortalityConfig,
    max_age: int,
    rng: np.random.Generator,
) -> int:
    probabilities = mortality_probabilities(mortality, max_age, fh=fh_status > 0)
    age_at_death = int(rng.choice(np.arange(0, max_age + 1), p=probabilities))
    return birth_year + age_at_death
