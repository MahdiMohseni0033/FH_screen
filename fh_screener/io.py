"""File input/output helpers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from fh_screener.schemas import normalise_population_frame


def save_population(population: pd.DataFrame, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    population.to_csv(path, index=False)


def load_population(path: str | Path) -> pd.DataFrame:
    return normalise_population_frame(pd.read_csv(path))


def save_results(results: pd.DataFrame, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(path, index=False)
