"""
Game Translator - Main Entry Point

Desktop application for real-time game text translation.
Captures screen, performs OCR, translates text, and saves results with coordinates.
"""
import sys
import config
from utils.logger import setup_root_logger

# Setup logging
logger = setup_root_logger()


def main():
    """Main application entry point."""
    try:
        logger.info("Initializing Game Translator...")

        # Ensure required directories exist
        config.ensure_directories()
        logger.info(f"Output directory: {config.OUTPUT_DIR}")
        logger.info(f"Logs directory: {config.LOGS_DIR}")

        # TODO: Initialize GUI
        logger.info("GUI initialization will be implemented in next steps")

        # TODO: Initialize core components
        logger.info("Core components initialization will be implemented in next steps")

        logger.info("Game Translator initialized successfully")
        logger.info("Press Ctrl+C to exit")

        # Keep application running
        while True:
            pass

    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
