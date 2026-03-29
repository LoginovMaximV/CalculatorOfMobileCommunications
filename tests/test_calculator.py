import pytest

from tariff_calc.calculator import (
    annual_savings_rub,
    compare_tariffs,
    monthly_cost,
    recommend_optimal,
)
from tariff_calc.models import ExtraOptions, Tariff, Usage


def test_monthly_cost_only_base(simple_tariff: Tariff, usage_light: Usage) -> None:
    r = monthly_cost(simple_tariff, usage_light)
    assert r.total_rub == pytest.approx(500.0)
    assert r.overage_minutes_units == 0.0
    assert r.overage_gb_units == 0.0
    assert r.overage_sms_units == 0.0


def test_monthly_cost_overage(simple_tariff: Tariff, usage_with_over: Usage) -> None:
    r = monthly_cost(simple_tariff, usage_with_over)
    assert r.overage_minutes_units == pytest.approx(50.0)
    assert r.overage_gb_units == pytest.approx(5.0)
    assert r.overage_sms_units == pytest.approx(10.0)
    expected_over = 50 * 2.0 + 5 * 100.0 + 10 * 1.5
    assert r.overage_minutes_rub + r.overage_gb_rub + r.overage_sms_rub == pytest.approx(expected_over)
    assert r.options.roaming_rub == 200.0
    assert r.options.music_rub == 100.0
    assert r.total_rub == pytest.approx(500.0 + expected_over + 200.0 + 100.0)


def test_compare_tariffs_order_and_benefit(simple_tariff: Tariff) -> None:
    cheap = Tariff(
        name="Дешевле",
        base_price_rub=100.0,
        included_minutes=1000,
        included_gb=100.0,
        included_sms=1000,
    )
    expensive = Tariff(
        name="Дороже",
        base_price_rub=2000.0,
        included_minutes=0,
        included_gb=0.0,
        included_sms=0,
        price_per_minute_over_rub=10.0,
        price_per_gb_over_rub=500.0,
        price_per_sms_over_rub=10.0,
    )
    u = Usage(minutes=10, gb=1.0, sms=5)
    rows = compare_tariffs(simple_tariff, u, [cheap, expensive])
    assert rows[0].name == "Дешевле"
    assert any(r.is_current for r in rows)
    cur_price = monthly_cost(simple_tariff, u).total_rub
    for r in rows:
        if r.name == simple_tariff.name:
            assert r.benefit_vs_current_rub == pytest.approx(0.0)
        else:
            assert r.benefit_vs_current_rub == pytest.approx(cur_price - r.monthly_price_rub)


def test_recommend_optimal(simple_tariff: Tariff) -> None:
    cheap = Tariff(
        name="Минимум",
        base_price_rub=50.0,
        included_minutes=500,
        included_gb=50.0,
        included_sms=500,
    )
    u = Usage(minutes=100, gb=10.0, sms=50)
    best = recommend_optimal(u, [simple_tariff, cheap])
    assert best is not None
    assert best.name == "Минимум"


def test_annual_savings() -> None:
    assert annual_savings_rub(1000.0, 800.0) == pytest.approx(2400.0)


def test_breakdown_totals(simple_tariff: Tariff) -> None:
    u = Usage(
        minutes=0,
        gb=0.0,
        sms=0,
        options=ExtraOptions(roaming=True, music=True, cinema=False, antivirus=True),
    )
    r = monthly_cost(simple_tariff, u)
    assert r.options.total() == pytest.approx(200.0 + 100.0 + 50.0)
    assert r.total_rub == pytest.approx(500.0 + 350.0)
