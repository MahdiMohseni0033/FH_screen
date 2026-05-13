"""Family relationship tracing over the individual-level population table."""

from __future__ import annotations

from collections import deque

import pandas as pd


def _row(population: pd.DataFrame, personal_id: int) -> pd.Series | None:
    matches = population.loc[population["personal_id"] == personal_id]
    if matches.empty:
        return None
    return matches.iloc[0]


def _filter_alive(population: pd.DataFrame, ids: set[int], year: int | None, include_dead: bool) -> set[int]:
    if include_dead or year is None or not ids:
        return ids
    alive = population.loc[
        population["personal_id"].isin(ids)
        & (population["birth_year"] <= year)
        & (population["death_year"] >= year),
        "personal_id",
    ]
    return set(alive.astype(int).tolist())


def parents(population: pd.DataFrame, personal_id: int, year: int | None = None, include_dead: bool = True) -> set[int]:
    person = _row(population, personal_id)
    if person is None:
        return set()
    ids = {
        int(value)
        for value in [person.get("mother_id"), person.get("father_id")]
        if pd.notna(value)
    }
    if not ids and int(person["parental_couple_id"]) >= 0:
        matches = population.loc[population["couple_id"] == int(person["parental_couple_id"]), "personal_id"]
        ids = set(matches.astype(int).tolist())
    ids.discard(personal_id)
    return _filter_alive(population, ids, year, include_dead)


def children(population: pd.DataFrame, personal_id: int, year: int | None = None, include_dead: bool = True) -> set[int]:
    person = _row(population, personal_id)
    if person is None:
        return set()
    mask = (population["mother_id"] == personal_id) | (population["father_id"] == personal_id)
    if int(person["couple_id"]) >= 0:
        mask = mask | (population["parental_couple_id"] == int(person["couple_id"]))
    ids = set(population.loc[mask, "personal_id"].astype(int).tolist())
    ids.discard(personal_id)
    return _filter_alive(population, ids, year, include_dead)


def siblings(population: pd.DataFrame, personal_id: int, year: int | None = None, include_dead: bool = True) -> set[int]:
    person = _row(population, personal_id)
    if person is None:
        return set()
    ids: set[int] = set()
    if int(person["parental_couple_id"]) >= 0:
        ids.update(
            population.loc[
                population["parental_couple_id"] == int(person["parental_couple_id"]),
                "personal_id",
            ]
            .astype(int)
            .tolist()
        )
    for parent_id in parents(population, personal_id):
        ids.update(children(population, parent_id))
    ids.discard(personal_id)
    return _filter_alive(population, ids, year, include_dead)


def spouses(population: pd.DataFrame, personal_id: int, year: int | None = None, include_dead: bool = True) -> set[int]:
    person = _row(population, personal_id)
    if person is None or int(person["couple_id"]) < 0:
        return set()
    ids = set(
        population.loc[population["couple_id"] == int(person["couple_id"]), "personal_id"]
        .astype(int)
        .tolist()
    )
    ids.discard(personal_id)
    return _filter_alive(population, ids, year, include_dead)


def first_degree_relatives(
    population: pd.DataFrame,
    personal_id: int,
    year: int | None = None,
    include_dead: bool = True,
) -> set[int]:
    ids = parents(population, personal_id) | children(population, personal_id) | siblings(population, personal_id)
    return _filter_alive(population, ids, year, include_dead)


def relatives_by_degree(
    population: pd.DataFrame,
    personal_id: int,
    max_degree: int = 3,
    year: int | None = None,
    include_dead: bool = True,
) -> dict[int, set[int]]:
    """Return blood relatives grouped by minimum degree.

    Siblings are treated as first-degree relatives, matching the thesis screening
    logic. Spouses are intentionally excluded from cascade testing.
    """

    seen = {personal_id}
    result = {degree: set() for degree in range(1, max_degree + 1)}
    queue: deque[tuple[int, int]] = deque([(personal_id, 0)])
    while queue:
        current, degree = queue.popleft()
        if degree >= max_degree:
            continue
        neighbours = (
            parents(population, current)
            | children(population, current)
            | siblings(population, current)
        )
        for relative_id in neighbours:
            if relative_id in seen:
                continue
            seen.add(relative_id)
            next_degree = degree + 1
            result[next_degree].add(relative_id)
            queue.append((relative_id, next_degree))
    for degree, ids in result.items():
        result[degree] = _filter_alive(population, ids, year, include_dead)
    return result


def relatives_up_to_degree(
    population: pd.DataFrame,
    personal_id: int,
    max_degree: int = 3,
    year: int | None = None,
    include_dead: bool = True,
) -> set[int]:
    grouped = relatives_by_degree(population, personal_id, max_degree, year, include_dead)
    ids: set[int] = set()
    for values in grouped.values():
        ids.update(values)
    ids.discard(personal_id)
    return ids
