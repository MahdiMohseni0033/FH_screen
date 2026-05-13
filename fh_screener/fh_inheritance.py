"""Familial hypercholesterolaemia inheritance logic."""

from __future__ import annotations

import numpy as np

from fh_screener.config import FHConfig
from fh_screener.schemas import FH_HETEROZYGOUS, FH_HOMOZYGOUS, FH_NONE


def inherit_fh(parent1_status: int, parent2_status: int, config: FHConfig, rng: np.random.Generator) -> int:
    """Return a child's FH status from two parental FH statuses.

    The thesis explicitly describes heterozygous FH transmission. Homozygous FH is
    retained as a status, but mating involving homozygous FH is not separately
    parameterised in the thesis and is treated conservatively as at least one affected
    parent.
    """

    affected = [parent1_status > FH_NONE, parent2_status > FH_NONE]
    if not any(affected):
        return FH_NONE
    draw = float(rng.random())
    if parent1_status == FH_HETEROZYGOUS and parent2_status == FH_HETEROZYGOUS:
        if draw < config.two_heterozygous_parent_hofh_probability:
            return FH_HOMOZYGOUS
        if draw < (
            config.two_heterozygous_parent_hofh_probability
            + config.two_heterozygous_parent_hefh_probability
        ):
            return FH_HETEROZYGOUS
        return FH_NONE
    if draw < config.one_heterozygous_parent_hefh_probability:
        return FH_HETEROZYGOUS
    return FH_NONE


def seed_fh_status(prevalence: float, rng: np.random.Generator) -> int:
    return FH_HETEROZYGOUS if float(rng.random()) < prevalence else FH_NONE
