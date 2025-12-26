"""
TranslatorCore - Main integration class for Game Translator.
Combines screen capture, OCR, translation, caching, and file saving.
"""
from typing import Dict, Optional
import time
from datetime import datetime
from PIL import Image

from core.screen_capture import ScreenCapture
from core.ocr_engine import OCREngine
from core.translator import Translator
from core.cache import TranslationCache
from core.file_saver import FileSaver
from core.image_overlay import ImageOverlay
from utils.logger import get_logger
import config

logger = get_logger(__name__)


class TranslatorCore:
    """
    Main translator engine that integrates all components.
    Performs full cycle: screen capture -> OCR -> translation -> save.
    """

    def __init__(self):
        """Initialize all components."""
        self.screen_capture = ScreenCapture()
        self.ocr_engine = OCREngine(language=config.OCR_LANGUAGE)
        self.translator = Translator(
            source_lang=config.TRANSLATION_SOURCE,
            target_lang=config.TRANSLATION_TARGET
        )
        self.cache = TranslationCache(max_size=config.CACHE_SIZE)
        self.file_saver = FileSaver(output_dir=config.OUTPUT_DIR)
        self.image_overlay = ImageOverlay()

        # Settings
        self.min_text_length = config.MIN_TEXT_LENGTH
        self.min_confidence = config.MIN_CONFIDENCE

        # State
        self.is_processing = False
        self.last_result = None
        self.stats = {
            "total_processed": 0,
            "total_texts_translated": 0,
            "cache_hits": 0,
            "total_time_ms": 0
        }

    def process_screen(self) -> Dict:
        """
        Main method: Capture screen -> OCR -> Translate -> Save.

        Returns:
            Dict with results including texts, translations, coordinates, etc.
        """
        if self.is_processing:
            logger.warning("Already processing, skipping...")
            return {"error": "Already processing"}

        self.is_processing = True
        start_time = time.time()
        timings = {}  # Track timing for each step

        try:
            logger.info("Starting translation...")

            # Step 1: Capture screen
            step_start = time.time()
            image, scale_factor = self.screen_capture.capture_and_resize(
                max_width=config.MAX_SCREEN_WIDTH,
                max_height=config.MAX_SCREEN_HEIGHT
            )
            monitor_info = self.screen_capture.get_monitor_info()
            timings["capture"] = int((time.time() - step_start) * 1000)

            # Step 2: OCR - Extract all texts
            step_start = time.time()
            all_texts = self.ocr_engine.extract_all_texts(image)
            timings["ocr"] = int((time.time() - step_start) * 1000)

            # Step 3: Filter texts
            step_start = time.time()
            filtered_texts = self.ocr_engine.filter_texts(
                all_texts,
                min_length=self.min_text_length,
                min_confidence=self.min_confidence
            )
            timings["filter"] = int((time.time() - step_start) * 1000)

            # Step 4: Translate texts
            step_start = time.time()
            translated_texts = []
            cache_hits = 0

            # Separate texts into cached and non-cached
            texts_to_translate = []
            text_indices = {}  # Map original text to indices

            for idx, text_data in enumerate(filtered_texts):
                original_text = text_data["text"]

                # Check cache
                cached_translation = self.cache.get(original_text)
                if cached_translation:
                    cache_hits += 1
                    # Store cached result immediately
                    scaled_bbox = self.screen_capture.scale_coordinates(
                        text_data["bbox"],
                        scale_factor
                    )
                    translated_texts.append({
                        "id": idx + 1,
                        "original": original_text,
                        "translation": cached_translation,
                        "bbox": scaled_bbox,
                        "confidence": text_data["confidence"],
                        "from_cache": True,
                        "original_index": idx
                    })
                else:
                    # Need to translate
                    texts_to_translate.append(original_text)
                    text_indices[original_text] = idx

            # Batch translate all non-cached texts at once
            if texts_to_translate:
                logger.info(f"Batch translating {len(texts_to_translate)} texts (cached: {cache_hits})")
                batch_translations = self.translator.translate_batch(texts_to_translate)
                logger.info(f"Batch translation completed")

                # Store translations in cache and results
                for original_text, translation in zip(texts_to_translate, batch_translations):
                    idx = text_indices[original_text]
                    text_data = filtered_texts[idx]

                    # Cache the translation
                    self.cache.set(original_text, translation)

                    # Scale coordinates
                    scaled_bbox = self.screen_capture.scale_coordinates(
                        text_data["bbox"],
                        scale_factor
                    )

                    translated_texts.append({
                        "id": idx + 1,
                        "original": original_text,
                        "translation": translation,
                        "bbox": scaled_bbox,
                        "confidence": text_data["confidence"],
                        "from_cache": False,
                        "original_index": idx
                    })

            # Sort by original index to maintain order
            translated_texts.sort(key=lambda x: x["original_index"])

            # Clean up temporary field
            for item in translated_texts:
                del item["original_index"]

            timings["translate"] = int((time.time() - step_start) * 1000)

            # Step 5: Save results
            step_start = time.time()
            result = {
                "timestamp": datetime.now().isoformat(),
                "screen_resolution": {
                    "width": monitor_info["width"],
                    "height": monitor_info["height"]
                },
                "scale_factor": scale_factor,
                "detected_texts": translated_texts,
                "total_texts_found": len(all_texts),
                "total_texts_filtered": len(filtered_texts),
                "total_texts_translated": len(translated_texts),
                "processing_time_ms": int((time.time() - start_time) * 1000),
                "cache_hits": cache_hits
            }

            # Save to JSON
            saved_path = self.file_saver.save_translation_session(result)
            result["saved_filepath"] = saved_path
            timings["save_json"] = int((time.time() - step_start) * 1000)

            # Step 6: Create visualization with translations overlaid
            step_start = time.time()

            # Use original full-res image for better quality
            original_image, _ = self.screen_capture.capture_and_resize(
                max_width=None,  # No resize
                max_height=None
            )
            timings["capture_fullres"] = int((time.time() - step_start) * 1000)

            # Draw translations on image
            step_start = time.time()
            visualized_image = self.image_overlay.draw_translations(
                original_image,
                translated_texts,
                background_color=(0, 0, 0),
                text_color=(255, 255, 255),
                opacity=0.9
            )
            timings["draw_overlay"] = int((time.time() - step_start) * 1000)

            # Save visualized image
            step_start = time.time()
            import os
            base_name = os.path.splitext(saved_path)[0]
            visual_path = f"{base_name}_visual.png"
            visualized_image.save(visual_path)
            result["visual_filepath"] = visual_path
            timings["save_image"] = int((time.time() - step_start) * 1000)

            # Update stats
            self.stats["total_processed"] += 1
            self.stats["total_texts_translated"] += len(translated_texts)
            self.stats["cache_hits"] += cache_hits
            self.stats["total_time_ms"] += result["processing_time_ms"]

            self.last_result = result

            # Calculate total time
            total_time = result['processing_time_ms']

            # Log detailed timing breakdown
            logger.info(f"✅ Completed: {len(translated_texts)} texts in {total_time}ms")
            logger.info(f"⏱️  TIMING BREAKDOWN:")
            logger.info(f"   Capture:      {timings['capture']:>5}ms ({timings['capture']*100//total_time:>2}%)")
            logger.info(f"   OCR:          {timings['ocr']:>5}ms ({timings['ocr']*100//total_time:>2}%)")
            logger.info(f"   Filter:       {timings['filter']:>5}ms ({timings['filter']*100//total_time:>2}%)")
            logger.info(f"   Translate:    {timings['translate']:>5}ms ({timings['translate']*100//total_time:>2}%)")
            logger.info(f"   Save JSON:    {timings['save_json']:>5}ms ({timings['save_json']*100//total_time:>2}%)")
            logger.info(f"   Capture Full: {timings['capture_fullres']:>5}ms ({timings['capture_fullres']*100//total_time:>2}%)")
            logger.info(f"   Draw Overlay: {timings['draw_overlay']:>5}ms ({timings['draw_overlay']*100//total_time:>2}%)")
            logger.info(f"   Save Image:   {timings['save_image']:>5}ms ({timings['save_image']*100//total_time:>2}%)")
            logger.info(f"   TOTAL:        {total_time:>5}ms")

            # Add timings to result
            result["timings"] = timings

            return result

        except Exception as e:
            logger.error(f"❌ Processing failed: {e}", exc_info=True)
            return {
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

        finally:
            self.is_processing = False

    def set_filters(self, min_length: int, min_confidence: float):
        """Update filter settings."""
        self.min_text_length = min_length
        self.min_confidence = min_confidence

    def get_statistics(self) -> Dict:
        """Get usage statistics."""
        avg_time = (
            self.stats["total_time_ms"] / self.stats["total_processed"]
            if self.stats["total_processed"] > 0
            else 0
        )

        cache_hit_rate = (
            (self.stats["cache_hits"] / self.stats["total_texts_translated"] * 100)
            if self.stats["total_texts_translated"] > 0
            else 0
        )

        return {
            "total_processed": self.stats["total_processed"],
            "total_texts_translated": self.stats["total_texts_translated"],
            "cache_hit_rate": f"{cache_hit_rate:.1f}%",
            "average_processing_time_ms": int(avg_time)
        }

    def clear_cache(self):
        """Clear translation cache."""
        self.cache.clear()
