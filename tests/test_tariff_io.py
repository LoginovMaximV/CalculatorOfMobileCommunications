import json
from pathlib import Path

import pytest

from tariff_calc.models import Tariff
from tariff_calc.tariff_io import (
    find_tariff_by_name,
    load_tariffs_from_path,
    save_tariffs_to_path,
    tariff_from_dict,
    tariff_to_dict,
    tariffs_from_json_list,
)


def test_tariff_roundtrip_dict() -> None:
    t = Tariff(
        name="X",
        base_price_rub=1.0,
        included_minutes=2,
        included_gb=3.5,
        included_sms=4,
        price_per_minute_over_rub=5.0,
        roaming_monthly_rub=6.0,
    )
    d = tariff_to_dict(t)
    t2 = tariff_from_dict(d)
    assert t == t2


def test_find_tariff_by_name_case_insensitive() -> None:
    a = Tariff("Abc", 1.0, 1, 1.0, 1)
    b = Tariff("Other", 2.0, 2, 2.0, 2)
    assert find_tariff_by_name([a, b], "abc") == a


def _tariff_dict(name: str, base: float) -> dict:
    return {
        "name": name,
        "base_price_rub": base,
        "included_minutes": 0,
        "included_gb": 0.0,
        "included_sms": 0,
        "price_per_minute_over_rub": 0.0,
        "price_per_gb_over_rub": 0.0,
        "price_per_sms_over_rub": 0.0,
        "roaming_monthly_rub": 0.0,
        "music_monthly_rub": 0.0,
        "cinema_monthly_rub": 0.0,
        "antivirus_monthly_rub": 0.0,
    }


def test_tariffs_from_json_duplicate_name_keeps_first_order() -> None:
    raw = [
        _tariff_dict("A", 1),
        _tariff_dict("B", 2),
        _tariff_dict("A", 99),
    ]
    lst = tariffs_from_json_list(raw)
    assert [t.name for t in lst] == ["A", "B"]
    assert lst[0].base_price_rub == 99.0


def test_load_save_file(tmp_path: Path) -> None:
    t = Tariff("F", 10.0, 100, 10.0, 0, price_per_gb_over_rub=50.0)
    p = tmp_path / "t.json"
    save_tariffs_to_path(p, [t])
    loaded = load_tariffs_from_path(p)
    assert len(loaded) == 1
    assert loaded[0] == t


def test_load_wrapped_in_tariffs_key(tmp_path: Path) -> None:
    p = tmp_path / "w.json"
    p.write_text(
        json.dumps(
            {"tariffs": [_tariff_dict("W", 1)]},
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    assert load_tariffs_from_path(p)[0].name == "W"
