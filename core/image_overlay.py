"""
Image Overlay module - draws translations on screenshot with semi-transparent backgrounds.
"""
from typing import List, Dict
from PIL import Image, ImageDraw, ImageFont
import os
from utils.logger import get_logger

logger = get_logger(__name__)


class ImageOverlay:
    """Draws translation overlays on screenshots."""

    def __init__(self):
        """Initialize overlay renderer."""
        self.default_font_size = 20
        self.background_opacity = 0.9
        self.font = self._load_font()

    def _load_font(self):
        """Load font for text rendering."""
        try:
            # Try to load Arial font on Windows
            font_paths = [
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/arialbd.ttf",  # Arial Bold
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",  # Linux fallback
            ]

            for font_path in font_paths:
                if os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, self.default_font_size)
                    return font

            # Fallback to default
            return ImageFont.load_default()

        except Exception as e:
            logger.error(f"Error loading font: {e}")
            return ImageFont.load_default()

    def draw_translations(
        self,
        image: Image.Image,
        translations: List[Dict],
        background_color=(0, 0, 0),
        text_color=(255, 255, 255),
        opacity=0.9
    ) -> Image.Image:
        """
        Draw translations on image with semi-transparent backgrounds.

        Args:
            image: Original PIL Image
            translations: List of translation dicts with 'translation', 'bbox', etc.
            background_color: RGB tuple for background (default: black)
            text_color: RGB tuple for text (default: white)
            opacity: Background opacity 0.0-1.0 (default: 0.9)

        Returns:
            New PIL Image with translations overlaid
        """
        try:
            # Create a copy to avoid modifying original
            result_image = image.copy()

            # Create overlay layer for semi-transparent backgrounds
            overlay = Image.new('RGBA', result_image.size, (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay)

            # Draw semi-transparent backgrounds
            for item in translations:
                bbox = item['bbox']
                x, y, width, height = bbox['x'], bbox['y'], bbox['width'], bbox['height']

                # Calculate opacity (0-255)
                alpha = int(opacity * 255)
                bg_with_alpha = background_color + (alpha,)

                # Draw rectangle background
                overlay_draw.rectangle(
                    [(x, y), (x + width, y + height)],
                    fill=bg_with_alpha
                )

            # Convert result to RGBA and composite overlay
            result_image = result_image.convert('RGBA')
            result_image = Image.alpha_composite(result_image, overlay)

            # Now draw text on top
            draw = ImageDraw.Draw(result_image)

            for item in translations:
                translation_text = item['translation']
                bbox = item['bbox']
                x, y, width, height = bbox['x'], bbox['y'], bbox['width'], bbox['height']

                # Calculate font size based on bbox height
                font_size = max(12, int(height * 0.6))  # 60% of bbox height
                font = self._get_font_size(font_size)

                # Draw text centered in bbox
                # Multi-line text support
                lines = self._wrap_text(translation_text, width, font)

                y_offset = y + 5  # Small padding from top
                for line in lines:
                    draw.text(
                        (x + 5, y_offset),  # Small left padding
                        line,
                        fill=text_color,
                        font=font
                    )
                    y_offset += font_size + 2  # Line spacing

            # Convert back to RGB for saving
            result_image = result_image.convert('RGB')

            return result_image

        except Exception as e:
            logger.error(f"Failed to draw translations: {e}")
            return image

    def _get_font_size(self, size: int):
        """Get font with specific size."""
        try:
            font_paths = [
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/arialbd.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            ]

            for font_path in font_paths:
                if os.path.exists(font_path):
                    return ImageFont.truetype(font_path, size)

            return ImageFont.load_default()

        except Exception as e:
            logger.error(f"Error loading font size {size}: {e}")
            return ImageFont.load_default()

    def _wrap_text(self, text: str, max_width: int, font) -> List[str]:
        """
        Wrap text to fit within max_width.

        Args:
            text: Text to wrap
            max_width: Maximum width in pixels
            font: Font to use for measurement

        Returns:
            List of text lines
        """
        words = text.split()
        lines = []
        current_line = []

        for word in words:
            test_line = ' '.join(current_line + [word])

            # Use textbbox to measure text width (Pillow 8.0+)
            try:
                bbox = font.getbbox(test_line)
                width = bbox[2] - bbox[0]
            except AttributeError:
                # Fallback for older Pillow versions
                width = len(test_line) * 10  # Rough estimate

            if width <= max_width - 10:  # Leave some padding
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]

        if current_line:
            lines.append(' '.join(current_line))

        return lines if lines else [text]
