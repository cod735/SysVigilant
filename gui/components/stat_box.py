# ============================================================
# SysVigilant — Stat Box Component
# Reusable statistics card widget
# ============================================================

import customtkinter as ctk
import config


class StatBox(ctk.CTkFrame):
    """
    Single statistics card.
    Shows a label, a large number, and optional color accent.
    """

    def __init__(self, parent, title: str, value: str = "0",
                 accent_color: str = None, **kwargs):
        super().__init__(
            parent,
            corner_radius=8,
            fg_color=config.COLOR_CARD,
            **kwargs
        )
        self.accent = accent_color or config.COLOR_PRIMARY
        self._build_ui(title, value)

    def _build_ui(self, title: str, value: str):
        self.pack_propagate(False)

        # accent top bar
        ctk.CTkFrame(
            self,
            height=3,
            corner_radius=0,
            fg_color=self.accent,
        ).pack(fill="x", side="top")

        # title
        ctk.CTkLabel(
            self,
            text=title.upper(),
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#484F58",
        ).pack(anchor="w", padx=16, pady=(12, 0))

        # value
        self.value_label = ctk.CTkLabel(
            self,
            text=value,
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=self.accent,
        )
        self.value_label.pack(anchor="w", padx=16, pady=(4, 12))

    def update_value(self, value: str):
        """Update the displayed value."""
        self.value_label.configure(text=str(value))