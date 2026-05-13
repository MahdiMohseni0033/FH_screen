"""High-level simulation helpers."""

from __future__ import annotations

from fh_screener.config import ModelConfig
from fh_screener.population import simulate_population, stabilised_snapshot
from fh_screener.screening import FAMCAT2Screening, ScreeningStrategy, UniversalChildScreening


def build_strategy(name: str, config: ModelConfig) -> ScreeningStrategy:
    if name == "universal_child":
        return UniversalChildScreening(
            config.screening.universal_child_age_min,
            config.screening.universal_child_age_max,
        )
    if name == "famcat2":
        return FAMCAT2Screening(config.screening.famcat2_age_min, config.screening.famcat2_age_max)
    raise ValueError(f"Unknown screening strategy: {name}")


def run_population_and_snapshot(config: ModelConfig):
    population = simulate_population(config)
    return population, stabilised_snapshot(population, config)
