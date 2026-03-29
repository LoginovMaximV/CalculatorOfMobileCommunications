from dataclasses import FrozenInstanceError

import pytest

from tariff_calc.models import ExtraOptions, Tariff, Usage


def test_usage_defaults() -> None:
    u = Usage()
    assert u.minutes == 0
    assert u.gb == 0.0
    assert u.sms == 0
    assert u.options == ExtraOptions()


def test_tariff_frozen() -> None:
    t = Tariff(name="A", base_price_rub=1.0, included_minutes=0, included_gb=0.0, included_sms=0)
    with pytest.raises(FrozenInstanceError):
        t.base_price_rub = 2.0  # type: ignore[misc]
