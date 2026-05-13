"""Validation summaries for FH prevalence and family tracing."""

from __future__ import annotations

import pandas as pd

from fh_screener.family import relatives_by_degree
from fh_screener.population import get_alive_population


def fh_prevalence(population: pd.DataFrame, year: int | None = None) -> float:
    df = get_alive_population(population, year) if year is not None else population
    if df.empty:
        return 0.0
    return float((df["fh_status"] > 0).mean())


def relative_fh_prevalence(population: pd.DataFrame, max_degree: int = 3, year: int | None = None) -> dict[int, float]:
    base = get_alive_population(population, year) if year is not None else population
    fh_cases = base.loc[base["fh_status"] > 0, "personal_id"].astype(int).tolist()
    numerator = {degree: 0 for degree in range(1, max_degree + 1)}
    denominator = {degree: 0 for degree in range(1, max_degree + 1)}
    for person_id in fh_cases:
        grouped = relatives_by_degree(population, person_id, max_degree=max_degree, year=year, include_dead=year is None)
        for degree, ids in grouped.items():
            if not ids:
                continue
            relatives = population.loc[population["personal_id"].isin(ids)]
            numerator[degree] += int((relatives["fh_status"] > 0).sum())
            denominator[degree] += int(len(relatives))
    return {
        degree: (numerator[degree] / denominator[degree] if denominator[degree] else 0.0)
        for degree in range(1, max_degree + 1)
    }


def validation_report(population: pd.DataFrame, year: int | None = None) -> str:
    lines = ["# Validation report", ""]
    if year is not None:
        lines.append(f"Population filtered to people alive in year {year}.")
        lines.append("")
    lines.append(f"Overall FH prevalence: {fh_prevalence(population, year):.4f}")
    rel = relative_fh_prevalence(population, max_degree=3, year=year)
    lines.append("")
    lines.append("| Relative degree | Observed FH prevalence | Thesis expectation |")
    lines.append("|---:|---:|---:|")
    expectations = {1: 0.50, 2: 0.25, 3: 0.125}
    for degree, value in rel.items():
        lines.append(f"| {degree} | {value:.4f} | {expectations[degree]:.3f} |")
    lines.append("")
    lines.append("Values vary stochastically and depend on the simulated family structure.")
    return "\n".join(lines)
