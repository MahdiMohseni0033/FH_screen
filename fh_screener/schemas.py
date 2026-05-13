"""Individual-level schema used across the package."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

FH_NONE = 0
FH_HETEROZYGOUS = 1
FH_HOMOZYGOUS = 2

INDIVIDUAL_COLUMNS = [
    "family_id",
    "birth_year",
    "birth_order",
    "personal_id",
    "couple_id",
    "parental_couple_id",
    "fh_status",
    "death_year",
    "sex",
    "mother_id",
    "father_id",
]


@dataclass(frozen=True)
class Individual:
    family_id: int
    birth_year: int
    birth_order: int
    personal_id: int
    couple_id: int
    parental_couple_id: int
    fh_status: int
    death_year: int
    sex: str
    mother_id: int | None = None
    father_id: int | None = None

    def as_dict(self) -> dict[str, object]:
        return {
            "family_id": self.family_id,
            "birth_year": self.birth_year,
            "birth_order": self.birth_order,
            "personal_id": self.personal_id,
            "couple_id": self.couple_id,
            "parental_couple_id": self.parental_couple_id,
            "fh_status": self.fh_status,
            "death_year": self.death_year,
            "sex": self.sex,
            "mother_id": self.mother_id,
            "father_id": self.father_id,
        }


def population_frame(records: list[Individual] | list[dict[str, object]]) -> pd.DataFrame:
    data = [record.as_dict() if isinstance(record, Individual) else record for record in records]
    df = pd.DataFrame(data, columns=INDIVIDUAL_COLUMNS)
    return normalise_population_frame(df)


def normalise_population_frame(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for column in INDIVIDUAL_COLUMNS:
        if column not in df.columns:
            df[column] = pd.NA
    for column in [
        "family_id",
        "birth_year",
        "birth_order",
        "personal_id",
        "couple_id",
        "parental_couple_id",
        "fh_status",
        "death_year",
    ]:
        df[column] = df[column].astype("int64")
    for column in ["mother_id", "father_id"]:
        df[column] = df[column].astype("Int64")
    return df[INDIVIDUAL_COLUMNS]
