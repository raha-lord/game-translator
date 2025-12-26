"""
Hotkey Manager for Game Translator.
Handles global keyboard shortcuts using keyboard library.
"""
import keyboard
import ctypes
import sys
from utils.logger import get_logger

logger = get_logger(__name__)


def is_admin():
    """Check if the application is running with administrator privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


class HotkeyManager:
    """Manages global hotkeys for the application."""

    def __init__(self):
        """Initialize hotkey manager."""
        self.hotkeys = {}
        self.enabled = False
        self.has_admin = is_admin()

        if not self.has_admin:
            logger.warning("Application not running as administrator - global hotkeys may not work")

    def register(self, hotkey: str, callback):
        """
        Register a global hotkey.

        Args:
            hotkey: Key combination (e.g., 'F9', 'ctrl+shift+t')
            callback: Function to call when hotkey is pressed
        """
        try:
            # Check admin rights
            if not self.has_admin:
                raise PermissionError(
                    "Для работы глобальных горячих клавиш требуются права администратора.\n"
                    "Запустите приложение от имени администратора."
                )

            # Unregister if already exists
            if hotkey in self.hotkeys:
                keyboard.remove_hotkey(hotkey)

            # Register new hotkey - suppress=False allows it to work globally
            keyboard.add_hotkey(hotkey, callback, suppress=False)
            self.hotkeys[hotkey] = callback
            logger.info(f"Registered global hotkey: {hotkey}")

        except Exception as e:
            logger.error(f"Failed to register hotkey {hotkey}: {e}")
            raise

    def unregister(self, hotkey: str):
        """
        Unregister a hotkey.

        Args:
            hotkey: Key combination to unregister
        """
        try:
            if hotkey in self.hotkeys:
                keyboard.remove_hotkey(hotkey)
                del self.hotkeys[hotkey]
                logger.info(f"Unregistered hotkey: {hotkey}")
        except Exception as e:
            logger.error(f"Failed to unregister hotkey {hotkey}: {e}")

    def unregister_all(self):
        """Unregister all hotkeys."""
        for hotkey in list(self.hotkeys.keys()):
            self.unregister(hotkey)

    def enable(self):
        """Enable hotkey processing."""
        self.enabled = True
        logger.info("Hotkeys enabled")

    def disable(self):
        """Disable hotkey processing."""
        self.enabled = False
        logger.info("Hotkeys disabled")
