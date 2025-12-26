"""
Configuration settings for Game Translator.
"""
import os

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output", "translations")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Hotkeys
DEFAULT_HOTKEY = 'F9'
TOGGLE_APP_HOTKEY = 'F10'

# OCR Settings
OCR_LANGUAGE = 'en'  # Default OCR language
OCR_AUTO_DETECT_LANGUAGE = True
OCR_CONFIDENCE_THRESHOLD = 0.6
OCR_PREPROCESSING_PRESET = 'game'  # 'game', 'text', 'subtitle'
OCR_QUALITY_MODE = 'normal'  # 'fast', 'normal', 'quality'

# Translation Settings
TRANSLATION_SOURCE = 'en'
TRANSLATION_TARGET = 'ru'
TRANSLATION_AUTO_DETECT = True
TRANSLATION_SERVICE = 'google'  # 'google', 'mymemory', etc.

# Filtering Settings
MIN_TEXT_LENGTH = 3
MIN_CONFIDENCE = 0.6
FILTER_UI_ELEMENTS = True
TRANSLATE_MISSIONS_ONLY = False
INCLUDE_SUBTITLES = True

# Display Settings
OVERLAY_OPACITY = 0.8
SHOW_NOTIFICATIONS = True
NOTIFICATION_DURATION = 3  # seconds
AUTO_OPEN_RESULTS = True

# Performance Settings
SCREEN_RESIZE_MODE = 'fast'  # 'fast' (1280x720), 'normal' (1920x1080), 'quality' (no resize)
MAX_SCREEN_WIDTH = 1280  # Reduced for faster OCR
MAX_SCREEN_HEIGHT = 720  # Reduced for faster OCR
CACHE_SIZE = 1000  # Maximum number of cached translations
CLEANUP_FILES_DAYS = 30  # Auto-delete files older than N days

# Output Settings
SAVE_JSON = True
SAVE_SCREENSHOTS = False

# Logging Settings
LOG_LEVEL = 'DEBUG'  # DEBUG, INFO, WARNING, ERROR
LOG_MAX_SIZE_MB = 10
LOG_BACKUP_COUNT = 5

# GUI Settings
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
THEME = 'light'  # 'light', 'dark', 'system'


def get_screen_resize_dimensions():
    """Get max width/height based on resize mode."""
    if SCREEN_RESIZE_MODE == 'fast':
        return 1280, 720
    elif SCREEN_RESIZE_MODE == 'normal':
        return 1920, 1080
    else:  # quality
        return None, None  # No resize


def ensure_directories():
    """Create necessary directories if they don't exist."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(LOGS_DIR, exist_ok=True)
