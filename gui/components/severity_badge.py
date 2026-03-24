# ============================================================
# SysVigilant — Severity Badge Component
# Colored label showing alert severity level
# ============================================================

import customtkinter as ctk
import config

SEVERITY_COLORS = {
    "CRITICAL": config.COLOR_CRITICAL,
    "HIGH":     config.COLOR_HIGH,
    "MEDIUM":   config.COLOR_MEDIUM,
    "LOW":      config.COLOR_LOW,
}

SEVERITY_BG = {
    "CRITICAL": "#2D1515",
    "HIGH":     "#2D1F0A",
    "MEDIUM":   "#2D2800",
    "LOW":      "#0A2D1A",
}


class SeverityBadge(ctk.CTkLabel):
    """Colored severity badge label."""

    def __init__(self, parent, severity: str = "LOW", **kwargs):
        color    = SEVERITY_COLORS.get(severity, config.COLOR_TEXT)
        super().__init__(
            parent,
            text=severity,
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=color,
            fg_color=SEVERITY_BG.get(severity, "#1C2128"),
            corner_radius=4,
            width=70,
            height=22,
            **kwargs
        )

    def set_severity(self, severity: str):
        color = SEVERITY_COLORS.get(severity, config.COLOR_TEXT)
        bg    = SEVERITY_BG.get(severity, "#1C2128")
        self.configure(
            text=severity,
            text_color=color,
            fg_color=bg,
        )


def get_severity_color(severity: str) -> str:
    """Returns color hex for a severity level."""
    return SEVERITY_COLORS.get(severity, config.COLOR_TEXT)