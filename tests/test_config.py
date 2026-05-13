from fh_screener.config import ModelConfig


def test_config_loading_defaults_and_overrides():
    config = ModelConfig.from_file("configs/example.yaml")
    assert config.population.initial_population_per_age == 4
    assert config.population.random_seed == 7
    assert config.fh.seeding_prevalence == 0.05
    assert ModelConfig().fh.seeding_prevalence == 1 / 250
