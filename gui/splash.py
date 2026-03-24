# ============================================================
# SysVigilant — Splash Screen
# Shows on startup while baseline loads
# ============================================================

import customtkinter as ctk
import threading
import config
from utils.logger import get_logger

log = get_logger("splash")


class SplashScreen(ctk.CTkToplevel):
    """
    Startup splash screen.
    Shows logo, app name, version, and loading progress.
    """

    def __init__(self, parent, on_complete=None):
        super().__init__(parent)
        self.on_complete = on_complete

        # ── Window setup ────────────────────────────────────
        self.title("")
        self.geometry("500x320")
        self.resizable(False, False)
        self.overrideredirect(True)       # no titlebar
        self.configure(fg_color=config.COLOR_BG)

        # center on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - 500) // 2
        y = (self.winfo_screenheight() - 320) // 2
        self.geometry(f"500x320+{x}+{y}")

        self._build_ui()
        self.lift()
        self.focus_force()

    def _build_ui(self):
        """Build splash screen layout."""

        # ── Logo placeholder (shield icon text) ─────────────
        ctk.CTkLabel(
            self,
            text="🛡",
            font=ctk.CTkFont(size=64),
            text_color=config.COLOR_PRIMARY,
        ).pack(pady=(40, 0))

        # ── App name ────────────────────────────────────────
        ctk.CTkLabel(
            self,
            text=config.APP_NAME,
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=config.COLOR_TEXT,
        ).pack(pady=(8, 0))

        # ── Tagline ─────────────────────────────────────────
        ctk.CTkLabel(
            self,
            text="File Integrity Monitor",
            font=ctk.CTkFont(size=13),
            text_color="#8B949E",
        ).pack(pady=(2, 0))

        # ── Version ─────────────────────────────────────────
        ctk.CTkLabel(
            self,
            text=f"v{config.APP_VERSION}",
            font=ctk.CTkFont(size=11),
            text_color="#484F58",
        ).pack(pady=(2, 0))

        # ── Progress bar ────────────────────────────────────
        self.progress = ctk.CTkProgressBar(
            self,
            width=380,
            height=6,
            corner_radius=3,
            fg_color="#21262D",
            progress_color=config.COLOR_PRIMARY,
        )
        self.progress.pack(pady=(24, 0))
        self.progress.set(0)

        # ── Status label ────────────────────────────────────
        self.status_label = ctk.CTkLabel(
            self,
            text="Initializing...",
            font=ctk.CTkFont(size=11),
            text_color="#8B949E",
        )
        self.status_label.pack(pady=(8, 0))

        # ── Author ──────────────────────────────────────────
        ctk.CTkLabel(
            self,
            text=f"by {config.APP_AUTHOR}",
            font=ctk.CTkFont(size=10),
            text_color="#484F58",
        ).pack(side="bottom", pady=12)

    def update_progress(self, value: float, message: str = ""):
        """
        Update progress bar and status.
        value: 0.0 to 1.0
        """
        try:
            self.progress.set(value)
            if message:
                # truncate long paths
                if len(message) > 55:
                    message = "..." + message[-52:]
                self.status_label.configure(text=message)
            self.update_idletasks()
        except Exception:
            pass

    def finish(self):
        """Close splash and call on_complete callback."""
        self.update_progress(1.0, "Ready!")
        self.after(600, self._close)

    def _close(self):
        try:
            self.destroy()
        except Exception:
            pass
        if self.on_complete:
            self.on_complete()