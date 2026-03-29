"""
Намеренно «сломанные» варианты логики (мутанты) для мутационного тестирования.

Юнит-тесты должны отличать корректную реализацию в calculator.py от этих функций.
Инструмент mutmut дополнительно проверяет, что мутации в исходном коде «убиваются» тестами.
"""

from __future__ import annotations

from tariff_calc.calculator import CalculationResult, OptionsBreakdown
from tariff_calc.models import ExtraOptions, Tariff, Usage


def _overage_mutant_wrong_non_negative(used: float, included: float) -> float:
    """Мутант: перерасход считается как used - included без отсечения снизу."""
    return used - included


def monthly_cost_mutant_no_base(tariff: Tariff, usage: Usage) -> CalculationResult:
    """Мутант: забыта базовая абонплата."""
    from tariff_calc.calculator import _options_cost  # noqa: PLC0415
    from tariff_calc.calculator import _overage as over  # noqa: PLC0415

    om = over(float(usage.minutes), float(tariff.included_minutes))
    og = over(usage.gb, tariff.included_gb)
    osms = over(float(usage.sms), float(tariff.included_sms))
    over_m_rub = om * tariff.price_per_minute_over_rub
    over_g_rub = og * tariff.price_per_gb_over_rub
    over_s_rub = osms * tariff.price_per_sms_over_rub
    opts = _options_cost(tariff, usage.options)
    total = over_m_rub + over_g_rub + over_s_rub + opts.total()
    return CalculationResult(
        total_rub=total,
        base_rub=0.0,
        overage_minutes_units=om,
        overage_gb_units=og,
        overage_sms_units=osms,
        overage_minutes_rub=over_m_rub,
        overage_gb_rub=over_g_rub,
        overage_sms_rub=over_s_rub,
        options=opts,
    )


def monthly_cost_mutant_overage_always_positive(tariff: Tariff, usage: Usage) -> CalculationResult:
    """Мутант: перерасход по минутам считается через неправильную функцию."""
    om = _overage_mutant_wrong_non_negative(float(usage.minutes), float(tariff.included_minutes))
    from tariff_calc.calculator import _options_cost, _overage as over  # noqa: PLC0415

    og = over(usage.gb, tariff.included_gb)
    osms = over(float(usage.sms), float(tariff.included_sms))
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


def annual_savings_mutant_month_only(current_monthly: float, alternative_monthly: float) -> float:
    """Мутант: экономия за месяц вместо года (забыто *12)."""
    return current_monthly - alternative_monthly


def recommend_optimal_mutant_first(usage: Usage, tariffs: list[Tariff]):
    """Мутант: всегда возвращает первый тариф из списка."""
    return tariffs[0] if tariffs else None


def options_breakdown_mutant_roaming_inverted(tariff: Tariff, options: ExtraOptions) -> OptionsBreakdown:
    """Мутант: роуминг платный, когда выключен, и наоборот."""
    return OptionsBreakdown(
        roaming_rub=tariff.roaming_monthly_rub if not options.roaming else 0.0,
        music_rub=tariff.music_monthly_rub if options.music else 0.0,
        cinema_rub=tariff.cinema_monthly_rub if options.cinema else 0.0,
        antivirus_rub=tariff.antivirus_monthly_rub if options.antivirus else 0.0,
    )
