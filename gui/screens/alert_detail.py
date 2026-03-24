# ============================================================
# SysVigilant — Alert Detail Window
# Full information popup for a single alert
# ============================================================

import customtkinter as ctk
import config
from utils.logger import get_logger
from utils.time_utils import format_timestamp
from gui.components.severity_badge import get_severity_color
from database.alerts import acknowledge_alert

log = get_logger("alert_detail")


class AlertDetailWindow(ctk.CTkToplevel):
    """Popup window showing full alert details."""

    def __init__(self, parent, alert: dict):
        super().__init__(parent)
        self.alert = alert

        self.title("Alert Detail")
        self.geometry("720x580")
        self.minsize(600, 480)
        self.configure(fg_color=config.COLOR_BG)
        self.grab_set()

        # center
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - 720) // 2
        y = (self.winfo_screenheight() - 580) // 2
        self.geometry(f"+{x}+{y}")

        self._build_ui()

    def _build_ui(self):
        sev       = self.alert.get("severity", "LOW")
        sev_color = get_severity_color(sev)

        # ── Top severity bar ─────────────────────────────────
        top_bar = ctk.CTkFrame(
            self, height=6, corner_radius=0, fg_color=sev_color
        )
        top_bar.pack(fill="x")

        # ── Header ───────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=config.COLOR_CARD, corner_radius=0)
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text=f"{sev}  —  {self.alert.get('event_type', '')}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=sev_color,
        ).pack(anchor="w", padx=20, pady=(14, 2))

        ctk.CTkLabel(
            header,
            text=self.alert.get("filepath", ""),
            font=ctk.CTkFont(size=12),
            text_color=config.COLOR_TEXT,
            wraplength=660,
            justify="left",
        ).pack(anchor="w", padx=20, pady=(0, 14))

        # ── Scrollable body ──────────────────────────────────
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=config.COLOR_BG,
            scrollbar_button_color="#30363D",
        )
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        # ── Info grid ────────────────────────────────────────
        grid = ctk.CTkFrame(scroll, fg_color=config.COLOR_CARD, corner_radius=8)
        grid.pack(fill="x", padx=20, pady=(16, 8))

        fields = [
            ("Timestamp",    format_timestamp(self.alert.get("timestamp", ""))),
            ("Event Type",   self.alert.get("event_type", "")),
            ("Severity",     sev),
            ("File Owner",   self.alert.get("owner", "unknown")),
            ("Process",      self.alert.get("process_name", "unknown")),
            ("PID",          str(self.alert.get("process_pid", 0))),
            ("File Size",    f"{self.alert.get('file_size', 0):,} bytes"),
            ("MITRE ID",     self.alert.get("mitre_id", "")),
            ("MITRE Name",   self.alert.get("mitre_name", "")),
        ]

        for i, (label, value) in enumerate(fields):
            bg = "#161B22" if i % 2 == 0 else config.COLOR_CARD
            row = ctk.CTkFrame(grid, fg_color=bg, corner_radius=0, height=34)
            row.pack(fill="x")
            row.pack_propagate(False)

            ctk.CTkLabel(
                row,
                text=label,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#8B949E",
                width=120,
                anchor="w",
            ).pack(side="left", padx=16)

            ctk.CTkLabel(
                row,
                text=value,
                font=ctk.CTkFont(size=11),
                text_color=config.COLOR_TEXT,
                anchor="w",
            ).pack(side="left", padx=8)

        # ── Hashes ───────────────────────────────────────────
        hash_frame = ctk.CTkFrame(
            scroll, fg_color=config.COLOR_CARD, corner_radius=8
        )
        hash_frame.pack(fill="x", padx=20, pady=8)

        ctk.CTkLabel(
            hash_frame,
            text="HASH COMPARISON",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color="#484F58",
        ).pack(anchor="w", padx=16, pady=(12, 4))

        for label, key in [("Before", "hash_before"), ("After", "hash_after")]:
            h_row = ctk.CTkFrame(hash_frame, fg_color="transparent")
            h_row.pack(fill="x", padx=16, pady=2)

            ctk.CTkLabel(
                h_row,
                text=f"{label}:",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#8B949E",
                width=50,
                anchor="w",
            ).pack(side="left")

            hash_val = self.alert.get(key, "") or "—"
            ctk.CTkLabel(
                h_row,
                text=hash_val,
                font=ctk.CTkFont(family="monospace", size=10),
                text_color=config.COLOR_PRIMARY if hash_val != "—" else "#484F58",
                anchor="w",
            ).pack(side="left", padx=8)

        ctk.CTkFrame(
            hash_frame, height=12, fg_color="transparent"
        ).pack()

        # ── VT Result ────────────────────────────────────────
        vt = self.alert.get("vt_result", -1)
        if vt >= 0:
            from intelligence.virustotal import get_vt_badge, get_vt_color
            vt_frame = ctk.CTkFrame(
                scroll, fg_color=config.COLOR_CARD, corner_radius=8
            )
            vt_frame.pack(fill="x", padx=20, pady=8)

            ctk.CTkLabel(
                vt_frame,
                text="VIRUSTOTAL",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#484F58",
            ).pack(anchor="w", padx=16, pady=(12, 4))

            ctk.CTkLabel(
                vt_frame,
                text=get_vt_badge(vt),
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=get_vt_color(vt),
            ).pack(anchor="w", padx=16, pady=(0, 12))

        # ── Diff ─────────────────────────────────────────────
        diff = self.alert.get("diff_content", "")
        if diff:
            diff_frame = ctk.CTkFrame(
                scroll, fg_color=config.COLOR_CARD, corner_radius=8
            )
            diff_frame.pack(fill="x", padx=20, pady=8)

            ctk.CTkLabel(
                diff_frame,
                text="FILE DIFF",
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color="#484F58",
            ).pack(anchor="w", padx=16, pady=(12, 4))

            diff_text = ctk.CTkTextbox(
                diff_frame,
                height=140,
                font=ctk.CTkFont(family="monospace", size=10),
                fg_color="#0D1117",
                text_color=config.COLOR_TEXT,
                corner_radius=6,
            )
            diff_text.pack(fill="x", padx=16, pady=(0, 12))
            diff_text.insert("1.0", diff)
            diff_text.configure(state="disabled")

        # ── Bottom buttons ────────────────────────────────────
        btn_row = ctk.CTkFrame(self, fg_color=config.COLOR_CARD, corner_radius=0)
        btn_row.pack(fill="x", side="bottom")

        ctk.CTkButton(
            btn_row,
            text="Acknowledge",
            width=130,
            height=34,
            corner_radius=6,
            fg_color="#21262D",
            hover_color="#30363D",
            text_color=config.COLOR_TEXT,
            font=ctk.CTkFont(size=12),
            command=self._acknowledge,
        ).pack(side="left", padx=16, pady=10)

        ctk.CTkButton(
            btn_row,
            text="Close",
            width=90,
            height=34,
            corner_radius=6,
            fg_color=config.COLOR_PRIMARY,
            hover_color=config.COLOR_ACCENT,
            text_color="white",
            font=ctk.CTkFont(size=12),
            command=self.destroy,
        ).pack(side="right", padx=16, pady=10)

    def _acknowledge(self):
        try:
            acknowledge_alert(self.alert["id"])
            log.info(f"Alert {self.alert['id']} acknowledged")
            self.destroy()
        except Exception as e:
            log.error(f"Acknowledge error — {e}")