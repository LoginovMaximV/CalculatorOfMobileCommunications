import pytest

from tariff_calc.models import ExtraOptions, Tariff, Usage


@pytest.fixture
def simple_tariff() -> Tariff:
    return Tariff(
        name="Тест",
        base_price_rub=500.0,
        included_minutes=100,
        included_gb=10.0,
        included_sms=20,
        price_per_minute_over_rub=2.0,
        price_per_gb_over_rub=100.0,
        price_per_sms_over_rub=1.5,
        roaming_monthly_rub=200.0,
        music_monthly_rub=100.0,
        cinema_monthly_rub=200.0,
        antivirus_monthly_rub=50.0,
    )


@pytest.fixture
def usage_light() -> Usage:
    return Usage(
        minutes=50,
        gb=5.0,
        sms=10,
        options=ExtraOptions(),
    )


@pytest.fixture
def usage_with_over() -> Usage:
    return Usage(
        minutes=150,
        gb=15.0,
        sms=30,
        options=ExtraOptions(roaming=True, music=True),
    )
