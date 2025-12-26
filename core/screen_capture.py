"""
Screen capture module for Game Translator.
Handles capturing screenshots with support for resizing and coordinate scaling.
"""
import mss
from PIL import Image
from typing import Tuple, Dict, Optional
from utils.logger import get_logger

logger = get_logger(__name__)


class ScreenCapture:
    """Handles screen capture operations with support for resizing and scaling."""

    def __init__(self):
        """Initialize screen capture engine."""
        self.sct = mss.mss()
        logger.info("ScreenCapture initialized")

    def capture_full_screen(self) -> Image.Image:
        """
        Capture the entire screen.

        Returns:
            PIL Image object of the captured screen

        Raises:
            Exception: If screen capture fails
        """
        try:
            # Capture the primary monitor
            monitor = self.sct.monitors[1]  # 0 is all monitors, 1 is primary
            screenshot = self.sct.grab(monitor)

            # Convert to PIL Image
            img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)

            logger.info(f"Screen captured: {img.size[0]}x{img.size[1]}")
            return img

        except Exception as e:
            logger.error(f"Failed to capture screen: {e}")
            raise

    def capture_and_resize(
        self,
        max_width: int = 1920,
        max_height: int = 1080
    ) -> Tuple[Image.Image, float]:
        """
        Capture screen and resize if necessary, maintaining aspect ratio.

        Args:
            max_width: Maximum width for resizing (default: 1920)
            max_height: Maximum height for resizing (default: 1080)

        Returns:
            Tuple of (resized_image, scale_factor)
            scale_factor is the ratio of original to resized (e.g., 2.0 if halved)

        Raises:
            Exception: If capture or resize fails
        """
        try:
            # Capture full screen
            img = self.capture_full_screen()
            original_width, original_height = img.size

            # Calculate if resize is needed
            scale_factor = 1.0
            if original_width > max_width or original_height > max_height:
                # Calculate scale factor to fit within max dimensions
                width_ratio = max_width / original_width
                height_ratio = max_height / original_height
                scale_ratio = min(width_ratio, height_ratio)

                # Calculate new dimensions
                new_width = int(original_width * scale_ratio)
                new_height = int(original_height * scale_ratio)

                # Resize image
                img = img.resize((new_width, new_height), Image.LANCZOS)
                scale_factor = 1.0 / scale_ratio

                logger.info(
                    f"Screen resized: {original_width}x{original_height} -> "
                    f"{new_width}x{new_height} (scale factor: {scale_factor:.2f})"
                )
            else:
                logger.info("Screen size within limits, no resize needed")

            return img, scale_factor

        except Exception as e:
            logger.error(f"Failed to capture and resize screen: {e}")
            raise

    def get_monitor_info(self) -> Dict:
        """
        Get information about monitors.

        Returns:
            Dict with monitor information:
            {
                "width": int,
                "height": int,
                "monitor_count": int
            }
        """
        try:
            primary_monitor = self.sct.monitors[1]
            info = {
                "width": primary_monitor["width"],
                "height": primary_monitor["height"],
                "monitor_count": len(self.sct.monitors) - 1  # Exclude 'all monitors'
            }
            logger.debug(f"Monitor info: {info}")
            return info

        except Exception as e:
            logger.error(f"Failed to get monitor info: {e}")
            return {"width": 0, "height": 0, "monitor_count": 0}

    def save_screenshot(self, image: Image.Image, filepath: str) -> bool:
        """
        Save screenshot to file.

        Args:
            image: PIL Image to save
            filepath: Path where to save the image

        Returns:
            True if successful, False otherwise
        """
        try:
            image.save(filepath)
            logger.info(f"Screenshot saved to: {filepath}")
            return True

        except Exception as e:
            logger.error(f"Failed to save screenshot to {filepath}: {e}")
            return False

    def scale_coordinates(
        self,
        bbox: Dict[str, int],
        scale_factor: float
    ) -> Dict[str, int]:
        """
        Scale coordinates back to original resolution.

        Args:
            bbox: Bounding box with keys: x, y, width, height
            scale_factor: Scale factor from capture_and_resize

        Returns:
            Scaled bounding box with same structure

        Example:
            If image was resized by 0.5 (scale_factor = 2.0),
            coordinates need to be multiplied by 2.0
        """
        try:
            scaled_bbox = {
                "x": int(bbox["x"] * scale_factor),
                "y": int(bbox["y"] * scale_factor),
                "width": int(bbox["width"] * scale_factor),
                "height": int(bbox["height"] * scale_factor)
            }
            logger.debug(f"Scaled bbox: {bbox} -> {scaled_bbox} (factor: {scale_factor})")
            return scaled_bbox

        except Exception as e:
            logger.error(f"Failed to scale coordinates: {e}")
            return bbox

    def __del__(self):
        """Cleanup resources."""
        try:
            self.sct.close()
            logger.debug("ScreenCapture resources cleaned up")
        except:
            pass
