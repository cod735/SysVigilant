# ============================================================
# SysVigilant — Baseline Manager Screen
# View, trust, and remove baseline files
# ============================================================

import customtkinter as ctk
import threading
import config
from utils.logger import get_logger
from database.baseline_db import (
    get_all, delete_file, trust_file,
    get_total_count, clear_all
)
from core.baseline import build_baseline

log = get_logger("baseline_manager")


class BaselineScreen(ctk.CTkFrame):
    """Baseline manager screen."""

    def __init__(self, parent, app, **kwargs):
        super().__init__(
            parent,
            fg_color=config.COLOR_BG,
            corner_radius=0,
            **kwargs
        )
        self.app = app
        self._build_ui()
        self.refresh()

    def _build_ui(self):

        # ── Header ───────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 0))

        ctk.CTkLabel(
            header,
            text="Baseline Manager",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=config.COLOR_TEXT,
        ).pack(side="left")

        # action buttons
        btn_frame = ctk.CTkFrame(header, fg_color="transparent")
        btn_frame.pack(side="right")

        ctk.CTkButton(
            btn_frame,
            text="Rebuild Baseline",
            width=140,
            height=32,
            corner_radius=6,
            fg_color=config.COLOR_PRIMARY,
            hover_color=config.COLOR_ACCENT,
            font=ctk.CTkFont(size=12),
            command=self._rebuild,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            btn_frame,
            text="Refresh",
            width=80,
            height=32,
            corner_radius=6,
            fg_color="#21262D",
            hover_color="#30363D",
            font=ctk.CTkFont(size=12),
            command=self.refresh,
        ).pack(side="left", padx=4)

        # ── Stats bar ────────────────────────────────────────
        stats = ctk.CTkFrame(
            self, fg_color=config.COLOR_CARD, corner_radius=8, height=48
        )
        stats.pack(fill="x", padx=24, pady=12)
        stats.pack_propagate(False)

        self.count_label = ctk.CTkLabel(
            stats,
            text="Total files in baseline: 0",
            font=ctk.CTkFont(size=12),
            text_color=config.COLOR_TEXT,
        )
        self.count_label.pack(side="left", padx=20, pady=12)

        # ── Search ───────────────────────────────────────────
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", padx=24, pady=(0, 8))

        self.search_var = ctk.StringVar()
        self.search_var.trace("w", lambda *a: self._filter_list())

        ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            placeholder_text="Search filepath...",
            height=34,
            corner_radius=6,
            fg_color="#161B22",
            border_color="#30363D",
            text_color=config.COLOR_TEXT,
            font=ctk.CTkFont(size=12),
        ).pack(fill="x")

        # ── Progress bar (for rebuild) ───────────────────────
        self.progress_frame = ctk.CTkFrame(
            self, fg_color="transparent", height=28
        )
        self.progress_frame.pack(fill="x", padx=24)

        self.progress_bar = ctk.CTkProgressBar(
            self.progress_frame,
            height=5,
            corner_radius=3,
            fg_color="#21262D",
            progress_color=config.COLOR_PRIMARY,
        )
        self.progress_label = ctk.CTkLabel(
            self.progress_frame,
            text="",
            font=ctk.CTkFont(size=10),
            text_color="#484F58",
        )

        # ── File list ────────────────────────────────────────
        # column headers
        col_header = ctk.CTkFrame(
            self, fg_color="#161B22", corner_radius=0, height=32
        )
        col_header.pack(fill="x", padx=24)
        col_header.pack_propagate(False)

        for col, width in [
            ("File Path", 0), ("Owner", 120), ("Size", 90), ("Actions", 130)
        ]:
            ctk.CTkLabel(
                col_header,
                text=col.upper(),
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#484F58",
                width=width if width else 0,
                anchor="w",
            ).pack(
                side="left" if col != "Actions" else "right",
                padx=12 if col == "File Path" else 8,
                expand=(col == "File Path"),
                fill="x" if col == "File Path" else "none",
            )

        # scrollable list
        self.list_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=config.COLOR_CARD,
            corner_radius=8,
            scrollbar_button_color="#30363D",
        )
        self.list_scroll.pack(
            fill="both", expand=True, padx=24, pady=(0, 16)
        )

        self._all_entries = []

    def refresh(self):
        """Reload baseline from database."""
        self._all_entries = get_all()
        self.count_label.configure(
            text=f"Total files in baseline: {len(self._all_entries):,}"
        )
        self._render_list(self._all_entries)

    def _filter_list(self):
        query = self.search_var.get().lower()
        if not query:
            self._render_list(self._all_entries)
            return
        filtered = [
            e for e in self._all_entries
            if query in e["filepath"].lower()
        ]
        self._render_list(filtered)

    def _render_list(self, entries: list):
        """Render file list."""
        for w in self.list_scroll.winfo_children():
            w.destroy()

        if not entries:
            ctk.CTkLabel(
                self.list_scroll,
                text="No files in baseline — click Rebuild Baseline",
                font=ctk.CTkFont(size=12),
                text_color="#484F58",
            ).pack(pady=40)
            return

        for entry in entries:
            self._add_file_row(entry)

    def _add_file_row(self, entry: dict):
        row = ctk.CTkFrame(
            self.list_scroll,
            fg_color="#161B22",
            corner_radius=6,
            height=40,
        )
        row.pack(fill="x", padx=8, pady=2)
        row.pack_propagate(False)

        # filepath
        path = entry["filepath"]
        if len(path) > 55:
            path = "..." + path[-52:]

        ctk.CTkLabel(
            row,
            text=path,
            font=ctk.CTkFont(size=11),
            text_color=config.COLOR_TEXT,
            anchor="w",
        ).pack(side="left", padx=12, fill="x", expand=True)

        # owner
        ctk.CTkLabel(
            row,
            text=entry.get("owner", "unknown"),
            font=ctk.CTkFont(size=10),
            text_color="#8B949E",
            width=100,
        ).pack(side="left")

        # size
        size = entry.get("size", 0)
        size_str = f"{size:,} B" if size < 1024 else f"{size//1024:,} KB"
        ctk.CTkLabel(
            row,
            text=size_str,
            font=ctk.CTkFont(size=10),
            text_color="#8B949E",
            width=80,
        ).pack(side="left")

        # action buttons
        btn_frame = ctk.CTkFrame(row, fg_color="transparent")
        btn_frame.pack(side="right", padx=8)

        ctk.CTkButton(
            btn_frame,
            text="Trust",
            width=54,
            height=26,
            corner_radius=4,
            fg_color="#0A2D1A",
            hover_color="#0F4026",
            text_color=config.COLOR_LOW,
            font=ctk.CTkFont(size=10),
            command=lambda f=entry["filepath"]: self._trust(f),
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            btn_frame,
            text="Remove",
            width=60,
            height=26,
            corner_radius=4,
            fg_color="#2D1515",
            hover_color="#4A1F1F",
            text_color=config.COLOR_CRITICAL,
            font=ctk.CTkFont(size=10),
            command=lambda f=entry["filepath"]: self._remove(f),
        ).pack(side="left", padx=2)

    def _trust(self, filepath: str):
        trust_file(filepath)
        log.info(f"Trusted — {filepath}")
        self.refresh()

    def _remove(self, filepath: str):
        delete_file(filepath)
        log.info(f"Removed from baseline — {filepath}")
        self.refresh()

    def _rebuild(self):
        """Rebuild baseline in background thread."""
        self.progress_bar.pack(fill="x", pady=(4, 0))
        self.progress_label.pack(anchor="w")
        self.progress_bar.set(0)
        self.progress_label.configure(text="Starting baseline rebuild...")

        def run():
            def cb(current, total, filepath):
                if total > 0:
                    progress = current / total
                    short    = filepath
                    if len(short) > 50:
                        short = "..." + short[-47:]
                    self.after(0, lambda p=progress, f=short: (
                        self.progress_bar.set(p),
                        self.progress_label.configure(text=f)
                    ))

            build_baseline(callback=cb)
            self.after(0, self._rebuild_done)

        threading.Thread(target=run, daemon=True).start()

    def _rebuild_done(self):
        self.progress_label.configure(text="Baseline rebuild complete")
        self.progress_bar.set(1.0)
        self.refresh()
        if self.app and self.app.sidebar:
            self.app.sidebar.set_files_count(get_total_count())
        self.after(3000, lambda: (
            self.progress_bar.pack_forget(),
            self.progress_label.pack_forget(),
        ))