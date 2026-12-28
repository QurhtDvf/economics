"""Cohort-component population projection primitives.

Rates are annual proportions. Inputs use nested mappings:
{sex: {age: value}}. No Japan observations are embedded; callers supply
documented source data.
"""
from __future__ import annotations
from collections.abc import Mapping
from typing import Dict


def project_population(
    population: Mapping[str, Mapping[int, float]],
    mortality: Mapping[str, Mapping[int, float]],
    net_migration: Mapping[str, Mapping[int, float]],
    fertility: Mapping[int, float],
    *,
    min_age: int = 0,
    max_age: int = 100,
) -> Dict[str, Dict[int, float]]:
    """Project one annual step; terminal-age survivors remain in max_age.

    Births are split equally between sexes as a transparent placeholder.
    Replace this with the observed sex ratio at birth when data ingestion
    is implemented. Net migration is an absolute number, not a rate.
    """
    if min_age < 0 or max_age < min_age:
        raise ValueError("Invalid age bounds")
    result: Dict[str, Dict[int, float]] = {}
    for sex, cohorts in population.items():
        projected = {age: 0.0 for age in range(min_age, max_age + 1)}
        for age in range(min_age, max_age + 1):
            current = float(cohorts.get(age, 0.0))
            death_rate = float(mortality.get(sex, {}).get(age, 0.0))
            if not 0.0 <= death_rate <= 1.0:
                raise ValueError(f"Mortality rate outside [0, 1]: {sex}, age {age}")
            survivors = current * (1.0 - death_rate)
            migration = float(net_migration.get(sex, {}).get(age, 0.0))
            next_age = min(age + 1, max_age)
            projected[next_age] += survivors + migration
        result[sex] = projected

    female = population.get("female", {})
    births = sum(float(female.get(age, 0.0)) * float(rate)
                 for age, rate in fertility.items())
    if births < 0:
        raise ValueError("Births cannot be negative")
    if "female" in result:
        result["female"][min_age] += births * 0.5
    if "male" in result:
        result["male"][min_age] += births * 0.5
    return result
