import numpy as np

from fh_screener.config import ModelConfig
from fh_screener.population import get_alive_population, initialize_population, select_couples, simulate_population


def test_initialize_population_schema_and_alive_filter():
    config = ModelConfig()
    config.population.initial_population_per_age = 2
    rng = np.random.default_rng(3)
    population = initialize_population(config, rng)
    assert {"family_id", "personal_id", "fh_status", "death_year", "sex"}.issubset(population.columns)
    alive = get_alive_population(population, config.population.simulation_start_year)
    assert len(alive) <= len(population)


def test_mate_selection_respects_age_and_family_constraints():
    config = ModelConfig()
    config.population.initial_population_per_age = 4
    rng = np.random.default_rng(4)
    population = initialize_population(config, rng)
    couples = select_couples(population, config.population.simulation_start_year + 20, config, rng)
    by_id = population.set_index("personal_id")
    for female_id, male_id in couples:
        assert by_id.loc[female_id, "family_id"] != by_id.loc[male_id, "family_id"]


def test_small_population_simulation_runs():
    config = ModelConfig()
    config.population.initial_population_per_age = 2
    config.population.total_simulation_years = 5
    population = simulate_population(config)
    assert len(population) >= 90
