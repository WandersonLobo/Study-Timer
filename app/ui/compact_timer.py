"""Janela compacta da sessão ativa."""

from collections.abc import Callable
from tkinter import messagebox

import customtkinter as ctk

from app.ui import theme
from app.ui.formatting import format_clock


class CompactTimer(ctk.CTkToplevel):  # type: ignore[misc]  # CustomTkinter não fornece stubs.
    def __init__(
        self,
        master: ctk.CTk,
        pause: Callable[[], None],
        resume: Callable[[], None],
        finish: Callable[[], None],
        restore: Callable[[], None],
    ) -> None:
        super().__init__(master)
        self.title("StudyTimer · Compacto")
        self.geometry("250x180")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", restore)
        # A barra nativa permite arrastar a janela e restaurar pelo X.
        self._pinned = True
        self.attributes("-topmost", True)
        self._pause = pause
        self._resume = resume
        self._finish = finish
        self.name_label = ctk.CTkLabel(self, text="", wraplength=230, height=22)
        self.name_label.pack(pady=(6, 0))
        self.clock = ctk.CTkLabel(self, text="", font=("Segoe UI", 30, "bold"))
        self.clock.pack()
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(pady=6)
        self.toggle = ctk.CTkButton(actions, width=98, text="", fg_color=theme.PRIMARY)
        self.toggle.pack(side="left", padx=3)
        self.end = ctk.CTkButton(actions, width=88, text="Finalizar", command=self._confirm)
        self.end.pack(side="left", padx=3)
        self.pin = ctk.CTkButton(self, text="Desafixar", width=82, command=self._pin)
        self.pin.pack(side="left", padx=(22, 4))
        self.expand = ctk.CTkButton(self, text="Expandir", width=82, command=restore)
        self.expand.pack(side="left")
        for button in (self.toggle, self.end, self.pin, self.expand):
            theme.keyboard_button(button)

    def _pin(self) -> None:
        self._pinned = not self._pinned
        self.attributes("-topmost", self._pinned)
        self.pin.configure(text="Desafixar" if self._pinned else "Fixar")

    def _confirm(self) -> None:
        if messagebox.askyesno("StudyTimer", "Finalizar esta sessão?", parent=self):
            self._finish()

    def render(self, name: str, running: bool, failed: bool, elapsed: int) -> None:
        self.name_label.configure(text=name[:27] + "…" if len(name) > 28 else name)
        self.toggle.configure(
            text="Salvar pausa" if failed and running else "Pausar" if running else "Retomar",
            command=self._pause if running else self._resume,
        )
        self.render_elapsed(elapsed)

    def render_elapsed(self, elapsed: int) -> None:
        self.clock.configure(text=format_clock(elapsed))
