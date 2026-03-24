# ============================================================
# SysVigilant — System Tray
# Minimizes to system tray, shows alert state
# ============================================================

import threading
import config
from utils.logger import get_logger

log = get_logger("tray")


class SystemTray:
    """
    System tray icon manager.
    Shows normal or alert state icon in OS tray.
    """

    def __init__(self, app):
        self.app     = app
        self.icon    = None
        self.running = False

    def start(self):
        """Start system tray in background thread."""
        try:
            import pystray
            from PIL import Image, ImageDraw

            # create tray icon image
            icon_img = self._create_icon_image("#00B4D8")

            menu = pystray.Menu(
                pystray.MenuItem("Show SysVigilant", self._show),
                pystray.MenuItem("Hide",             self._hide),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Exit",             self._exit),
            )

            self.icon = pystray.Icon(
                name="SysVigilant",
                icon=icon_img,
                title="SysVigilant - File Integrity Monitor",
                menu=menu,
            )

            self.running = True
            thread = threading.Thread(
                target=self.icon.run,
                daemon=True,
                name="SystemTray"
            )
            thread.start()
            log.info("System tray started")

        except Exception as e:
            log.warning(f"System tray unavailable — {e}")

    def _create_icon_image(self, color: str):
        """Create a simple colored square icon."""
        try:
            from PIL import Image, ImageDraw
            img  = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            # draw shield-like shape
            draw.rounded_rectangle([8, 4, 56, 56], radius=10, fill=color)
            draw.rectangle([24, 20, 40, 44], fill="#0D1117")
            return img
        except Exception:
            return None

    def set_alert_state(self, has_alerts: bool):
        """Switch tray icon to red when alerts are active."""
        if not self.icon:
            return
        try:
            color    = config.COLOR_CRITICAL if has_alerts else config.COLOR_PRIMARY
            new_icon = self._create_icon_image(color)
            if new_icon:
                self.icon.icon = new_icon
        except Exception as e:
            log.warning(f"Tray icon update failed — {e}")

    def _show(self, icon=None, item=None):
        try:
            self.app.after(0, self.app.deiconify)
            self.app.after(0, self.app.lift)
        except Exception:
            pass

    def _hide(self, icon=None, item=None):
        try:
            self.app.after(0, self.app.iconify)
        except Exception:
            pass

    def _exit(self, icon=None, item=None):
        try:
            if self.icon:
                self.icon.stop()
            self.app.after(0, self.app.on_closing)
        except Exception:
            pass

    def stop(self):
        try:
            if self.icon:
                self.icon.stop()
            self.running = False
        except Exception:
            pass