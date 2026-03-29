"""
Окно калькулятора тарифов (tkinter + ttk).
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Callable

from tariff_calc.calculator import (
    CalculationResult,
    annual_savings_rub,
    compare_tariffs,
    monthly_cost,
    recommend_optimal,
)
from tariff_calc.models import ExtraOptions, Tariff, Usage
from tariff_calc.sample_tariffs import DEFAULT_TARIFF_LIST
from tariff_calc.tariff_io import find_tariff_by_name, load_tariffs_from_path, save_tariffs_to_path

from gui.custom_tariff_dialog import open_custom_tariff_dialog
from gui.mutant_demo import open_demo_window
from gui.theme import apply_app_theme


def _center_window(root: tk.Tk, width: int, height: int) -> None:
    root.update_idletasks()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = max(0, (sw - width) // 2)
    y = max(0, (sh - height) // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")


class TariffCalculatorApp:
    def __init__(self, tariffs_path: Path | None = None) -> None:
        self._tariffs_path = tariffs_path if tariffs_path is not None else Path.cwd() / "tariffs.json"

        self.root = tk.Tk()
        self.root.title("Калькулятор тарифа мобильной связи")
        _center_window(self.root, 1200, 900)
        self.root.minsize(1020, 760)
        self.root.configure(bg="#eceef2")

        self._style = ttk.Style()

        self._tariffs, load_err = self._try_load_initial_tariffs()

        self._current_name = tk.StringVar(
            value=self._tariffs[0].name if self._tariffs else "",
        )

        outer = ttk.Frame(self.root, padding=16)
        outer.pack(fill=tk.BOTH, expand=True)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(2, weight=1)

        self._lbl_header = ttk.Label(
            outer,
            text="Сравнение тарифов по вашему потреблению",
            style="Header.TLabel",
        )
        self._lbl_header.grid(row=0, column=0, sticky="w")

        self._lbl_hint = ttk.Label(
            outer,
            text=self._hint_text(),
            style="Muted.TLabel",
            wraplength=1040,
        )
        self._lbl_hint.grid(row=1, column=0, sticky="w", pady=(4, 12))

        main = ttk.Frame(outer)
        main.grid(row=2, column=0, sticky="nsew")
        main.columnconfigure(1, weight=1, minsize=520)
        main.rowconfigure(0, weight=1)

        left = ttk.LabelFrame(main, text="  Входные параметры  ", padding=14)
        left.grid(row=0, column=0, sticky="nw", padx=(0, 12))
        left.columnconfigure(1, weight=1)

        row = 0
        ttk.Label(left, text="Минуты разговора в месяц").grid(row=row, column=0, sticky="w", pady=4)
        self.var_minutes = tk.StringVar(value="400")
        ttk.Entry(left, textvariable=self.var_minutes, width=18).grid(row=row, column=1, sticky="e", pady=4)
        row += 1

        ttk.Label(left, text="ГБ мобильного интернета").grid(row=row, column=0, sticky="w", pady=4)
        self.var_gb = tk.StringVar(value="25")
        ttk.Entry(left, textvariable=self.var_gb, width=18).grid(row=row, column=1, sticky="e", pady=4)
        row += 1

        ttk.Label(left, text="Количество СМС").grid(row=row, column=0, sticky="w", pady=4)
        self.var_sms = tk.StringVar(value="30")
        ttk.Entry(left, textvariable=self.var_sms, width=18).grid(row=row, column=1, sticky="e", pady=4)
        row += 1

        ttk.Separator(left, orient=tk.HORIZONTAL).grid(row=row, column=0, columnspan=2, sticky="ew", pady=12)
        row += 1

        self.var_roaming = tk.BooleanVar(value=False)
        ttk.Checkbutton(left, text="Роуминг", variable=self.var_roaming).grid(
            row=row, column=0, columnspan=2, sticky="w"
        )
        row += 1

        opts_fr = ttk.LabelFrame(left, text="  Подписки  ", padding=10)
        opts_fr.grid(row=row, column=0, columnspan=2, sticky="ew", pady=10)
        row += 1
        self.var_music = tk.BooleanVar(value=False)
        self.var_cinema = tk.BooleanVar(value=False)
        self.var_antivirus = tk.BooleanVar(value=False)
        ttk.Checkbutton(opts_fr, text="Музыка", variable=self.var_music).grid(row=0, column=0, sticky="w")
        ttk.Checkbutton(opts_fr, text="Кино", variable=self.var_cinema).grid(row=0, column=1, sticky="w")
        ttk.Checkbutton(opts_fr, text="Антивирус", variable=self.var_antivirus).grid(row=1, column=0, sticky="w")

        ttk.Separator(left, orient=tk.HORIZONTAL).grid(row=row, column=0, columnspan=2, sticky="ew", pady=12)
        row += 1

        tf = ttk.LabelFrame(left, text="  Тарифы  ", padding=10)
        tf.grid(row=row, column=0, columnspan=2, sticky="ew", pady=4)
        row += 1

        ttk.Label(tf, text="Текущий для сравнения").grid(row=0, column=0, sticky="w", pady=4)
        self.combo_current = ttk.Combobox(
            tf,
            textvariable=self._current_name,
            values=[t.name for t in self._tariffs],
            state="readonly",
            width=32,
        )
        self.combo_current.grid(row=0, column=1, sticky="ew", pady=4)
        self.combo_current.bind("<<ComboboxSelected>>", lambda _e: self._recalc())

        file_fr = ttk.Frame(tf)
        file_fr.grid(row=1, column=0, columnspan=2, sticky="ew", pady=10)
        ttk.Button(file_fr, text="Загрузить из JSON…", style="Toolbar.TButton", command=self._load_json_dialog).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(file_fr, text="Сохранить в JSON…", style="Toolbar.TButton", command=self._save_json_dialog).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(file_fr, text="Свой тариф…", style="Toolbar.TButton", command=self._open_custom_tariff).pack(
            side=tk.LEFT, padx=(0, 8)
        )

        tf.columnconfigure(1, weight=1)

        btn_fr = ttk.Frame(left)
        btn_fr.grid(row=row, column=0, columnspan=2, pady=(18, 6))
        ttk.Button(btn_fr, text="Рассчитать", style="Accent.TButton", command=self._recalc).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(
            btn_fr,
            text="Тесты и мутанты…",
            style="Toolbar.TButton",
            command=lambda: open_demo_window(self.root),
        ).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_fr, text="Выход", style="Quiet.TButton", command=self.root.destroy).pack(side=tk.LEFT, padx=(0, 4))

        right = ttk.Frame(main)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)
        right.rowconfigure(1, weight=0)

        summary_fr = ttk.LabelFrame(right, text="  Расчёт и детализация  ", padding=12)
        summary_fr.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        summary_fr.columnconfigure(0, weight=1)
        summary_fr.rowconfigure(0, weight=1)

        text_wrap = ttk.Frame(summary_fr)
        text_wrap.grid(row=0, column=0, sticky="nsew")
        text_wrap.columnconfigure(0, weight=1)
        text_wrap.rowconfigure(0, weight=1)

        self.txt_summary = tk.Text(
            text_wrap,
            height=1,
            wrap="word",
            font=("Segoe UI", 10),
            relief="flat",
            borderwidth=0,
        )
        txt_scroll = ttk.Scrollbar(text_wrap, orient=tk.VERTICAL, command=self.txt_summary.yview)
        self.txt_summary.configure(yscrollcommand=txt_scroll.set)
        self.txt_summary.grid(row=0, column=0, sticky="nsew")
        txt_scroll.grid(row=0, column=1, sticky="ns")

        tbl_fr = ttk.LabelFrame(right, text="  Сравнение тарифов  ", padding=10)
        tbl_fr.grid(row=1, column=0, sticky="nsew")
        tbl_fr.columnconfigure(0, weight=1)
        tbl_fr.rowconfigure(0, weight=1)

        columns = ("name", "price", "benefit")
        self.tree = ttk.Treeview(tbl_fr, columns=columns, show="headings", height=6)
        self.tree.heading("name", text="Тариф")
        self.tree.heading("price", text="Цена, ₽/мес")
        self.tree.heading("benefit", text="Выгода, ₽")
        self.tree.column("name", width=260)
        self.tree.column("price", width=110, anchor="e")
        self.tree.column("benefit", width=130, anchor="e")
        scroll = ttk.Scrollbar(tbl_fr, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

        self._lbl_footer = ttk.Label(
            outer,
            text="Перерасход: факт минус пакет по минутам/ГБ/СМС. Цифры в tariffs.json обновляйте с официальных страниц операторов.",
            style="Muted.TLabel",
            wraplength=1040,
        )
        self._lbl_footer.grid(row=3, column=0, sticky="w", pady=(14, 0))

        apply_app_theme(self._style, self.root, self.txt_summary, self.tree)

        if load_err:
            self.root.after(200, lambda: messagebox.showwarning("Загрузка тарифов", load_err))

        self._recalc()

    def _hint_text(self) -> str:
        p = self._tariffs_path.resolve() if self._tariffs_path else None
        if p and p.exists():
            return f"Список тарифов загружается из файла: {p} (при старте). Редактируйте JSON или добавьте тариф вручную."
        return (
            f"Файл {p} не найден — показаны встроенные примеры. Положите рядом с программой tariffs.json или нажмите «Загрузить»."
            if p
            else "Используются встроенные примеры тарифов."
        )

    def _try_load_initial_tariffs(self) -> tuple[list[Tariff], str | None]:
        if not self._tariffs_path or not self._tariffs_path.exists():
            return list(DEFAULT_TARIFF_LIST), None
        try:
            return load_tariffs_from_path(self._tariffs_path), None
        except Exception as e:
            return list(DEFAULT_TARIFF_LIST), f"Не удалось прочитать {self._tariffs_path}:\n{e}"

    def _refresh_combo(self, select_name: str | None = None) -> None:
        names = [t.name for t in self._tariffs]
        self.combo_current["values"] = names
        pick = select_name or self._current_name.get()
        if pick in names:
            self._current_name.set(pick)
        elif names:
            self._current_name.set(names[0])
        self._recalc()

    def _load_json_dialog(self) -> None:
        p = filedialog.askopenfilename(
            title="Выберите JSON с тарифами",
            filetypes=[("JSON", "*.json"), ("Все файлы", "*.*")],
            initialdir=str(self._tariffs_path.parent) if self._tariffs_path else None,
        )
        if not p:
            return
        self._tariffs_path = Path(p)
        try:
            self._tariffs = load_tariffs_from_path(self._tariffs_path)
            if not self._tariffs:
                messagebox.showwarning("Файл", "В файле нет ни одного тарифа.")
                self._tariffs = list(DEFAULT_TARIFF_LIST)
            self._lbl_hint.configure(text=self._hint_text())
            self._refresh_combo()
            messagebox.showinfo("Загружено", f"Тарифов в списке: {len(self._tariffs)}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _save_json_dialog(self) -> None:
        initial = self._tariffs_path or (Path.cwd() / "tariffs.json")
        p = filedialog.asksaveasfilename(
            title="Сохранить тарифы в JSON",
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("Все файлы", "*.*")],
            initialfile=initial.name,
            initialdir=str(initial.parent),
        )
        if not p:
            return
        self._tariffs_path = Path(p)
        try:
            save_tariffs_to_path(self._tariffs_path, self._tariffs)
            self._lbl_hint.configure(text=self._hint_text())
            messagebox.showinfo("Сохранено", f"Записано тарифов: {len(self._tariffs)}\n{self._tariffs_path}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def _open_custom_tariff(self) -> None:
        def on_added(t: Tariff) -> None:
            self._tariffs = [x for x in self._tariffs if x.name.strip().lower() != t.name.strip().lower()]
            self._tariffs.append(t)
            self._refresh_combo(select_name=t.name)

        open_custom_tariff_dialog(self.root, on_added)

    def _parse_usage(self) -> Usage | None:
        try:
            minutes = int(self.var_minutes.get().strip())
            gb = float(self.var_gb.get().strip().replace(",", "."))
            sms = int(self.var_sms.get().strip())
        except ValueError:
            return None
        opt = ExtraOptions(
            roaming=self.var_roaming.get(),
            music=self.var_music.get(),
            cinema=self.var_cinema.get(),
            antivirus=self.var_antivirus.get(),
        )
        return Usage(minutes=minutes, gb=gb, sms=sms, options=opt)

    def _get_current_tariff(self) -> Tariff | None:
        name = self._current_name.get()
        return find_tariff_by_name(self._tariffs, name)

    def _format_result(self, t: Tariff, res: CalculationResult, usage: Usage) -> str:
        lines = [
            f"Тариф: {t.name}",
            f"Стоимость по текущему тарифу: {res.total_rub:.2f} ₽/мес",
            "",
            "Пакет в абонплате:",
            f"  до {t.included_minutes} мин · {t.included_gb:g} ГБ · {t.included_sms} СМС",
            "",
            "Ваше потребление:",
            f"  {usage.minutes} мин · {usage.gb:g} ГБ · {usage.sms} СМС",
            "",
            "Перерасход (сверх пакета):",
        ]
        if res.overage_minutes_units > 0:
            lines.append(
                f"  Минуты: {res.overage_minutes_units:.1f} мин × {t.price_per_minute_over_rub:g} ₽/мин "
                f"= {res.overage_minutes_rub:.2f} ₽"
            )
        else:
            lines.append("  Минуты: нет")
        if res.overage_gb_units > 0:
            lines.append(
                f"  Интернет: {res.overage_gb_units:g} ГБ сверх {t.included_gb:g} ГБ в пакете × "
                f"{t.price_per_gb_over_rub:g} ₽/ГБ = {res.overage_gb_rub:.2f} ₽"
            )
        else:
            lines.append("  Интернет: нет")
        if res.overage_sms_units > 0:
            lines.append(
                f"  СМС: {res.overage_sms_units:.0f} шт. × {t.price_per_sms_over_rub:g} ₽ "
                f"= {res.overage_sms_rub:.2f} ₽"
            )
        else:
            lines.append("  СМС: нет")
        lines.extend(
            [
                "",
                "Детализация:",
                f"  Абонплата: {res.base_rub:.2f} ₽",
                f"  Минуты (перерасход): {res.overage_minutes_rub:.2f} ₽",
                f"  Интернет (перерасход): {res.overage_gb_rub:.2f} ₽",
                f"  СМС (перерасход): {res.overage_sms_rub:.2f} ₽",
                f"  Роуминг: {res.options.roaming_rub:.2f} ₽",
                f"  Музыка: {res.options.music_rub:.2f} ₽",
                f"  Кино: {res.options.cinema_rub:.2f} ₽",
                f"  Антивирус: {res.options.antivirus_rub:.2f} ₽",
                "",
            ]
        )
        best = recommend_optimal(usage, self._tariffs)
        if best:
            alt = monthly_cost(best, usage).total_rub
            save = annual_savings_rub(res.total_rub, alt)
            lines.append(f"Рекомендация: оптимальный тариф — «{best.name}» (~{alt:.2f} ₽/мес).")
            if save > 0.01:
                lines.append(f"Годовая экономия при смене: {save:.2f} ₽.")
            elif save < -0.01:
                lines.append(f"Текущий тариф выгоднее альтернативы на {-save:.2f} ₽ в год.")
            else:
                lines.append("Годовая экономия при смене: 0 ₽ (стоимость совпадает).")
        return "\n".join(lines)

    def _recalc(self) -> None:
        usage = self._parse_usage()
        current = self._get_current_tariff()
        self.txt_summary.delete("1.0", tk.END)
        self.tree.delete(*self.tree.get_children())

        if not self._tariffs:
            self.txt_summary.insert(tk.END, "Добавьте хотя бы один тариф (JSON или «Свой тариф»).")
            return
        if usage is None:
            self.txt_summary.insert(tk.END, "Проверьте ввод: целые числа для минут и СМС, число для ГБ.")
            return
        if current is None:
            self.txt_summary.insert(tk.END, "Выберите текущий тариф из списка.")
            return

        res = monthly_cost(current, usage)
        self.txt_summary.insert(tk.END, self._format_result(current, res, usage))

        others = [t for t in self._tariffs if t.name != current.name]
        rows = compare_tariffs(current, usage, others)
        for r in rows:
            tag = "current" if r.is_current else ""
            self.tree.insert(
                "",
                tk.END,
                values=(r.name, f"{r.monthly_price_rub:.2f}", f"{r.benefit_vs_current_rub:+.2f}"),
                tags=(tag,),
            )
        self.tree.tag_configure("current", background="#dcfce7", foreground="#14532d")


def run_app(on_close: Callable[[], None] | None = None, tariffs_path: Path | None = None) -> None:
    app = TariffCalculatorApp(tariffs_path=tariffs_path)
    if on_close:
        app.root.protocol("WM_DELETE_WINDOW", lambda: (_close(app.root, on_close)))
    app.root.mainloop()


def _close(root: tk.Tk, cb: Callable[[], None]) -> None:
    cb()
    root.destroy()
