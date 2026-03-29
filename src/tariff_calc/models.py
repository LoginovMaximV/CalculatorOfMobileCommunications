from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ExtraOptions:
    """Дополнительные опции абонента."""

    roaming: bool = False
    music: bool = False
    cinema: bool = False
    antivirus: bool = False


@dataclass(frozen=True)
class Tariff:
    """Тарифный план оператора."""

    name: str
    base_price_rub: float
    included_minutes: int
    included_gb: float
    included_sms: int
    price_per_minute_over_rub: float = 0.0
    price_per_gb_over_rub: float = 0.0
    price_per_sms_over_rub: float = 0.0
    roaming_monthly_rub: float = 0.0
    music_monthly_rub: float = 0.0
    cinema_monthly_rub: float = 0.0
    antivirus_monthly_rub: float = 0.0


@dataclass(frozen=True)
class Usage:
    """Фактическое потребление за месяц."""

    minutes: int = 0
    gb: float = 0.0
    sms: int = 0
    options: ExtraOptions = field(default_factory=ExtraOptions)


@dataclass(frozen=True)
class TariffRow:
    """Строка сравнения тарифов для таблицы."""

    name: str
    monthly_price_rub: float
    benefit_vs_current_rub: float
    is_current: bool = False
