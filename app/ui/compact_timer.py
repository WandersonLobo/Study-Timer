"""Janela flutuante com os controles essenciais do cronômetro."""

from __future__ import annotations

from collections.abc import Callable
from tkinter import messagebox
from typing import TYPE_CHECKING

import customtkinter as ctk

from app.ui import theme
from app.ui.formatting import format_clock

if TYPE_CHECKING:
    from tkinter import Event, Misc


class CompactTimer(ctk.CTkToplevel):  # type: ignore[misc]
    def __init__(
        self,
        master: ctk.CTk,
        pause: Callable[[], None],
        resume: Callable[[], None],
        finish: Callable[[], None],
        restore: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=theme.SURFACE)
        self.geometry("218x170")
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", restore)
        self._pause = pause
        self._resume = resume
        self._finish = finish
        self._drag_offset = (0, 0)
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=5, pady=(4, 0))
        header.bind("<ButtonPress-1>", self._start_drag)
        header.bind("<B1-Motion>", self._drag)
        self.expand = ctk.CTkButton(
            header,
            text="↖",
            width=30,
            height=26,
            command=restore,
            fg_color="transparent",
            text_color=theme.TEXT,
            hover_color=theme.SELECTION,
            font=("Segoe UI Symbol", 18),
        )
        self.expand.pack(side="left")
        close = ctk.CTkButton(
            header,
            text="×",
            width=30,
            height=26,
            command=restore,
            fg_color="transparent",
            text_color=theme.TEXT,
            hover_color=theme.SELECTION,
            font=("Segoe UI", 18),
        )
        close.pack(side="right")
        self.clock = ctk.CTkLabel(self, text="", font=("Consolas", 34), text_color=theme.TEXT)
        self.clock.pack(pady=(7, 0))
        ctk.CTkLabel(
            self, text="h     min     s", font=("Consolas", 13), text_color=theme.MUTED, height=18
        ).pack()
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(pady=9)
        self.toggle = ctk.CTkButton(
            actions,
            width=44,
            height=40,
            corner_radius=20,
            text="▶",
            font=("Segoe UI Symbol", 18),
            fg_color=theme.PRIMARY,
        )
        self.toggle.pack(side="left", padx=4)
        self.end = ctk.CTkButton(
            actions,
            width=40,
            height=40,
            corner_radius=20,
            text="↺",
            font=("Segoe UI Symbol", 21),
            command=self._confirm,
            fg_color=theme.SIDEBAR,
            text_color=theme.TEXT,
            hover_color=theme.SELECTION,
        )
        self.end.pack(side="left", padx=4)
        for button in (self.expand, close, self.toggle, self.end):
            theme.keyboard_button(button)

    def _start_drag(self, event: Event[Misc]) -> None:
        self._drag_offset = (event.x_root - self.winfo_x(), event.y_root - self.winfo_y())

    def _drag(self, event: Event[Misc]) -> None:
        dx, dy = self._drag_offset
        self.geometry(f"+{event.x_root - dx}+{event.y_root - dy}")

    def _confirm(self) -> None:
        if messagebox.askyesno(
            "Finalizar sessão", "Salvar a sessão e zerar o cronômetro?", parent=self
        ):
            self._finish()

    def render(self, active: bool, running: bool, elapsed: int) -> None:
        self.end.configure(state="normal" if active else "disabled")
        self.toggle.configure(
            text="⏸" if running else "▶", command=self._pause if running else self._resume
        )
        self.render_elapsed(elapsed)

    def render_elapsed(self, elapsed: int) -> None:
        self.clock.configure(text=format_clock(elapsed))
