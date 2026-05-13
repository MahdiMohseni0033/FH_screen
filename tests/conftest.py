import pandas as pd
import pytest

from fh_screener.schemas import population_frame


@pytest.fixture
def toy_family() -> pd.DataFrame:
    records = [
        # grandparents
        dict(family_id=1, birth_year=1940, birth_order=1, personal_id=1, couple_id=10, parental_couple_id=-1, fh_status=1, death_year=2030, sex="F", mother_id=None, father_id=None),
        dict(family_id=2, birth_year=1938, birth_order=1, personal_id=2, couple_id=10, parental_couple_id=-2, fh_status=0, death_year=2030, sex="M", mother_id=None, father_id=None),
        # children of grandparents: parent and aunt
        dict(family_id=1, birth_year=1965, birth_order=1, personal_id=3, couple_id=20, parental_couple_id=10, fh_status=1, death_year=2040, sex="F", mother_id=1, father_id=2),
        dict(family_id=1, birth_year=1968, birth_order=2, personal_id=4, couple_id=30, parental_couple_id=10, fh_status=0, death_year=2040, sex="F", mother_id=1, father_id=2),
        # spouse
        dict(family_id=5, birth_year=1964, birth_order=1, personal_id=5, couple_id=20, parental_couple_id=-5, fh_status=0, death_year=2040, sex="M", mother_id=None, father_id=None),
        # index and sibling
        dict(family_id=1, birth_year=1990, birth_order=1, personal_id=6, couple_id=40, parental_couple_id=20, fh_status=1, death_year=2070, sex="F", mother_id=3, father_id=5),
        dict(family_id=1, birth_year=1992, birth_order=2, personal_id=7, couple_id=50, parental_couple_id=20, fh_status=0, death_year=2070, sex="M", mother_id=3, father_id=5),
        # child
        dict(family_id=1, birth_year=2020, birth_order=1, personal_id=8, couple_id=60, parental_couple_id=40, fh_status=1, death_year=2090, sex="M", mother_id=6, father_id=None),
        # cousin
        dict(family_id=1, birth_year=1995, birth_order=1, personal_id=9, couple_id=70, parental_couple_id=30, fh_status=0, death_year=2075, sex="F", mother_id=4, father_id=None),
        # unrelated
        dict(family_id=99, birth_year=1990, birth_order=1, personal_id=99, couple_id=99, parental_couple_id=-99, fh_status=0, death_year=2070, sex="M", mother_id=None, father_id=None),
    ]
    return population_frame(records)
