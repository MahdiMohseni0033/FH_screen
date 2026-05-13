"""Screening strategy simulation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from fh_screener.config import ModelConfig
from fh_screener.economics import add_economic_outputs
from fh_screener.family import relatives_up_to_degree
from fh_screener.population import get_alive_population


@dataclass(frozen=True)
class ScreeningStrategy:
    name: str
    age_min: int
    age_max: int

    def eligible_index_cases(self, population: pd.DataFrame, year: int) -> pd.DataFrame:
        alive = get_alive_population(population, year)
        ages = year - alive["birth_year"]
        return alive.loc[ages.between(self.age_min, self.age_max)].copy()


class UniversalChildScreening(ScreeningStrategy):
    def __init__(self, age_min: int = 1, age_max: int = 2) -> None:
        super().__init__("universal_child", age_min, age_max)


class FAMCAT2Screening(ScreeningStrategy):
    def __init__(self, age_min: int = 18, age_max: int = 39) -> None:
        super().__init__("famcat2", age_min, age_max)


class OpportunisticScreening(ScreeningStrategy):
    def __init__(self, age_min: int = 0, age_max: int = 115) -> None:
        super().__init__("opportunistic", age_min, age_max)


def _sample_ids(ids: list[int], probability: float, rng: np.random.Generator) -> set[int]:
    if probability <= 0 or not ids:
        return set()
    if probability >= 1:
        return set(ids)
    draws = rng.random(len(ids)) < probability
    return {ids[index] for index, selected in enumerate(draws) if selected}


def classify_index_screen(
    eligible: pd.DataFrame,
    config: ModelConfig,
    rng: np.random.Generator,
) -> tuple[set[int], set[int], set[int], set[int], set[int]]:
    participated = _sample_ids(
        eligible["personal_id"].astype(int).tolist(),
        config.screening.index_case_participation_rate,
        rng,
    )
    tested = eligible.loc[eligible["personal_id"].isin(participated)]
    true_positive: set[int] = set()
    false_positive: set[int] = set()
    true_negative: set[int] = set()
    false_negative: set[int] = set()
    for row in tested.itertuples(index=False):
        person_id = int(row.personal_id)
        if int(row.fh_status) > 0:
            if float(rng.random()) < config.screening.sensitivity:
                true_positive.add(person_id)
            else:
                false_negative.add(person_id)
        else:
            if float(rng.random()) < (1.0 - config.screening.specificity):
                false_positive.add(person_id)
            else:
                true_negative.add(person_id)
    return participated, true_positive, false_positive, true_negative, false_negative


def cascade_test_relatives(
    index_cases: set[int],
    population: pd.DataFrame,
    year: int,
    config: ModelConfig,
    rng: np.random.Generator,
    already_detected: set[int] | None = None,
) -> tuple[set[int], set[int], set[int]]:
    already_detected = already_detected or set()
    candidate_ids: set[int] = set()
    for index_id in index_cases:
        candidate_ids.update(
            relatives_up_to_degree(
                population,
                index_id,
                max_degree=config.screening.cascade_degree,
                year=year,
                include_dead=False,
            )
        )
    candidate_ids.difference_update(already_detected)
    participated = _sample_ids(sorted(candidate_ids), config.screening.relative_participation_rate, rng)
    tested = population.loc[population["personal_id"].isin(participated)]
    relative_true_positive = set(tested.loc[tested["fh_status"] > 0, "personal_id"].astype(int).tolist())
    relative_true_negative = participated - relative_true_positive
    return participated, relative_true_positive, relative_true_negative


def run_screening_simulation(
    population: pd.DataFrame,
    strategy: ScreeningStrategy,
    config: ModelConfig,
) -> pd.DataFrame:
    rng = np.random.default_rng(config.population.random_seed + 10_000)
    detected_fh: set[int] = set()
    screened_index: set[int] = set()
    records: list[dict[str, int | float | str]] = []
    start = config.screening.screening_start_year
    for offset in range(config.screening.screening_duration_years):
        year = start + offset
        eligible = strategy.eligible_index_cases(population, year)
        eligible = eligible.loc[~eligible["personal_id"].isin(screened_index)]
        participated, tp_index, fp_index, tn_index, fn_index = classify_index_screen(eligible, config, rng)
        screened_index.update(participated)
        new_tp_index = tp_index - detected_fh
        detected_fh.update(new_tp_index)
        relatives_tested, tp_relatives, tn_relatives = cascade_test_relatives(
            new_tp_index,
            population,
            year,
            config,
            rng,
            already_detected=detected_fh,
        )
        new_tp_relatives = tp_relatives - detected_fh
        detected_fh.update(new_tp_relatives)
        alive = get_alive_population(population, year)
        alive_fh = set(alive.loc[alive["fh_status"] > 0, "personal_id"].astype(int).tolist())
        records.append(
            {
                "strategy": strategy.name,
                "year": year,
                "eligible_index_cases": int(len(eligible)),
                "index_tested": int(len(participated)),
                "true_positive_index": int(len(tp_index)),
                "false_positive_index": int(len(fp_index)),
                "true_negative_index": int(len(tn_index)),
                "false_negative_index": int(len(fn_index)),
                "relatives_tested": int(len(relatives_tested)),
                "true_positive_relatives": int(len(tp_relatives)),
                "true_negative_relatives": int(len(tn_relatives)),
                "new_true_positives": int(len(new_tp_index) + len(new_tp_relatives)),
                "false_positives": int(len(fp_index)),
                "detected_fh_cumulative": int(len(detected_fh)),
                "alive_fh": int(len(alive_fh)),
                "missed_fh": int(len(alive_fh - detected_fh)),
                "detection_rate": float(len(detected_fh) / len(alive_fh)) if alive_fh else 0.0,
                "relatives_found_per_index": float(len(tp_relatives) / len(new_tp_index)) if new_tp_index else 0.0,
            }
        )
    return add_economic_outputs(pd.DataFrame(records), config.economics)
