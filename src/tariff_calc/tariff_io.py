"""
Загрузка и сохранение списка тарифов в JSON.

Формат файла: массив объектов с полями, совпадающими с атрибутами Tariff (см. tariff_to_dict).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from tariff_calc.models import Tariff

TARIFF_REQUIRED = (
    "name",
    "base_price_rub",
    "included_minutes",
    "included_gb",
    "included_sms",
)

# Полный набор для экспорта в JSON
TARIFF_FIELDS = TARIFF_REQUIRED + (
    "price_per_minute_over_rub",
    "price_per_gb_over_rub",
    "price_per_sms_over_rub",
    "roaming_monthly_rub",
    "music_monthly_rub",
    "cinema_monthly_rub",
    "antivirus_monthly_rub",
)


def tariff_to_dict(t: Tariff) -> dict[str, Any]:
    return {
        "name": t.name,
        "base_price_rub": t.base_price_rub,
        "included_minutes": t.included_minutes,
        "included_gb": t.included_gb,
        "included_sms": t.included_sms,
        "price_per_minute_over_rub": t.price_per_minute_over_rub,
        "price_per_gb_over_rub": t.price_per_gb_over_rub,
        "price_per_sms_over_rub": t.price_per_sms_over_rub,
        "roaming_monthly_rub": t.roaming_monthly_rub,
        "music_monthly_rub": t.music_monthly_rub,
        "cinema_monthly_rub": t.cinema_monthly_rub,
        "antivirus_monthly_rub": t.antivirus_monthly_rub,
    }


def tariff_from_dict(d: dict[str, Any]) -> Tariff:
    missing = [k for k in TARIFF_REQUIRED if k not in d]
    if missing:
        raise ValueError(f"В записи тарифа не хватает полей: {', '.join(missing)}")
    name = str(d["name"]).strip()
    if not name:
        raise ValueError("Имя тарифа не может быть пустым")
    return Tariff(
        name=name,
        base_price_rub=float(d["base_price_rub"]),
        included_minutes=int(d["included_minutes"]),
        included_gb=float(d["included_gb"]),
        included_sms=int(d["included_sms"]),
        price_per_minute_over_rub=float(d.get("price_per_minute_over_rub", 0)),
        price_per_gb_over_rub=float(d.get("price_per_gb_over_rub", 0)),
        price_per_sms_over_rub=float(d.get("price_per_sms_over_rub", 0)),
        roaming_monthly_rub=float(d.get("roaming_monthly_rub", 0)),
        music_monthly_rub=float(d.get("music_monthly_rub", 0)),
        cinema_monthly_rub=float(d.get("cinema_monthly_rub", 0)),
        antivirus_monthly_rub=float(d.get("antivirus_monthly_rub", 0)),
    )


def tariffs_from_json_list(raw: list[dict[str, Any]]) -> list[Tariff]:
    """Порядок как в файле; при повторе имени обновляется запись, позиция первого вхождения сохраняется."""
    seen: dict[str, Tariff] = {}
    order: list[str] = []
    for item in raw:
        t = tariff_from_dict(item)
        if t.name not in seen:
            order.append(t.name)
        seen[t.name] = t
    return [seen[n] for n in order]


def load_tariffs_from_path(path: Path | str, *, encoding: str = "utf-8") -> list[Tariff]:
    p = Path(path)
    text = p.read_text(encoding=encoding)
    data = json.loads(text)
    if isinstance(data, dict) and "tariffs" in data:
        data = data["tariffs"]
    if not isinstance(data, list):
        raise ValueError("Ожидается JSON-массив тарифов или объект с ключом «tariffs»")
    return tariffs_from_json_list(data)


def save_tariffs_to_path(
    path: Path | str,
    tariffs: list[Tariff],
    *,
    encoding: str = "utf-8",
) -> None:
    p = Path(path)
    payload = [tariff_to_dict(t) for t in tariffs]
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding=encoding)


def find_tariff_by_name(tariffs: list[Tariff], name: str) -> Tariff | None:
    n = name.strip().lower()
    for t in tariffs:
        if t.name.strip().lower() == n:
            return t
    return None
