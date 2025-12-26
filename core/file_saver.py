"""
File saver module for Game Translator.
Handles saving translation sessions to JSON and CSV formats.
"""
import json
import csv
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from utils.logger import get_logger
import config

logger = get_logger(__name__)


class FileSaver:
    """Handles saving and loading translation session data."""

    def __init__(self, output_dir: str = None):
        """
        Initialize FileSaver.

        Args:
            output_dir: Directory for output files (default: from config)
        """
        self.output_dir = output_dir or config.OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)
        logger.info(f"FileSaver initialized: {self.output_dir}")

    def save_translation_session(
        self,
        data: Dict,
        filename: Optional[str] = None
    ) -> str:
        """
        Save translation session to JSON file.

        Args:
            data: Session data dict with structure:
                {
                    "timestamp": "2024-12-26T15:30:45",
                    "screen_resolution": {"width": 1920, "height": 1080},
                    "scale_factor": 1.0,
                    "detected_texts": [
                        {
                            "id": 1,
                            "original": "text",
                            "translation": "перевод",
                            "bbox": {"x": 100, "y": 50, "width": 800, "height": 60},
                            "confidence": 0.95,
                            "from_cache": False,
                            "priority": 10
                        }
                    ],
                    "total_texts_found": 15,
                    "total_texts_filtered": 8,
                    "total_texts_translated": 8,
                    "processing_time_ms": 1250
                }
            filename: Optional custom filename (without path)

        Returns:
            Full path to saved file
        """
        try:
            # Generate filename if not provided
            if not filename:
                timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                filename = f"translation_{timestamp}.json"

            filepath = os.path.join(self.output_dir, filename)

            # Ensure data has timestamp
            if "timestamp" not in data:
                data["timestamp"] = datetime.now().isoformat()

            # Save to JSON
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            logger.info(f"Session saved: {filepath}")
            logger.debug(f"  Texts translated: {data.get('total_texts_translated', 0)}")

            return filepath

        except Exception as e:
            logger.error(f"Failed to save session: {e}")
            raise

    def load_translation_session(self, filepath: str) -> Dict:
        """
        Load translation session from JSON file.

        Args:
            filepath: Path to JSON file

        Returns:
            Session data dict

        Raises:
            FileNotFoundError: If file doesn't exist
            JSONDecodeError: If file is not valid JSON
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            logger.info(f"Session loaded: {filepath}")
            return data

        except FileNotFoundError:
            logger.error(f"Session file not found: {filepath}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in file {filepath}: {e}")
            raise

    def get_all_sessions(self, limit: int = 10) -> List[Dict]:
        """
        Get list of recent translation sessions.

        Args:
            limit: Maximum number of sessions to return (default: 10)

        Returns:
            List of session metadata dicts:
            [
                {
                    "filepath": "path/to/file.json",
                    "filename": "translation_2024-12-26_15-30-45.json",
                    "timestamp": "2024-12-26T15:30:45",
                    "texts_count": 8,
                    "file_size": 12345
                },
                ...
            ]
        """
        try:
            sessions = []

            # Get all JSON files
            for filename in os.listdir(self.output_dir):
                if not filename.endswith('.json'):
                    continue

                filepath = os.path.join(self.output_dir, filename)

                try:
                    # Get file stats
                    stat = os.stat(filepath)
                    file_size = stat.st_size
                    modified_time = datetime.fromtimestamp(stat.st_mtime)

                    # Try to load and get metadata
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)

                    sessions.append({
                        "filepath": filepath,
                        "filename": filename,
                        "timestamp": data.get("timestamp", modified_time.isoformat()),
                        "texts_count": data.get("total_texts_translated", 0),
                        "file_size": file_size
                    })

                except Exception as e:
                    logger.warning(f"Failed to read session file {filename}: {e}")
                    continue

            # Sort by timestamp (newest first)
            sessions.sort(key=lambda x: x["timestamp"], reverse=True)

            # Limit results
            sessions = sessions[:limit]

            logger.debug(f"Found {len(sessions)} recent sessions")
            return sessions

        except Exception as e:
            logger.error(f"Failed to get sessions list: {e}")
            return []

    def export_to_csv(self, session_data: Dict, filepath: str) -> bool:
        """
        Export translation session to CSV format.

        Args:
            session_data: Session data dict
            filepath: Path to save CSV file

        Returns:
            True if successful, False otherwise
        """
        try:
            detected_texts = session_data.get("detected_texts", [])

            if not detected_texts:
                logger.warning("No texts to export to CSV")
                return False

            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                fieldnames = [
                    'id', 'original', 'translation',
                    'x', 'y', 'width', 'height',
                    'confidence', 'from_cache'
                ]
                writer = csv.DictWriter(f, fieldnames=fieldnames)

                writer.writeheader()

                for text_data in detected_texts:
                    bbox = text_data.get('bbox', {})
                    writer.writerow({
                        'id': text_data.get('id', ''),
                        'original': text_data.get('original', ''),
                        'translation': text_data.get('translation', ''),
                        'x': bbox.get('x', 0),
                        'y': bbox.get('y', 0),
                        'width': bbox.get('width', 0),
                        'height': bbox.get('height', 0),
                        'confidence': text_data.get('confidence', 0),
                        'from_cache': text_data.get('from_cache', False)
                    })

            logger.info(f"Session exported to CSV: {filepath}")
            return True

        except Exception as e:
            logger.error(f"Failed to export to CSV: {e}")
            return False

    def cleanup_old_files(self, days: int = 7) -> int:
        """
        Delete translation files older than specified days.

        Args:
            days: Files older than this many days will be deleted (default: 7)

        Returns:
            Number of files deleted
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            deleted_count = 0

            for filename in os.listdir(self.output_dir):
                if not filename.endswith('.json'):
                    continue

                filepath = os.path.join(self.output_dir, filename)

                try:
                    # Check file modification time
                    stat = os.stat(filepath)
                    modified_time = datetime.fromtimestamp(stat.st_mtime)

                    if modified_time < cutoff_date:
                        os.remove(filepath)
                        deleted_count += 1
                        logger.debug(f"Deleted old file: {filename}")

                except Exception as e:
                    logger.warning(f"Failed to delete {filename}: {e}")
                    continue

            logger.info(f"Cleanup complete: deleted {deleted_count} files older than {days} days")
            return deleted_count

        except Exception as e:
            logger.error(f"Cleanup failed: {e}")
            return 0
