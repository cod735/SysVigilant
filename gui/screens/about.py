# ============================================================
# SysVigilant — About Screen
# App info, version, author, GitHub
# ============================================================

import customtkinter as ctk
import config
from utils.logger import get_logger

log = get_logger("about")


class AboutScreen(ctk.CTkFrame):
    """About screen."""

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

        # center everything
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.place(relx=0.5, rely=0.5, anchor="center")

        # logo
        ctk.CTkLabel(
            center,
            text="SV",
            font=ctk.CTkFont(size=52, weight="bold"),
            text_color=config.COLOR_PRIMARY,
            fg_color="#161B22",
            corner_radius=16,
            width=90,
            height=90,
        ).pack(pady=(0, 16))

        # name
        ctk.CTkLabel(
            center,
            text=config.APP_NAME,
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=config.COLOR_TEXT,
        ).pack()

        # tagline
        ctk.CTkLabel(
            center,
            text="File Integrity Monitor",
            font=ctk.CTkFont(size=14),
            text_color="#8B949E",
        ).pack(pady=(4, 0))

        # version
        ctk.CTkLabel(
            center,
            text=f"Version {config.APP_VERSION}",
            font=ctk.CTkFont(size=12),
            text_color="#484F58",
        ).pack(pady=(4, 24))

        # divider
        ctk.CTkFrame(
            center,
            width=300,
            height=1,
            fg_color="#21262D",
        ).pack(pady=(0, 24))

        # info rows
        for label, value in [
            ("Developer",   config.APP_AUTHOR),
            ("GitHub",      config.APP_GITHUB),
            ("Platform",    "Linux  /  Windows"),
            ("License",     "MIT"),
            ("Built with",  "Python 3.12  +  CustomTkinter"),
        ]:
            row = ctk.CTkFrame(center, fg_color="transparent")
            row.pack(pady=4)

            ctk.CTkLabel(
                row,
                text=f"{label}:",
                font=ctk.CTkFont(size=12),
                text_color="#484F58",
                width=100,
                anchor="e",
            ).pack(side="left", padx=(0, 12))

            ctk.CTkLabel(
                row,
                text=value,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=config.COLOR_TEXT,
                anchor="w",
            ).pack(side="left")

        # description
        ctk.CTkFrame(
            center,
            width=300,
            height=1,
            fg_color="#21262D",
        ).pack(pady=(24, 20))

        ctk.CTkLabel(
            center,
            text=(
                "SysVigilant monitors your file system in real-time,\n"
                "detects unauthorized changes, and alerts security\n"
                "teams using MITRE ATT&CK intelligence."
            ),
            font=ctk.CTkFont(size=11),
            text_color="#8B949E",
            justify="center",
        ).pack()