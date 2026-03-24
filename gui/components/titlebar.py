# ============================================================
# SysVigilant — Title Bar
# ============================================================

import customtkinter as ctk
import config
from utils.logger import get_logger

log = get_logger("titlebar")


class TitleBar(ctk.CTkFrame):

    def __init__(self, parent, window, **kwargs):
        super().__init__(
            parent,
            height=46,
            corner_radius=0,
            fg_color="#0D1117",
            **kwargs
        )
        self.window = window
        self._build_ui()

    def _build_ui(self):
        self.pack_propagate(False)
        self.grid_propagate(False)

        # ── Left — logo + name ───────────────────────────────
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.pack(side="left", padx=12, pady=0)

        ctk.CTkLabel(
            left,
            text="SV",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=config.COLOR_PRIMARY,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkLabel(
            left,
            text=config.APP_NAME,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=config.COLOR_TEXT,
        ).pack(side="left")

        ctk.CTkLabel(
            left,
            text=f"v{config.APP_VERSION}",
            font=ctk.CTkFont(size=10),
            text_color="#484F58",
        ).pack(side="left", padx=(6, 0), pady=(4, 0))

        # ── Center — live alert badge ─────────────────────────
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.pack(side="left", expand=True)

        self.alert_badge = ctk.CTkLabel(
            center,
            text="",
            font=ctk.CTkFont(size=11),
            text_color=config.COLOR_CRITICAL,
        )
        self.alert_badge.pack()

        # ── Right — status indicator ──────────────────────────
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.pack(side="right", padx=16)

        self.status_label = ctk.CTkLabel(
            right,
            text="Monitor Active",
            font=ctk.CTkFont(size=11),
            text_color=config.COLOR_LOW,
        )
        self.status_label.pack()

        # ── Bottom border ─────────────────────────────────────
        ctk.CTkFrame(
            self, height=1, fg_color="#21262D"
        ).pack(side="bottom", fill="x")

    def set_alert_count(self, count: int):
        if count > 0:
            self.alert_badge.configure(
                text=f"{count} Alert{'s' if count != 1 else ''} Today"
            )
        else:
            self.alert_badge.configure(text="")

    def set_monitor_status(self, running: bool):
        if running:
            self.status_label.configure(
                text="Monitor Active",
                text_color=config.COLOR_LOW,
            )
        else:
            self.status_label.configure(
                text="Monitor Stopped",
                text_color=config.COLOR_CRITICAL,
            )