"""
Текстовый отчёт для окна «Тесты и мутанты»: эталон vs мутанты, как в tests/test_mutants.py.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from tariff_calc import mutants
from tariff_calc.calculator import _options_cost, annual_savings_rub, monthly_cost, recommend_optimal
from tariff_calc.models import ExtraOptions, Tariff, Usage


def build_demo_report() -> str:
    """Формирует многострочный отчёт для отображения в GUI."""
    lines: list[str] = []

    lines.append("МОДУЛЬНОЕ ТЕСТИРОВАНИЕ")
    lines.append("─" * 56)
    lines.append(
        "Проект разбит на модули (models, calculator, sample_tariffs, mutants). "
        "Проверки в каталоге tests/ запускаются pytest:  python -m pytest"
    )
    lines.append("")
    lines.append("Файлы тестов:")
    lines.append("  • test_calculator.py — логика расчёта, сравнение, рекомендации")
    lines.append("  • test_models.py — модели данных")
    lines.append("  • test_mutants.py — эталон отличается от намеренно «сломанных» функций")
    lines.append("  • test_sample_tariffs.py — справочник тарифов")
    lines.append("")
    lines.append("Мутационное тестирование: вручную — mutants.py + test_mutants.py; "
                 "автоматически — mutmut по setup.cfg (мутации в calculator.py).")
    lines.append("")
    lines.append("СРАВНЕНИЕ: ЭТАЛОН (calculator) vs МУТАНТЫ (mutants)")
    lines.append("=" * 56)

    simple = Tariff(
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
    u_light = Usage(minutes=50, gb=5.0, sms=10, options=ExtraOptions())

    g1 = monthly_cost(simple, u_light).total_rub
    b1 = mutants.monthly_cost_mutant_no_base(simple, u_light).total_rub
    lines.append("")
    lines.append("1) Мутант «без базовой абонплаты» (monthly_cost_mutant_no_base)")
    lines.append(f"   Эталон итого, ₽:     {g1:.2f}")
    lines.append(f"   Мутант итого, ₽:     {b1:.2f}")
    lines.append(f"   Отличаются:          {'ДА — мутант обнаружен' if g1 != b1 else 'НЕТ'}")

    u_under = Usage(minutes=30, gb=0.0, sms=0)
    og = monthly_cost(simple, u_under).overage_minutes_units
    mb = mutants.monthly_cost_mutant_overage_always_positive(simple, u_under).overage_minutes_units
    lines.append("")
    lines.append("2) Мутант «перерасход минут без отсечения снизу»")
    lines.append(f"   Эталон лишних минут:   {og}")
    lines.append(f"   Мутант лишних минут:   {mb}")
    lines.append(f"   Отличаются:            {'ДА — мутант обнаружен' if og != mb else 'НЕТ'}")

    a = annual_savings_rub(1000.0, 800.0)
    am = mutants.annual_savings_mutant_month_only(1000.0, 800.0)
    lines.append("")
    lines.append("3) Мутант «экономия за месяц вместо ×12»")
    lines.append(f"   Эталон годовая, ₽:     {a:.2f}")
    lines.append(f"   Мутант «год», ₽:       {am:.2f}")
    lines.append(f"   Отличаются:            {'ДА — мутант обнаружен' if a != am else 'НЕТ'}")

    t1 = Tariff("A", 900.0, 10, 1.0, 0)
    t2 = Tariff("B", 100.0, 1000, 100.0, 1000)
    u_r = Usage(minutes=50, gb=5.0, sms=0)
    best = recommend_optimal(u_r, [t1, t2])
    bad = mutants.recommend_optimal_mutant_first(u_r, [t1, t2])
    lines.append("")
    lines.append("4) Мутант «всегда первый тариф в списке»")
    lines.append(f"   Эталон рекомендация:   {best.name if best else '—'}")
    lines.append(f"   Мутант рекомендация:   {bad.name if bad else '—'}")
    lines.append(f"   Отличаются:            {'ДА — мутант обнаружен' if best and bad and best.name != bad.name else 'НЕТ'}")

    t_roam = Tariff(
        "T",
        0.0,
        9999,
        999.0,
        9999,
        roaming_monthly_rub=300.0,
    )
    u_off = Usage(options=ExtraOptions(roaming=False))
    c_off = _options_cost(t_roam, u_off.options).roaming_rub
    m_off = mutants.options_breakdown_mutant_roaming_inverted(t_roam, u_off.options).roaming_rub
    lines.append("")
    lines.append("5) Мутант «роуминг включён/выключен наоборот»")
    lines.append(f"   Эталон роуминг, ₽ (выкл): {c_off:.2f}")
    lines.append(f"   Мутант роуминг, ₽:       {m_off:.2f}")
    lines.append(f"   Отличаются:              {'ДА — мутант обнаружен' if c_off != m_off else 'НЕТ'}")

    lines.append("")
    lines.append("Итог: юнит-тесты проверяют эталон; test_mutants.py проверяет, что мутанты дают другой")
    lines.append("результат — так демонстрируется, что тесты способны «поймать» ошибки в логике.")

    return "\n".join(lines)


def open_demo_window(parent: tk.Misc) -> None:
    """Отдельное окно с отчётом (tkinter)."""
    win = tk.Toplevel(parent)
    win.title("Модульные тесты и демонстрация мутантов")
    win.minsize(640, 480)
    win.configure(bg="#f0f4f8")

    fr = ttk.Frame(win, padding=10)
    fr.pack(fill=tk.BOTH, expand=True)

    ttk.Label(fr, text="Наглядное сравнение эталона и функций-мутантов", font=("Segoe UI", 11, "bold")).pack(
        anchor="w"
    )

    text_row = ttk.Frame(fr)
    text_row.pack(fill=tk.BOTH, expand=True, pady=(6, 0))

    txt = tk.Text(text_row, wrap="word", font=("Consolas", 9), height=28, width=88, bg="#ffffff")
    sb = ttk.Scrollbar(text_row, command=txt.yview)
    txt.configure(yscrollcommand=sb.set)
    txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    sb.pack(side=tk.RIGHT, fill=tk.Y)
    txt.insert("1.0", build_demo_report())
    txt.configure(state="disabled")

    ttk.Button(fr, text="Закрыть", command=win.destroy).pack(pady=(8, 0))
