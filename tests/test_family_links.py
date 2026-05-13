from fh_screener.family import children, first_degree_relatives, parents, relatives_by_degree, relatives_up_to_degree, siblings, spouses


def test_basic_family_relationships(toy_family):
    assert parents(toy_family, 6) == {3, 5}
    assert children(toy_family, 3) == {6, 7}
    assert siblings(toy_family, 6) == {7}
    assert spouses(toy_family, 3) == {5}
    assert first_degree_relatives(toy_family, 6) == {3, 5, 7, 8}


def test_relative_degrees_are_unique_and_exclude_unrelated(toy_family):
    grouped = relatives_by_degree(toy_family, 6, max_degree=3)
    assert grouped[1] == {3, 5, 7, 8}
    assert 1 in grouped[2]
    assert 2 in grouped[2]
    assert 9 in grouped[3]
    all_relatives = relatives_up_to_degree(toy_family, 6, 3)
    assert 99 not in all_relatives
    assert len(all_relatives) == len(set(all_relatives))


def test_alive_filter(toy_family):
    assert 1 in parents(toy_family, 3, year=2020, include_dead=False)
    assert 1 not in parents(toy_family, 3, year=2035, include_dead=False)
