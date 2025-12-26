"""
OCR Engine module for Game Translator.
Handles text recognition from screenshots using PaddleOCR.
"""
from typing import List, Dict, Optional
from PIL import Image
import numpy as np
import cv2
from utils.logger import get_logger

logger = get_logger(__name__)

# Lazy import for PaddleOCR (heavy library)
_ocr_instance = None


def get_ocr_instance(lang='en'):
    """Get singleton OCR instance (lazy loading)."""
    global _ocr_instance
    if _ocr_instance is None:
        try:
            from paddleocr import PaddleOCR
            import paddle

            # Check if GPU is available
            use_gpu = paddle.device.is_compiled_with_cuda()
            if use_gpu:
                logger.info("GPU detected - using GPU acceleration")
            else:
                logger.info("GPU not available - using CPU")

            _ocr_instance = PaddleOCR(
                use_angle_cls=True,
                lang=lang,
                use_gpu=use_gpu,
                show_log=False
            )
        except Exception as e:
            logger.error(f"Failed to load PaddleOCR: {e}")
            raise
    return _ocr_instance


class OCREngine:
    """Handles OCR text recognition with filtering and preprocessing."""

    def __init__(self, language: str = 'en'):
        """
        Initialize OCR engine.

        Args:
            language: OCR language ('en', 'ch', 'ja', 'ko', etc.)
        """
        self.language = language
        self.ocr = None  # Lazy loading

    def _ensure_ocr_loaded(self):
        """Ensure OCR model is loaded."""
        if self.ocr is None:
            self.ocr = get_ocr_instance(self.language)

    def extract_all_texts(self, image: Image.Image) -> List[Dict]:
        """
        Extract all texts from image with their coordinates.

        Args:
            image: PIL Image to process

        Returns:
            List of dicts with structure:
            [
                {
                    "text": "Mission: Destroy the base",
                    "bbox": {"x": 100, "y": 50, "width": 800, "height": 60},
                    "confidence": 0.95
                },
                ...
            ]
        """
        try:
            self._ensure_ocr_loaded()

            # Convert PIL Image to numpy array
            img_array = np.array(image)

            result = self.ocr.ocr(img_array, cls=True)

            # Parse results
            texts = []

            # PaddleOCR 2.8.1 returns: [[[bbox], (text, confidence)], ...]
            if result and isinstance(result, list) and len(result) > 0:
                first_result = result[0]

                # Check if this is the old format (list of [bbox, (text, conf)])
                if first_result and isinstance(first_result, (list, tuple)):
                    # Fallback to old format
                    for idx, line in enumerate(result[0]):
                        # line structure: [bbox_coords, (text, confidence)]
                        bbox_coords = line[0]  # [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                        text_info = line[1]    # (text, confidence)

                        text = text_info[0]
                        confidence = float(text_info[1])

                        # Calculate bounding box
                        x_coords = [coord[0] for coord in bbox_coords]
                        y_coords = [coord[1] for coord in bbox_coords]

                        x = int(min(x_coords))
                        y = int(min(y_coords))
                        width = int(max(x_coords) - min(x_coords))
                        height = int(max(y_coords) - min(y_coords))

                        texts.append({
                            "text": text,
                            "bbox": {
                                "x": x,
                                "y": y,
                                "width": width,
                                "height": height
                            },
                            "confidence": confidence
                        })

            return texts

        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return []

    def filter_texts(
        self,
        texts: List[Dict],
        min_length: int = 3,
        min_confidence: float = 0.6
    ) -> List[Dict]:
        """
        Filter out unwanted texts (short, low confidence, numbers only, etc.).

        Args:
            texts: List of text dicts from extract_all_texts
            min_length: Minimum text length (default: 3)
            min_confidence: Minimum confidence score (default: 0.6)

        Returns:
            Filtered list of texts
        """
        filtered = []
        removed_count = 0

        for text_data in texts:
            text = text_data["text"]
            confidence = text_data["confidence"]

            # Filter: minimum length
            if len(text) < min_length:
                removed_count += 1
                continue

            # Filter: minimum confidence
            if confidence < min_confidence:
                removed_count += 1
                continue

            # Filter: must contain at least one letter
            if not any(c.isalpha() for c in text):
                removed_count += 1
                continue

            # Filter: remove duplicates
            if any(existing["text"] == text for existing in filtered):
                removed_count += 1
                continue

            filtered.append(text_data)

        return filtered

    def prioritize_texts(self, texts: List[Dict]) -> List[Dict]:
        """
        Sort texts by priority (for future overlay display).

        Priority criteria:
        - Longer texts (20+ chars) = higher priority
        - Texts in upper third of screen = higher priority
        - Larger text (height) = higher priority

        Args:
            texts: List of text dicts

        Returns:
            Sorted list by priority (highest first)
        """
        def calculate_priority(text_data):
            text = text_data["text"]
            bbox = text_data["bbox"]

            priority = 0

            # Long texts (likely missions/dialogues)
            if len(text) >= 20:
                priority += 10
            elif len(text) >= 10:
                priority += 5

            # Position (upper third = likely important)
            # Note: We don't have screen height here, so skip for now
            # Can be improved when we have full context

            # Text size (larger = more important)
            height = bbox["height"]
            if height > 40:
                priority += 5
            elif height > 25:
                priority += 3

            return priority

        sorted_texts = sorted(
            texts,
            key=calculate_priority,
            reverse=True
        )

        return sorted_texts

    def preprocess_image(self, image: Image.Image, preset: str = "game") -> Image.Image:
        """
        Preprocess image to improve OCR accuracy.

        Args:
            image: PIL Image to preprocess
            preset: Preprocessing preset ('game', 'text', 'subtitle')

        Returns:
            Preprocessed PIL Image
        """
        try:
            # Convert to numpy array
            img_array = np.array(image)

            # Convert to grayscale
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

            if preset == "game":
                # Game text: increase contrast, denoise
                # Increase contrast
                gray = cv2.convertScaleAbs(gray, alpha=1.5, beta=10)

                # Denoise
                gray = cv2.fastNlMeansDenoising(gray, h=10)

                # Sharpen
                kernel = np.array([[-1, -1, -1],
                                   [-1,  9, -1],
                                   [-1, -1, -1]])
                gray = cv2.filter2D(gray, -1, kernel)

            elif preset == "subtitle":
                # Subtitles: handle shadows/outlines
                # Adaptive threshold
                gray = cv2.adaptiveThreshold(
                    gray, 255,
                    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    cv2.THRESH_BINARY,
                    11, 2
                )

            elif preset == "text":
                # Standard text: simple processing
                # Just increase contrast
                gray = cv2.convertScaleAbs(gray, alpha=1.2, beta=5)

            # Convert back to PIL
            processed = Image.fromarray(gray)
            return processed

        except Exception as e:
            logger.error(f"Image preprocessing failed: {e}")
            return image

    def clean_ocr_text(self, text: str) -> str:
        """
        Clean up OCR text by fixing common errors.

        Args:
            text: Raw OCR text

        Returns:
            Cleaned text
        """
        # Remove extra spaces
        text = ' '.join(text.split())

        # Remove common special characters
        unwanted_chars = ['~', '`', '|']
        for char in unwanted_chars:
            text = text.replace(char, '')

        # Common OCR mistakes (basic fixes)
        # 0 -> O in words
        # 1 -> I or l
        # This is tricky, so keep it simple for now

        return text.strip()
