"""Population microsimulation.

The original notebook represented citizens as 8-item tuples:
family id, birth year, birth order, personal id, couple id, parental couple id,
FH status, and death year. This module preserves those fields and adds sex plus
explicit mother/father identifiers to make relationship tracing auditable.
"""

from __future__ import annotations

from itertools import count

import numpy as np
import pandas as pd

from fh_screener.config import ModelConfig
from fh_screener.distributions import annual_birth_probabilities, sample_death_year
from fh_screener.fh_inheritance import inherit_fh, seed_fh_status
from fh_screener.family import relatives_up_to_degree
from fh_screener.schemas import Individual, population_frame


def initialize_population(config: ModelConfig, rng: np.random.Generator) -> pd.DataFrame:
    records: list[Individual] = []
    id_counter = count(1)
    start = config.population.simulation_start_year
    for age in range(config.population.initial_age_min, config.population.initial_age_max + 1):
        birth_year = start - age
        for n in range(config.population.initial_population_per_age):
            personal_id = next(id_counter)
            family_id = personal_id
            couple_id = next(id_counter)
            parental_couple_id = next(id_counter)
            sex = "F" if (n % 2 == 0) else "M"
            fh_status = seed_fh_status(config.fh.seeding_prevalence, rng)
            death_year = sample_death_year(
                birth_year,
                fh_status,
                config.mortality,
                config.population.max_age,
                rng,
            )
            records.append(
                Individual(
                    family_id=family_id,
                    birth_year=birth_year,
                    birth_order=1,
                    personal_id=personal_id,
                    couple_id=couple_id,
                    parental_couple_id=parental_couple_id,
                    fh_status=fh_status,
                    death_year=death_year,
                    sex=sex,
                )
            )
    return population_frame(records)


def get_alive_population(population: pd.DataFrame, year: int) -> pd.DataFrame:
    return population.loc[(population["birth_year"] <= year) & (population["death_year"] >= year)].copy()


def assign_death_years(population: pd.DataFrame, config: ModelConfig, rng: np.random.Generator) -> pd.DataFrame:
    population = population.copy()
    for index, row in population.iterrows():
        population.loc[index, "death_year"] = sample_death_year(
            int(row["birth_year"]),
            int(row["fh_status"]),
            config.mortality,
            config.population.max_age,
            rng,
        )
    return population


def select_couples(population: pd.DataFrame, year: int, config: ModelConfig, rng: np.random.Generator) -> list[tuple[int, int]]:
    alive = get_alive_population(population, year)
    already_partnered = alive.loc[alive["couple_id"].duplicated(keep=False), "personal_id"].astype(int)
    unpartnered = alive.loc[~alive["personal_id"].isin(set(already_partnered.tolist()))].copy()
    females = unpartnered.loc[
        (unpartnered["sex"] == "F")
        & (year - unpartnered["birth_year"]).between(
            config.fertility.female_fertile_age_min,
            config.fertility.female_fertile_age_max,
        )
    ]
    males = unpartnered.loc[
        (unpartnered["sex"] == "M")
        & (year - unpartnered["birth_year"]).between(
            config.fertility.male_fertile_age_min,
            config.fertility.male_fertile_age_max,
        )
    ]
    female_ids = females["personal_id"].astype(int).tolist()
    male_ids = males["personal_id"].astype(int).tolist()
    rng.shuffle(female_ids)
    rng.shuffle(male_ids)
    used_males: set[int] = set()
    couples: list[tuple[int, int]] = []
    by_id = population.set_index("personal_id")
    for female_id in female_ids:
        female = by_id.loc[female_id]
        candidates = []
        for male_id in male_ids:
            if male_id in used_males:
                continue
            male = by_id.loc[male_id]
            age_difference = int(male["birth_year"]) - int(female["birth_year"])
            if not (
                config.fertility.permitted_age_difference_min
                <= age_difference
                <= config.fertility.permitted_age_difference_max
            ):
                continue
            if int(female["family_id"]) == int(male["family_id"]):
                continue
            if male_id in relatives_up_to_degree(population, female_id, max_degree=3):
                continue
            candidates.append(male_id)
        if candidates:
            male_id = int(rng.choice(candidates))
            used_males.add(male_id)
            couples.append((female_id, male_id))
    return couples


