"""
Проверка, что «мутантные» реализации отличаются от эталонной — основа для мутационного тестирования.
"""

import pytest

from tariff_calc.calculator import monthly_cost, recommend_optimal
from tariff_calc.models import ExtraOptions, Tariff, Usage
from tariff_calc import mutants


def test_mutant_no_base_differs(simple_tariff: Tariff, usage_light: Usage) -> None:
    good = monthly_cost(simple_tariff, usage_light).total_rub
    bad = mutants.monthly_cost_mutant_no_base(simple_tariff, usage_light).total_rub
    assert good != bad
    assert good == pytest.approx(500.0)
    assert bad == pytest.approx(0.0)


def test_mutant_overage_minutes_differs_when_under_limit(simple_tariff: Tariff) -> None:
    u = Usage(minutes=30, gb=0.0, sms=0)
    good = monthly_cost(simple_tariff, u).overage_minutes_units
    bad = mutants.monthly_cost_mutant_overage_always_positive(simple_tariff, u).overage_minutes_units
    assert good == 0.0
    assert bad < 0.0


def test_mutant_annual_savings() -> None:
    from tariff_calc.calculator import annual_savings_rub

    a = annual_savings_rub(1000.0, 800.0)
    b = mutants.annual_savings_mutant_month_only(1000.0, 800.0)
    assert a == pytest.approx(2400.0)
    assert b == pytest.approx(200.0)
    assert a != b


def test_mutant_recommend_first_not_always_optimal() -> None:
    t1 = Tariff("A", 900.0, 10, 1.0, 0)
    t2 = Tariff("B", 100.0, 1000, 100.0, 1000)
    u = Usage(minutes=50, gb=5.0, sms=0)
    good = recommend_optimal(u, [t1, t2])
    bad = mutants.recommend_optimal_mutant_first(u, [t1, t2])
    assert good is not None and good.name == "B"
    assert bad is not None and bad.name == "A"
    assert good.name != bad.name


def test_mutant_roaming_inverted() -> None:
    t = Tariff(
        name="T",
        base_price_rub=0.0,
        included_minutes=9999,
        included_gb=999.0,
        included_sms=9999,
        roaming_monthly_rub=300.0,
    )
    u_off = Usage(options=ExtraOptions(roaming=False))
    u_on = Usage(options=ExtraOptions(roaming=True))
    from tariff_calc.calculator import _options_cost

    c_off = _options_cost(t, u_off.options).roaming_rub
    c_on = _options_cost(t, u_on.options).roaming_rub
    m_off = mutants.options_breakdown_mutant_roaming_inverted(t, u_off.options).roaming_rub
    m_on = mutants.options_breakdown_mutant_roaming_inverted(t, u_on.options).roaming_rub
    assert c_off == 0.0 and c_on == 300.0
    assert m_off == 300.0 and m_on == 0.0
    assert (c_off, c_on) != (m_off, m_on)
