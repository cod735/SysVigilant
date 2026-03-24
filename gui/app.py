# ============================================================
# SysVigilant — Main Application Window
# ============================================================

import customtkinter as ctk
import threading
import os
import config

from utils.logger import get_logger
from database.db import initialize_db
from database.baseline_db import get_total_count
from database.alerts import get_today_count

from gui.splash import SplashScreen
from gui.components.sidebar import Sidebar
from gui.components.titlebar import TitleBar

log = get_logger("app")


class SysVigilantApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title(config.APP_NAME)
        self.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.minsize(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT)
        self.configure(fg_color=config.COLOR_BG)

        self.update_idletasks()
        x = (self.winfo_screenwidth()  - config.WINDOW_WIDTH)  // 2
        y = (self.winfo_screenheight() - config.WINDOW_HEIGHT) // 2
        self.geometry(f"+{x}+{y}")

        self.monitor        = None
        self.scanner        = None
        self.tamper         = None
        self.vt_queue       = None
        self.tray           = None
        self.current_screen = None
        self._screens       = {}

        initialize_db()
        self._build_layout()
        self.after(100, self._show_splash)

    def _build_layout(self):

        self.titlebar = TitleBar(self, window=self)
        self.titlebar.pack(fill="x", side="top")

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True)

        self.sidebar = Sidebar(body, navigate_callback=self.navigate)
        self.sidebar.pack(fill="y", side="left")

        ctk.CTkFrame(
            body, width=1, fg_color="#21262D"
        ).pack(fill="y", side="left")

        self.content = ctk.CTkFrame(body, fg_color=config.COLOR_BG)
        self.content.pack(fill="both", expand=True, side="left")

    def _show_splash(self):
        self.splash = SplashScreen(self, on_complete=self._on_splash_done)
        self.splash.update_progress(0.1, "Initializing database...")
        self.after(300,  lambda: self.splash.update_progress(0.3, "Loading baseline..."))
        self.after(600,  lambda: self.splash.update_progress(0.6, "Starting monitor..."))
        self.after(900,  lambda: self.splash.update_progress(0.85, "Building dashboard..."))
        self.after(1200, lambda: self.splash.finish())

    def _on_splash_done(self):
        self._start_engine()
        self.navigate("dashboard")
        self._refresh_titlebar()

    def _start_engine(self):
        try:
            from core.monitor import FileMonitor
            from core.scanner import PollingScanner
            from core.tamper import TamperProtection
            from intelligence.virustotal import VTQueue
            from api.routes import start_api

            self.monitor  = FileMonitor(alert_callback=self._on_alert)
            self.scanner  = PollingScanner(alert_callback=self._on_alert)
            self.tamper   = TamperProtection(
                base_dir=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                alert_callback=self._on_alert
            )
            self.vt_queue = VTQueue(result_callback=self._on_vt_result)

            if config.MONITOR_ON_STARTUP:
                self.monitor.start()
                self.scanner.start()
                self.tamper.start()
                self.vt_queue.start()
                self.sidebar.set_monitor_status(True)

            start_api()

            count = get_total_count()
            self.sidebar.set_files_count(count)
            log.info("All engines started")

        except Exception as e:
            log.error(f"Engine start error — {e}")

    def _on_alert(self, alert: dict):
        """Called from background thread — safely schedule GUI update."""
        try:
            self.after(0, self._safe_refresh)
        except RuntimeError:
            pass

    def _safe_refresh(self):
        """Always runs in main thread — safe to update GUI."""
        try:
            self._refresh_titlebar()
            screen = self._screens.get(self.current_screen)
            if screen and hasattr(screen, "refresh"):
                screen.refresh()
        except Exception as e:
            log.error(f"Safe refresh error — {e}")

    def _on_vt_result(self, alert_id: int, malicious: int):
        try:
            self.after(0, self._safe_refresh)
        except RuntimeError:
            pass

    def _refresh_titlebar(self):
        try:
            count = get_today_count()
            self.titlebar.set_alert_count(count)
        except Exception:
            pass

    def navigate(self, screen_key: str):
        if self.current_screen == screen_key:
            return

        for widget in self.content.winfo_children():
            widget.destroy()

        screen = self._load_screen(screen_key)
        if screen:
            screen.pack(fill="both", expand=True)
            self.current_screen = screen_key
            self.sidebar._set_active(screen_key)
            log.info(f"Navigated to — {screen_key}")

    def _load_screen(self, key: str):
        try:
            if key in ("dashboard", "alerts"):
                from gui.screens.dashboard import DashboardScreen
                screen = DashboardScreen(self.content, app=self)

            elif key == "baseline":
                from gui.screens.baseline_manager import BaselineScreen
                screen = BaselineScreen(self.content, app=self)

            elif key == "settings":
                from gui.screens.settings import SettingsScreen
                screen = SettingsScreen(self.content, app=self)

            elif key == "about":
                from gui.screens.about import AboutScreen
                screen = AboutScreen(self.content, app=self)

            else:
                return None

            self._screens[key] = screen
            return screen

        except Exception as e:
            log.error(f"Screen load error [{key}] — {e}")
            return None

    def stop_engine(self):
        try:
            if self.monitor:  self.monitor.stop()
            if self.scanner:  self.scanner.stop()
            if self.tamper:   self.tamper.stop()
            if self.vt_queue: self.vt_queue.stop()
            log.info("All engines stopped")
        except Exception as e:
            log.error(f"Engine stop error — {e}")

    def on_closing(self):
        self.stop_engine()
        self.quit()