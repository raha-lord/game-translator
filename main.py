"""
Game Translator - Main Entry Point

Desktop application for real-time game text translation.
Captures screen, performs OCR, translates text, and saves results with coordinates.
"""
import sys
import os

# Add error handling for imports
try:
    import config
    from utils.logger import setup_root_logger

    # Setup logging
    logger = setup_root_logger()

except Exception as e:
    # If logging fails, print to console
    print(f"ERROR: Failed to initialize logging: {e}")
    print(f"Current directory: {os.getcwd()}")
    print(f"Python path: {sys.path}")
    input("Press Enter to exit...")
    sys.exit(1)


def main():
    """Main application entry point."""
    try:
        logger.info("Game Translator - Starting...")

        # Ensure required directories exist
        config.ensure_directories()

        # Launch GUI
        from PyQt5.QtWidgets import QApplication
        from gui.main_window import MainWindow

        app = QApplication(sys.argv)
        window = MainWindow()
        window.show()

        logger.info("GUI started")

        sys.exit(app.exec_())

    except Exception as e:
        logger.error("❌ FATAL ERROR")
        logger.error(f"Error: {e}", exc_info=True)

        # Pause so user can see the error
        print("\n" + "="*60)
        print("FATAL ERROR - See logs/app.log for details")
        print("="*60)
        input("Press Enter to exit...")
        sys.exit(1)


if __name__ == "__main__":
    main()
