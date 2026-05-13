"""Configuration objects for the FH microsimulation.

Defaults follow the thesis/notebook where values were explicit. Economic values that
were only supplied through notebook widgets default to zero and are documented as
placeholders rather than inferred.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields, is_dataclass
from pathlib import Path
from typing import Any


@dataclass
class PopulationConfig:
    initial_population_per_age: int = 6
    initial_age_min: int = 0
    initial_age_max: int = 44
    simulation_start_year: int = 0
    burn_in_years: int = 200
    total_simulation_years: int = 230
    max_age: int = 115
    sex_ratio_female: float = 0.5
    random_seed: int = 42


@dataclass
class FertilityConfig:
    female_fertile_age_min: int = 16
    female_fertile_age_max: int = 45
    male_fertile_age_min: int = 16
    male_fertile_age_max: int = 70
    permitted_age_difference_min: int = -10
    permitted_age_difference_max: int = 10
    childlessness: float = 0.18
    fertility_scale_n: float = 1.648
    total_period_fertility_rate: float = 1.73
    stabilised_total_period_fertility_rate: float = 2.176
    stabilised_tpfr_after_year: int = 175
    birth_gaussian_amplitude: float = 0.6971
    birth_gaussian_k: float = 0.0116
    birth_gaussian_c: float = 29.9187


@dataclass
class MortalityConfig:
    general_k: float = 0.0045
    general_c: float = 80.0
    fh_k: float = 0.0005
    fh_c: float = 50.0


@dataclass
class FHConfig:
    seeding_prevalence: float = 1 / 250
    one_heterozygous_parent_hefh_probability: float = 0.5
    two_heterozygous_parent_hofh_probability: float = 0.25
    two_heterozygous_parent_hefh_probability: float = 0.5


@dataclass
class ScreeningConfig:
    screening_start_year: int = 200
    screening_duration_years: int = 30
    index_case_participation_rate: float = 1.0
    relative_participation_rate: float = 1.0
    cascade_degree: int = 3
    sensitivity: float = 1.0
    specificity: float = 1.0
    universal_child_age_min: int = 1
    universal_child_age_max: int = 2
    famcat2_age_min: int = 18
    famcat2_age_max: int = 39


@dataclass
class EconomicsConfig:
    screening_test_cost: float = 0.0
    genetic_test_cost: float = 0.0
    false_positive_followup_cost: float = 0.0
    lifetime_treatment_cost_by_age: dict[str, float] = field(
        default_factory=lambda: {
            "0-19": 0.0,
            "20-34": 0.0,
            "35-44": 0.0,
            "45-54": 0.0,
            "55-64": 0.0,
            "65-74": 0.0,
            "75-200": 0.0,
        }
    )
    lifetime_qaly_gain_by_age: dict[str, float] = field(
        default_factory=lambda: {
            "0-19": 0.0,
            "20-34": 0.0,
            "35-44": 0.0,
            "45-54": 0.0,
            "55-64": 0.0,
            "65-74": 0.0,
            "75-200": 0.0,
        }
    )
    annual_discount_rate: float = 0.035


@dataclass
class ModelConfig:
    population: PopulationConfig = field(default_factory=PopulationConfig)
    fertility: FertilityConfig = field(default_factory=FertilityConfig)
    mortality: MortalityConfig = field(default_factory=MortalityConfig)
    fh: FHConfig = field(default_factory=FHConfig)
    screening: ScreeningConfig = field(default_factory=ScreeningConfig)
    economics: EconomicsConfig = field(default_factory=EconomicsConfig)

    @classmethod
    def from_file(cls, path: str | Path) -> "ModelConfig":
        path = Path(path)
        text = path.read_text()
        if path.suffix.lower() in {".yaml", ".yml"}:
            try:
                import yaml
            except ImportError as exc:  # pragma: no cover - exercised only without PyYAML
                raise RuntimeError("Install PyYAML or use JSON configuration files.") from exc
            data = yaml.safe_load(text) or {}
        else:
            import json

            data = json.loads(text)
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ModelConfig":
        return _merge_dataclass(cls(), data)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _merge_dataclass(instance: Any, updates: dict[str, Any]) -> Any:
    for item in fields(instance):
        if item.name not in updates:
            continue
        current = getattr(instance, item.name)
        value = updates[item.name]
        if is_dataclass(current) and isinstance(value, dict):
            setattr(instance, item.name, _merge_dataclass(current, value))
        else:
            setattr(instance, item.name, value)
    return instance
