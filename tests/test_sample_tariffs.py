from tariff_calc.sample_tariffs import DEFAULT_TARIFF_LIST, find_tariff_by_name


def test_default_list_non_empty() -> None:
    assert len(DEFAULT_TARIFF_LIST) >= 2


def test_find_tariff_by_name() -> None:
    first = DEFAULT_TARIFF_LIST[0]
    assert find_tariff_by_name(first.name) == first
    assert find_tariff_by_name(first.name.upper()) == first
    assert find_tariff_by_name("нет такого тарифа") is None
