# ============================================================
# SysVigilant — Entry Point
# Run this file to launch the application
# ============================================================

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk
import config
from utils.logger import get_logger

log = get_logger("main")


def main():
    log.info(f"Starting {config.APP_NAME} v{config.APP_VERSION}")
    log.info(f"Author: {config.APP_AUTHOR}")

    ctk.set_appearance_mode(config.THEME)
    ctk.set_default_color_theme("blue")

    from gui.app import SysVigilantApp
    app = SysVigilantApp()

    try:
        from gui.tray import SystemTray
        tray = SystemTray(app)
        tray.start()
        app.tray = tray
    except Exception as e:
        log.warning(f"Tray not available - {e}")

    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    log.info("Application window ready")

    try:
        app.mainloop()
    except KeyboardInterrupt:
        log.info("Interrupted by user")
    except Exception as e:
        log.error(f"App error - {e}")
    finally:
        try:
            app.stop_engine()
        except Exception:
            pass
        log.info("SysVigilant exited cleanly")


if __name__ == "__main__":
    main()