"""
Единая светлая тема: спокойные серо-белые тона, акцентные кнопки.
Используется тема «clam» для предсказуемого вида кнопок на Windows.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk


def apply_app_theme(
    style: ttk.Style,
    root: tk.Tk,
    txt_summary: tk.Text,
    tree: ttk.Treeview,
) -> None:
    style.theme_use("clam")

    bg = "#eceef2"
    panel = "#ffffff"
    muted_fg = "#5c6470"
    border = "#d8dce3"
    accent = "#2563eb"
    accent_active = "#1d4ed8"
    secondary_bg = "#f1f3f7"
    secondary_active = "#e4e8f0"

    root.configure(bg=bg)

    style.configure("TLabel", background=panel, foreground="#1e293b", font=("Segoe UI", 10))
    style.configure("Header.TLabel", background=bg, foreground="#0f172a", font=("Segoe UI", 13, "bold"))
    style.configure("Muted.TLabel", background=bg, foreground=muted_fg, font=("Segoe UI", 9))
    style.configure("TFrame", background=bg)
    style.configure("TLabelframe", background=panel, relief="flat", borderwidth=0)
    style.configure("TLabelframe.Label", background=panel, foreground="#334155", font=("Segoe UI", 10, "bold"))

    style.configure(
        "Card.TLabelframe",
        background=panel,
        relief="flat",
        borderwidth=1,
    )
    style.configure("Card.TLabelframe.Label", background=panel, foreground="#334155", font=("Segoe UI", 10, "bold"))

    style.configure("TEntry", fieldbackground=panel, insertcolor="#1e293b")
    style.configure("TCombobox", fieldbackground=panel)
    style.configure("TCheckbutton", background=panel, foreground="#1e293b")
    style.configure("TSeparator", background=border)

    style.configure(
        "TButton",
        font=("Segoe UI", 10),
        padding=(10, 7),
        background=secondary_bg,
        foreground="#334155",
        borderwidth=1,
    )
    style.map(
        "TButton",
        background=[("active", secondary_active), ("pressed", "#d8dee9")],
        foreground=[("disabled", "#94a3b8")],
    )

    style.configure(
        "Accent.TButton",
        font=("Segoe UI", 10, "bold"),
        padding=(16, 10),
        background=accent,
        foreground="#ffffff",
        borderwidth=0,
        focuscolor=accent,
    )
    style.map(
        "Accent.TButton",
        background=[("active", accent_active), ("pressed", "#1e3a8a")],
        foreground=[("disabled", "#cbd5e1")],
    )

    style.configure(
        "Toolbar.TButton",
        font=("Segoe UI", 9),
        padding=(10, 6),
        background="#f8fafc",
        foreground="#475569",
        borderwidth=1,
    )
    style.map(
        "Toolbar.TButton",
        background=[("active", "#eef2f7"), ("pressed", "#e2e8f0")],
    )

    style.configure(
        "Quiet.TButton",
        font=("Segoe UI", 10),
        padding=(12, 8),
        background=secondary_bg,
        foreground="#64748b",
        borderwidth=0,
    )
    style.map(
        "Quiet.TButton",
        background=[("active", "#e2e8f0")],
    )

    txt_summary.configure(
        bg="#fafbfc",
        fg="#0f172a",
        insertbackground="#0f172a",
        relief="flat",
        highlightthickness=1,
        highlightbackground=border,
        highlightcolor=border,
        padx=12,
        pady=10,
        font=("Segoe UI", 10),
    )

    style.configure(
        "Treeview",
        background=panel,
        fieldbackground=panel,
        foreground="#1e293b",
        rowheight=26,
        font=("Segoe UI", 10),
    )
    style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), foreground="#475569", background="#f1f5f9")
    style.map("Treeview", background=[("selected", "#dbeafe")])
    tree.tag_configure("current", background="#dcfce7", foreground="#14532d")
