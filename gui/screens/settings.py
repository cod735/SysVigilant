# ============================================================
# SysVigilant — Settings Screen
# Configure paths, intervals, API keys, and more
# ============================================================

import customtkinter as ctk
import os
import config
from utils.logger import get_logger
from tkinter import filedialog

log = get_logger("settings")


class SettingsScreen(ctk.CTkFrame):
    """Settings configuration screen."""

    def __init__(self, parent, app, **kwargs):
        super().__init__(
            parent,
            fg_color=config.COLOR_BG,
            corner_radius=0,
            **kwargs
        )
        self.app = app
        self._build_ui()

    def _build_ui(self):

        # ── Header ───────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 16))

        ctk.CTkLabel(
            header,
            text="Settings",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=config.COLOR_TEXT,
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Save Settings",
            width=130,
            height=32,
            corner_radius=6,
            fg_color=config.COLOR_PRIMARY,
            hover_color=config.COLOR_ACCENT,
            font=ctk.CTkFont(size=12),
            command=self._save,
        ).pack(side="right")

        # ── Scrollable content ───────────────────────────────
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=config.COLOR_BG,
            scrollbar_button_color="#30363D",
        )
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        # ── Section: Monitoring ──────────────────────────────
        self._section(scroll, "Monitoring")

        poll_row = self._row(scroll, "Poll Interval (seconds)",
                             "Fallback scan interval")
        self.poll_var = ctk.StringVar(value=str(config.POLL_INTERVAL))
        ctk.CTkEntry(
            poll_row,
            textvariable=self.poll_var,
            width=80,
            height=30,
            fg_color="#161B22",
            border_color="#30363D",
            text_color=config.COLOR_TEXT,
        ).pack(side="right", padx=16)

        hash_row = self._row(scroll, "Hash Algorithm",
                             "sha256 / md5 / sha512")
        self.hash_var = ctk.StringVar(value=config.HASH_ALGORITHM)
        ctk.CTkOptionMenu(
            hash_row,
            values=["sha256", "md5", "sha512"],
            variable=self.hash_var,
            width=110,
            height=30,
            fg_color="#161B22",
            button_color="#21262D",
            button_hover_color="#30363D",
            text_color=config.COLOR_TEXT,
            font=ctk.CTkFont(size=12),
        ).pack(side="right", padx=16)

        startup_row = self._row(scroll, "Monitor on Startup",
                                "Auto-start monitoring when app opens")
        self.startup_var = ctk.BooleanVar(value=config.MONITOR_ON_STARTUP)
        ctk.CTkSwitch(
            startup_row,
            text="",
            variable=self.startup_var,
            onvalue=True,
            offvalue=False,
            progress_color=config.COLOR_PRIMARY,
        ).pack(side="right", padx=16)

        # ── Section: VirusTotal ──────────────────────────────
        self._section(scroll, "VirusTotal Integration")

        vt_row = self._row(scroll, "Enable VirusTotal",
                           "Check file hashes against VT API")
        self.vt_var = ctk.BooleanVar(value=config.VT_ENABLED)
        ctk.CTkSwitch(
            vt_row,
            text="",
            variable=self.vt_var,
            onvalue=True,
            offvalue=False,
            progress_color=config.COLOR_PRIMARY,
        ).pack(side="right", padx=16)

        key_row = self._row(scroll, "VirusTotal API Key", "")
        self.vt_key_var = ctk.StringVar(value=config.VT_API_KEY)
        ctk.CTkEntry(
            key_row,
            textvariable=self.vt_key_var,
            width=280,
            height=30,
            show="*",
            placeholder_text="Paste your API key here",
            fg_color="#161B22",
            border_color="#30363D",
            text_color=config.COLOR_TEXT,
        ).pack(side="right", padx=16)

        # ── Section: Notifications ───────────────────────────
        self._section(scroll, "Notifications")

        notif_row = self._row(scroll, "Desktop Notifications",
                              "Show OS notification on alerts")
        self.notif_var = ctk.BooleanVar(value=config.NOTIFY_ENABLED)
        ctk.CTkSwitch(
            notif_row,
            text="",
            variable=self.notif_var,
            onvalue=True,
            offvalue=False,
            progress_color=config.COLOR_PRIMARY,
        ).pack(side="right", padx=16)

        # ── Section: Anomaly Detection ───────────────────────
        self._section(scroll, "Anomaly Detection")

        count_row = self._row(scroll, "File Change Threshold",
                              "Number of changes to trigger anomaly")
        self.anomaly_count_var = ctk.StringVar(
            value=str(config.ANOMALY_FILE_COUNT)
        )
        ctk.CTkEntry(
            count_row,
            textvariable=self.anomaly_count_var,
            width=80,
            height=30,
            fg_color="#161B22",
            border_color="#30363D",
            text_color=config.COLOR_TEXT,
        ).pack(side="right", padx=16)

        window_row = self._row(scroll, "Time Window (seconds)",
                               "Window to count changes within")
        self.anomaly_window_var = ctk.StringVar(
            value=str(config.ANOMALY_TIME_WINDOW)
        )
        ctk.CTkEntry(
            window_row,
            textvariable=self.anomaly_window_var,
            width=80,
            height=30,
            fg_color="#161B22",
            border_color="#30363D",
            text_color=config.COLOR_TEXT,
        ).pack(side="right", padx=16)

        # ── Section: Appearance ──────────────────────────────
        self._section(scroll, "Appearance")

        theme_row = self._row(scroll, "Theme", "dark / light")
        self.theme_var = ctk.StringVar(value=config.THEME)
        ctk.CTkOptionMenu(
            theme_row,
            values=["dark", "light"],
            variable=self.theme_var,
            width=110,
            height=30,
            fg_color="#161B22",
            button_color="#21262D",
            button_hover_color="#30363D",
            text_color=config.COLOR_TEXT,
            font=ctk.CTkFont(size=12),
        ).pack(side="right", padx=16)

        # save notice
        self.notice = ctk.CTkLabel(
            scroll,
            text="",
            font=ctk.CTkFont(size=11),
            text_color=config.COLOR_LOW,
        )
        self.notice.pack(anchor="w", pady=(8, 0))

    def _section(self, parent, title: str):
        """Render a section header."""
        ctk.CTkLabel(
            parent,
            text=title.upper(),
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#484F58",
        ).pack(anchor="w", pady=(20, 4))

        ctk.CTkFrame(
            parent, height=1, fg_color="#21262D"
        ).pack(fill="x", pady=(0, 4))

    def _row(self, parent, label: str, description: str):
        """Render a settings row — returns frame for widget."""
        row = ctk.CTkFrame(
            parent,
            fg_color=config.COLOR_CARD,
            corner_radius=6,
            height=52,
        )
        row.pack(fill="x", pady=3)
        row.pack_propagate(False)

        text_block = ctk.CTkFrame(row, fg_color="transparent")
        text_block.pack(side="left", padx=16, pady=8)

        ctk.CTkLabel(
            text_block,
            text=label,
            font=ctk.CTkFont(size=12),
            text_color=config.COLOR_TEXT,
            anchor="w",
        ).pack(anchor="w")

        if description:
            ctk.CTkLabel(
                text_block,
                text=description,
                font=ctk.CTkFont(size=10),
                text_color="#484F58",
                anchor="w",
            ).pack(anchor="w")

        return row

    def _save(self):
        """Write updated values back to config.py."""
        try:
            config.POLL_INTERVAL       = int(self.poll_var.get())
            config.HASH_ALGORITHM      = self.hash_var.get()
            config.MONITOR_ON_STARTUP  = self.startup_var.get()
            config.VT_ENABLED          = self.vt_var.get()
            config.VT_API_KEY          = self.vt_key_var.get()
            config.NOTIFY_ENABLED      = self.notif_var.get()
            config.ANOMALY_FILE_COUNT  = int(self.anomaly_count_var.get())
            config.ANOMALY_TIME_WINDOW = int(self.anomaly_window_var.get())
            config.THEME               = self.theme_var.get()

            self.notice.configure(text="Settings saved successfully")
            self.after(3000, lambda: self.notice.configure(text=""))
            log.info("Settings saved")

        except ValueError as e:
            self.notice.configure(
                text=f"Invalid value — {e}",
                text_color=config.COLOR_CRITICAL,
            )