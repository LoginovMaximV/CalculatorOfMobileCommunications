"""Диалог ввода параметров своего тарифа."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from tariff_calc.models import Tariff

_DEFAULT = Tariff(
    name="Мой тариф",
    base_price_rub=500.0,
    included_minutes=300,
    included_gb=25.0,
    included_sms=50,
    price_per_minute_over_rub=2.0,
    price_per_gb_over_rub=90.0,
    price_per_sms_over_rub=3.0,
    roaming_monthly_rub=400.0,
    music_monthly_rub=169.0,
    cinema_monthly_rub=299.0,
    antivirus_monthly_rub=99.0,
)

_FIELDS: list[tuple[str, str]] = [
    ("Название", "name"),
    ("Абонплата, ₽/мес", "base_price_rub"),
    ("Минут в пакете", "included_minutes"),
    ("ГБ в пакете", "included_gb"),
    ("СМС в пакете", "included_sms"),
    ("₽/мин сверх пакета", "price_per_minute_over_rub"),
    ("₽/ГБ сверх пакета", "price_per_gb_over_rub"),
    ("₽/СМС сверх пакета", "price_per_sms_over_rub"),
    ("Роуминг, ₽/мес (если вкл.)", "roaming_monthly_rub"),
    ("Музыка, ₽/мес", "music_monthly_rub"),
    ("Кино, ₽/мес", "cinema_monthly_rub"),
    ("Антивирус, ₽/мес", "antivirus_monthly_rub"),
]


def _vars_from_tariff(t: Tariff) -> dict[str, tk.StringVar]:
    m: dict[str, tk.StringVar] = {}
    for _, attr in _FIELDS:
        val = getattr(t, attr)
        m[attr] = tk.StringVar(value=str(val))
    return m


def _parse_tariff(vars_map: dict[str, tk.StringVar]) -> Tariff | None:
    try:
        name = vars_map["name"].get().strip()
        if not name:
            messagebox.showwarning("Проверка", "Введите название тарифа.")
            return None
        return Tariff(
            name=name,
            base_price_rub=float(vars_map["base_price_rub"].get().replace(",", ".")),
            included_minutes=int(vars_map["included_minutes"].get().strip()),
            included_gb=float(vars_map["included_gb"].get().replace(",", ".")),
            included_sms=int(vars_map["included_sms"].get().strip()),
            price_per_minute_over_rub=float(vars_map["price_per_minute_over_rub"].get().replace(",", ".")),
            price_per_gb_over_rub=float(vars_map["price_per_gb_over_rub"].get().replace(",", ".")),
            price_per_sms_over_rub=float(vars_map["price_per_sms_over_rub"].get().replace(",", ".")),
            roaming_monthly_rub=float(vars_map["roaming_monthly_rub"].get().replace(",", ".")),
            music_monthly_rub=float(vars_map["music_monthly_rub"].get().replace(",", ".")),
            cinema_monthly_rub=float(vars_map["cinema_monthly_rub"].get().replace(",", ".")),
            antivirus_monthly_rub=float(vars_map["antivirus_monthly_rub"].get().replace(",", ".")),
        )
    except ValueError:
        messagebox.showerror("Ошибка", "Проверьте числа: целые для минут и СМС, дробные — через точку или запятую.")
        return None


def open_custom_tariff_dialog(parent: tk.Misc, on_added: Callable[[Tariff], None]) -> None:
    """Открывает окно; при успехе вызывает on_added(Tariff)."""
    win = tk.Toplevel(parent)
    win.title("Свой тариф")
    win.minsize(420, 480)
    win.transient(parent)
    win.grab_set()

    vars_map = _vars_from_tariff(_DEFAULT)
    frm = ttk.Frame(win, padding=12)
    frm.pack(fill=tk.BOTH, expand=True)

    for i, (label, attr) in enumerate(_FIELDS):
        ttk.Label(frm, text=label).grid(row=i, column=0, sticky="w", pady=3, padx=(0, 8))
        ttk.Entry(frm, textvariable=vars_map[attr], width=36).grid(row=i, column=1, sticky="ew", pady=3)
    frm.columnconfigure(1, weight=1)

    def ok() -> None:
        t = _parse_tariff(vars_map)
        if t is None:
            return
        on_added(t)
        win.destroy()

    bf = ttk.Frame(frm)
    bf.grid(row=len(_FIELDS), column=0, columnspan=2, pady=16)
    ttk.Button(bf, text="Добавить в список", command=ok).pack(side=tk.LEFT, padx=4)
    ttk.Button(bf, text="Отмена", command=win.destroy).pack(side=tk.LEFT, padx=4)
