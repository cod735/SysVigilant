# ============================================================
# SysVigilant — Sidebar Navigation
# Left panel with navigation buttons
# ============================================================

import customtkinter as ctk
import config
from utils.logger import get_logger

log = get_logger("sidebar")

NAV_ITEMS = [
    {"label": "Dashboard",   "key": "dashboard"},
    {"label": "Alerts",      "key": "alerts"},
    {"label": "Baseline",    "key": "baseline"},
    {"label": "Settings",    "key": "settings"},
    {"label": "About",       "key": "about"},
]


class Sidebar(ctk.CTkFrame):
    """Left navigation sidebar."""

    def __init__(self, parent, navigate_callback, **kwargs):
        super().__init__(
            parent,
            width=200,
            corner_radius=0,
            fg_color=config.COLOR_SIDEBAR,
            **kwargs
        )
        self.navigate_callback = navigate_callback
        self.active_key        = "dashboard"
        self._buttons          = {}

        self._build_ui()

    def _build_ui(self):
        self.grid_propagate(False)
        self.pack_propagate(False)

        # ── Logo area ────────────────────────────────────────
        logo_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
            height=70,
        )
        logo_frame.pack(fill="x", padx=0, pady=0)

        ctk.CTkLabel(
            logo_frame,
            text="SysVigilant",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=config.COLOR_PRIMARY,
        ).pack(pady=(20, 2), padx=16, anchor="w")

        ctk.CTkLabel(
            logo_frame,
            text="File Integrity Monitor",
            font=ctk.CTkFont(size=10),
            text_color="#484F58",
        ).pack(padx=16, anchor="w")

        # ── Divider ──────────────────────────────────────────
        ctk.CTkFrame(
            self, height=1, fg_color="#21262D"
        ).pack(fill="x", padx=0, pady=(12, 0))

        # ── Nav buttons ──────────────────────────────────────
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(fill="both", expand=True, pady=12)

        for item in NAV_ITEMS:
            btn = ctk.CTkButton(
                nav_frame,
                text=item["label"],
                font=ctk.CTkFont(size=13),
                anchor="w",
                height=42,
                corner_radius=6,
                fg_color="transparent",
                hover_color="#21262D",
                text_color=config.COLOR_TEXT,
                command=lambda k=item["key"]: self._on_click(k),
            )
            btn.pack(fill="x", padx=10, pady=2)
            self._buttons[item["key"]] = btn

        # ── Divider ──────────────────────────────────────────
        ctk.CTkFrame(
            self, height=1, fg_color="#21262D"
        ).pack(fill="x")

        # ── Status indicator ─────────────────────────────────
        self.status_frame = ctk.CTkFrame(
            self, fg_color="transparent", height=60
        )
        self.status_frame.pack(fill="x", pady=8)

        self.status_dot = ctk.CTkLabel(
            self.status_frame,
            text="Monitor  Active",
            font=ctk.CTkFont(size=11),
            text_color=config.COLOR_LOW,
        )
        self.status_dot.pack(padx=16, anchor="w", pady=4)

        self.files_label = ctk.CTkLabel(
            self.status_frame,
            text="Files watched: 0",
            font=ctk.CTkFont(size=10),
            text_color="#484F58",
        )
        self.files_label.pack(padx=16, anchor="w")

        # set default active
        self._set_active("dashboard")

    def _on_click(self, key: str):
        self._set_active(key)
        self.navigate_callback(key)

    def _set_active(self, key: str):
        """Highlight the active nav button."""
        for k, btn in self._buttons.items():
            if k == key:
                btn.configure(
                    fg_color="#21262D",
                    text_color=config.COLOR_PRIMARY,
                    font=ctk.CTkFont(size=13, weight="bold"),
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=config.COLOR_TEXT,
                    font=ctk.CTkFont(size=13),
                )
        self.active_key = key

    def set_monitor_status(self, running: bool):
        """Update monitor status indicator."""
        if running:
            self.status_dot.configure(
                text="Monitor  Active",
                text_color=config.COLOR_LOW,
            )
        else:
            self.status_dot.configure(
                text="Monitor  Stopped",
                text_color=config.COLOR_CRITICAL,
            )

    def set_files_count(self, count: int):
        """Update files count label."""
        self.files_label.configure(text=f"Files watched: {count:,}")