def _next_available_id(population: pd.DataFrame) -> int:
    values = [
        int(population["personal_id"].max()),
        int(population["family_id"].max()),
        int(population["couple_id"].max()),
        int(population["parental_couple_id"].max()),
    ]
    return max(values) + 1


def _assign_new_couple_ids(population: pd.DataFrame, couples: list[tuple[int, int]]) -> pd.DataFrame:
    population = population.copy()
    next_id = _next_available_id(population)
    for female_id, male_id in couples:
        population.loc[population["personal_id"].isin([female_id, male_id]), "couple_id"] = next_id
        next_id += 1
    return population


def simulate_births(
    population: pd.DataFrame,
    couples: list[tuple[int, int]],
    year: int,
    config: ModelConfig,
    rng: np.random.Generator,
) -> pd.DataFrame:
    if couples:
        population = _assign_new_couple_ids(population, couples)
    by_id = population.set_index("personal_id")
    active_couple_ids = set(population.loc[population["couple_id"].duplicated(keep=False), "couple_id"].astype(int))
    birth_probs = annual_birth_probabilities(config.fertility, year - config.population.simulation_start_year)
    next_id = _next_available_id(population)
    new_records: list[Individual] = []
    for couple_id in sorted(active_couple_ids):
        partners = population.loc[population["couple_id"] == couple_id]
        if len(partners) < 2:
            continue
        female_rows = partners.loc[partners["sex"] == "F"]
        male_rows = partners.loc[partners["sex"] == "M"]
        if female_rows.empty or male_rows.empty:
            continue
        mother = female_rows.iloc[0]
        father = male_rows.iloc[0]
        if not (int(mother["birth_year"]) <= year <= int(mother["death_year"])):
            continue
        mother_age = year - int(mother["birth_year"])
        if mother_age not in birth_probs:
            continue
        if float(rng.random()) > birth_probs[mother_age]:
            continue
        existing_children = population.loc[population["parental_couple_id"] == couple_id]
        birth_order = len(existing_children) + 1
        fh_status = inherit_fh(int(mother["fh_status"]), int(father["fh_status"]), config.fh, rng)
        death_year = sample_death_year(year, fh_status, config.mortality, config.population.max_age, rng)
        personal_id = next_id
        next_id += 1
        child_couple_id = next_id
        next_id += 1
        sex = "F" if float(rng.random()) < config.population.sex_ratio_female else "M"
        new_records.append(
            Individual(
                family_id=int(mother["family_id"]),
                birth_year=year,
                birth_order=birth_order,
                personal_id=personal_id,
                couple_id=child_couple_id,
                parental_couple_id=couple_id,
                fh_status=fh_status,
                death_year=death_year,
                sex=sex,
                mother_id=int(mother["personal_id"]),
                father_id=int(father["personal_id"]),
            )
        )
    if not new_records:
        return population
    return pd.concat([population, population_frame(new_records)], ignore_index=True)


def simulate_population(config: ModelConfig) -> pd.DataFrame:
    rng = np.random.default_rng(config.population.random_seed)
    population = initialize_population(config, rng)
    start = config.population.simulation_start_year
    end = start + config.population.total_simulation_years
    for year in range(start, end):
        couples = select_couples(population, year, config, rng)
        population = simulate_births(population, couples, year, config, rng)
    return population.reset_index(drop=True)


def stabilised_snapshot(population: pd.DataFrame, config: ModelConfig) -> pd.DataFrame:
    year = config.population.simulation_start_year + config.population.burn_in_years
    return get_alive_population(population, year)
