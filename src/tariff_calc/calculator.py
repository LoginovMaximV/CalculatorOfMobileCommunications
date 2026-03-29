from __future__ import annotations

from dataclasses import dataclass

from tariff_calc.models import ExtraOptions, Tariff, TariffRow, Usage


def _overage(used: float, included: float) -> float:
    if included < 0:
        included = 0.0
    diff = used - included
    return diff if diff > 0 else 0.0


@dataclass(frozen=True)
class OptionsBreakdown:
    roaming_rub: float
    music_rub: float
    cinema_rub: float
    antivirus_rub: float

    def total(self) -> float:
        return self.roaming_rub + self.music_rub + self.cinema_rub + self.antivirus_rub


@dataclass(frozen=True)
class CalculationResult:
    """Итог расчёта по одному тарифу за месяц."""

    total_rub: float
    base_rub: float
    overage_minutes_units: float
    overage_gb_units: float
    overage_sms_units: float
    overage_minutes_rub: float
    overage_gb_rub: float
    overage_sms_rub: float
    options: OptionsBreakdown


def _options_cost(tariff: Tariff, options: ExtraOptions) -> OptionsBreakdown:
    return OptionsBreakdown(
        roaming_rub=tariff.roaming_monthly_rub if options.roaming else 0.0,
        music_rub=tariff.music_monthly_rub if options.music else 0.0,
        cinema_rub=tariff.cinema_monthly_rub if options.cinema else 0.0,
        antivirus_rub=tariff.antivirus_monthly_rub if options.antivirus else 0.0,
    )


def monthly_cost(tariff: Tariff, usage: Usage) -> CalculationResult:
    """Полная стоимость месяца по тарифу и потреблению."""
    om = _overage(float(usage.minutes), float(tariff.included_minutes))
    og = _overage(usage.gb, tariff.included_gb)
    osms = _overage(float(usage.sms), float(tariff.included_sms))

    over_m_rub = om * tariff.price_per_minute_over_rub
    over_g_rub = og * tariff.price_per_gb_over_rub
    over_s_rub = osms * tariff.price_per_sms_over_rub

    opts = _options_cost(tariff, usage.options)
    base = float(tariff.base_price_rub)
    total = base + over_m_rub + over_g_rub + over_s_rub + opts.total()

    return CalculationResult(
        total_rub=total,
        base_rub=base,
        overage_minutes_units=om,
        overage_gb_units=og,
        overage_sms_units=osms,
        overage_minutes_rub=over_m_rub,
        overage_gb_rub=over_g_rub,
        overage_sms_rub=over_s_rub,
        options=opts,
    )


def compare_tariffs(
    current: Tariff,
    usage: Usage,
    others: list[Tariff],
) -> list[TariffRow]:
    """Таблица сравнения: текущий + список, с колонкой «выгода» к текущему."""
    cur = monthly_cost(current, usage).total_rub
    rows: list[TariffRow] = []
    all_tariffs = [current, *[t for t in others if t.name != current.name]]

    seen: set[str] = set()
    for t in all_tariffs:
        if t.name in seen:
            continue
        seen.add(t.name)
        price = monthly_cost(t, usage).total_rub
        rows.append(
            TariffRow(
                name=t.name,
                monthly_price_rub=price,
                benefit_vs_current_rub=cur - price,
                is_current=t.name == current.name,
            )
        )
    rows.sort(key=lambda r: r.monthly_price_rub)
    return rows


def recommend_optimal(usage: Usage, tariffs: list[Tariff]) -> Tariff | None:
    """Тариф с минимальной итоговой стоимостью при заданном потреблении."""
    if not tariffs:
        return None
    best = min(tariffs, key=lambda t: monthly_cost(t, usage).total_rub)
    return best


def annual_savings_rub(current_monthly: float, alternative_monthly: float) -> float:
    """Годовая экономия при смене тарифа (руб.)."""
    return (current_monthly - alternative_monthly) * 12.0
