# ============================================================
# SysVigilant — Dashboard Screen
# ============================================================

import customtkinter as ctk
import config
from utils.logger import get_logger
from utils.time_utils import format_timestamp, now_str
from database.alerts import (
    get_all_alerts, get_today_count,
    get_total_count, get_alerts_by_severity
)
from database.baseline_db import get_total_count as get_baseline_count
from gui.components.stat_box import StatBox
from gui.components.severity_badge import get_severity_color

log = get_logger("dashboard")

AUTO_REFRESH_MS = 10000


class DashboardScreen(ctk.CTkFrame):

    def __init__(self, parent, app, **kwargs):
        super().__init__(
            parent,
            fg_color=config.COLOR_BG,
            corner_radius=0,
            **kwargs
        )
        self.app               = app
        self._after_id         = None
        self._last_alert_count = -1
        self._build_ui()
        self.refresh()
        self._start_auto_refresh()

    def _build_ui(self):

        # ── Header ───────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 0))

        ctk.CTkLabel(
            header,
            text="Dashboard",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=config.COLOR_TEXT,
        ).pack(side="left")

        self.last_updated = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#484F58",
        )
        self.last_updated.pack(side="right", pady=4)

        # ── Stat boxes ───────────────────────────────────────
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=24, pady=(16, 0))

        self.stat_total    = StatBox(stats_frame, "Total Alerts",    accent_color=config.COLOR_PRIMARY)
        self.stat_today    = StatBox(stats_frame, "Alerts Today",    accent_color=config.COLOR_HIGH)
        self.stat_critical = StatBox(stats_frame, "Critical",        accent_color=config.COLOR_CRITICAL)
        self.stat_files    = StatBox(stats_frame, "Files Monitored", accent_color=config.COLOR_LOW)

        for stat in [self.stat_total, self.stat_today, self.stat_critical, self.stat_files]:
            stat.pack(side="left", expand=True, fill="both", padx=6)
            stat.configure(height=90)

        # ── Body ─────────────────────────────────────────────
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24, pady=16)

        # ── Alert feed (left) ─────────────────────────────────
        feed_frame = ctk.CTkFrame(body, fg_color="transparent")
        feed_frame.pack(side="left", fill="both", expand=True)

        feed_header = ctk.CTkFrame(feed_frame, fg_color="transparent")
        feed_header.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            feed_header,
            text="Recent Alerts",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=config.COLOR_TEXT,
        ).pack(side="left")

        ctk.CTkButton(
            feed_header,
            text="Refresh",
            width=80, height=28,
            corner_radius=6,
            font=ctk.CTkFont(size=11),
            fg_color="#21262D",
            hover_color="#30363D",
            text_color=config.COLOR_TEXT,
            command=self.refresh,
        ).pack(side="right")

        self.alert_scroll = ctk.CTkScrollableFrame(
            feed_frame,
            fg_color=config.COLOR_CARD,
            corner_radius=8,
            scrollbar_button_color="#30363D",
            scrollbar_button_hover_color="#484F58",
        )
        self.alert_scroll.pack(fill="both", expand=True)

        # ── Side panel (right) ────────────────────────────────
        side = ctk.CTkFrame(body, width=260, fg_color="transparent")
        side.pack(side="right", fill="y", padx=(16, 0))
        side.pack_propagate(False)

        ctk.CTkLabel(
            side,
            text="Severity Breakdown",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=config.COLOR_TEXT,
        ).pack(anchor="w", pady=(0, 8))

        self.severity_panel = ctk.CTkFrame(
            side, fg_color=config.COLOR_CARD, corner_radius=8
        )
        self.severity_panel.pack(fill="x")

        self._sev_labels = {}
        for sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
            row = ctk.CTkFrame(self.severity_panel, fg_color="transparent", height=36)
            row.pack(fill="x", padx=16, pady=4)
            row.pack_propagate(False)

            ctk.CTkLabel(
                row,
                text=sev,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=get_severity_color(sev),
                width=80, anchor="w",
            ).pack(side="left")

            lbl = ctk.CTkLabel(
                row, text="0",
                font=ctk.CTkFont(size=12),
                text_color=config.COLOR_TEXT,
                anchor="e",
            )
            lbl.pack(side="right")
            self._sev_labels[sev] = lbl

        ctk.CTkLabel(
            side,
            text="Monitor Status",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=config.COLOR_TEXT,
        ).pack(anchor="w", pady=(20, 8))

        status_card = ctk.CTkFrame(
            side, fg_color=config.COLOR_CARD, corner_radius=8
        )
        status_card.pack(fill="x")

        self.monitor_status_lbl = ctk.CTkLabel(
            status_card,
            text="Active",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=config.COLOR_LOW,
        )
        self.monitor_status_lbl.pack(anchor="w", padx=16, pady=(12, 4))

        ctk.CTkLabel(
            status_card,
            text="Event-driven  +  Polling",
            font=ctk.CTkFont(size=10),
            text_color="#484F58",
        ).pack(anchor="w", padx=16, pady=(0, 12))

    # ── Refresh ──────────────────────────────────────────────

    def refresh(self):
        try:
            self._update_stats()
            self._update_severity_breakdown()
            self._update_alert_feed()
            self._update_last_updated()
        except Exception as e:
            log.error(f"Dashboard refresh error — {e}")

    def _update_stats(self):
        total    = get_total_count()
        today    = get_today_count()
        critical = len(get_alerts_by_severity("CRITICAL"))
        files    = get_baseline_count()
        self.stat_total.update_value(str(total))
        self.stat_today.update_value(str(today))
        self.stat_critical.update_value(str(critical))
        self.stat_files.update_value(f"{files:,}")

    def _update_severity_breakdown(self):
        for sev, lbl in self._sev_labels.items():
            count = len(get_alerts_by_severity(sev))
            lbl.configure(text=str(count))

    def _update_alert_feed(self):
        """Only rebuild feed if alert count changed."""
        alerts = get_all_alerts(limit=50)

        if len(alerts) == self._last_alert_count:
            return

        self._last_alert_count = len(alerts)

        for widget in self.alert_scroll.winfo_children():
            widget.destroy()

        if not alerts:
            ctk.CTkLabel(
                self.alert_scroll,
                text="No alerts yet — system is clean",
                font=ctk.CTkFont(size=12),
                text_color="#484F58",
            ).pack(pady=40)
            return

        for alert in alerts:
            self._add_alert_row(alert)

    def _add_alert_row(self, alert: dict):
        sev_color = get_severity_color(alert["severity"])

        row = ctk.CTkFrame(
            self.alert_scroll,
            fg_color="#161B22",
            corner_radius=6,
            height=64,
        )
        row.pack(fill="x", padx=8, pady=3)
        row.pack_propagate(False)

        ctk.CTkFrame(
            row, width=4, corner_radius=0, fg_color=sev_color
        ).pack(side="left", fill="y")

        content = ctk.CTkFrame(row, fg_color="transparent")
        content.pack(side="left", fill="both", expand=True, padx=12, pady=8)

        top = ctk.CTkFrame(content, fg_color="transparent")
        top.pack(fill="x")

        ctk.CTkLabel(
            top,
            text=alert["severity"],
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=sev_color,
            width=65, anchor="w",
        ).pack(side="left")

        ctk.CTkLabel(
            top,
            text=alert["event_type"],
            font=ctk.CTkFont(size=10),
            text_color="#8B949E",
            width=70, anchor="w",
        ).pack(side="left")

        path = alert["filepath"]
        if len(path) > 52:
            path = "..." + path[-49:]

        ctk.CTkLabel(
            top,
            text=path,
            font=ctk.CTkFont(size=11),
            text_color=config.COLOR_TEXT,
            anchor="w",
        ).pack(side="left", fill="x", expand=True)

        bottom = ctk.CTkFrame(content, fg_color="transparent")
        bottom.pack(fill="x", pady=(2, 0))

        ctk.CTkLabel(
            bottom,
            text=format_timestamp(alert["timestamp"]),
            font=ctk.CTkFont(size=10),
            text_color="#484F58",
        ).pack(side="left")

        if alert.get("mitre_id"):
            ctk.CTkLabel(
                bottom,
                text=f"  {alert['mitre_id']}",
                font=ctk.CTkFont(size=10),
                text_color=config.COLOR_ACCENT,
            ).pack(side="left")

        if alert.get("process_name") and alert["process_name"] != "unknown":
            ctk.CTkLabel(
                bottom,
                text=f"  {alert['process_name']}",
                font=ctk.CTkFont(size=10),
                text_color="#484F58",
            ).pack(side="left")

        row.bind("<Button-1>", lambda e, a=alert: self._open_detail(a))
        for child in row.winfo_children():
            child.bind("<Button-1>", lambda e, a=alert: self._open_detail(a))

    def _open_detail(self, alert: dict):
        try:
            from gui.screens.alert_detail import AlertDetailWindow
            AlertDetailWindow(self, alert)
        except Exception as e:
            log.error(f"Alert detail error — {e}")

    def _update_last_updated(self):
        self.last_updated.configure(text=f"Last updated: {now_str()}")

    def _start_auto_refresh(self):
        self._after_id = self.after(AUTO_REFRESH_MS, self._auto_refresh)

    def _auto_refresh(self):
        self.refresh()
        self._after_id = self.after(AUTO_REFRESH_MS, self._auto_refresh)

    def destroy(self):
        if self._after_id:
            self.after_cancel(self._after_id)
        super().destroy()