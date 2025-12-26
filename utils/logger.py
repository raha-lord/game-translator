"""
Logging module for Game Translator.
Provides configured logger with file rotation and console output.
"""
import logging
import os
from logging.handlers import RotatingFileHandler
import config


def get_logger(name: str, console_output: bool = True) -> logging.Logger:
    """
    Get a configured logger instance.

    Args:
        name: Logger name (typically __name__ of the calling module)
        console_output: Whether to output logs to console (default: True)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger

    # Set log level from config
    log_level = getattr(logging, config.LOG_LEVEL.upper(), logging.INFO)
    logger.setLevel(log_level)

    # Ensure logs directory exists
    config.ensure_directories()

    # Create log file path
    log_file = os.path.join(config.LOGS_DIR, 'app.log')

    # File handler with rotation
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=config.LOG_MAX_SIZE_MB * 1024 * 1024,  # Convert MB to bytes
        backupCount=config.LOG_BACKUP_COUNT,
        encoding='utf-8'
    )
    file_handler.setLevel(log_level)

    # Console handler (optional)
    if console_output:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)

        # Console format (simpler)
        console_format = logging.Formatter(
            '[%(levelname)s] %(name)s - %(message)s'
        )
        console_handler.setFormatter(console_format)
        logger.addHandler(console_handler)

    # File format (more detailed)
    file_format = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_format)
    logger.addHandler(file_handler)

    return logger


def setup_root_logger():
    """Setup the root logger for the application."""
    root_logger = get_logger('GameTranslator')
    root_logger.info("="*60)
    root_logger.info("Game Translator Application Started")
    root_logger.info("="*60)
    return root_logger
