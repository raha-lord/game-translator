"""
Translation module for Game Translator.
Handles text translation with retry logic and error handling.
"""
import time
from typing import Optional
from deep_translator import GoogleTranslator
from utils.logger import get_logger

logger = get_logger(__name__)


class Translator:
    """Handles text translation with retry logic and validation."""

    def __init__(self, source_lang: str = 'en', target_lang: str = 'ru'):
        """
        Initialize translator.

        Args:
            source_lang: Source language code (default: 'en')
            target_lang: Target language code (default: 'ru')
        """
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.translator = GoogleTranslator(source=source_lang, target=target_lang)

    def translate(
        self,
        text: str,
        max_retries: int = 3,
        timeout: int = 10
    ) -> Optional[str]:
        """
        Translate text with retry logic.

        Args:
            text: Text to translate
            max_retries: Maximum number of retry attempts (default: 3)
            timeout: Timeout in seconds (default: 10)

        Returns:
            Translated text, or None if translation fails
        """
        # Validate input
        if not text or not self.is_text_translatable(text):
            return text

        # Try translation with retries
        for attempt in range(max_retries):
            try:
                translated = self.translator.translate(text)
                return translated

            except Exception as e:
                if attempt < max_retries - 1:
                    # Wait before retry (exponential backoff)
                    wait_time = (attempt + 1) * 2
                    time.sleep(wait_time)
                else:
                    logger.error(f"Translation failed: {text[:50]}... - {e}")
                    return None

        return None

    def translate_batch(self, texts: list) -> list:
        """
        Translate multiple texts at once using newline separator.

        Args:
            texts: List of strings to translate

        Returns:
            List of translated strings (same order as input)
        """
        if not texts:
            return []

        # Small batch - just use individual translation (faster than overhead)
        if len(texts) <= 3:
            return [self.translate(text) for text in texts]

        try:
            logger.info(f"Batch translate: {len(texts)} texts")

            # Use newline as separator - more reliable than custom separator
            # Replace existing newlines in texts first
            texts_cleaned = [text.replace('\n', ' ').strip() for text in texts]

            # Combine with newlines
            combined_text = '\n'.join(texts_cleaned)

            # Translate combined text
            translated_combined = self.translator.translate(combined_text)

            # Split back by newlines
            translations = translated_combined.split('\n')

            # Clean up translations
            translations = [t.strip() for t in translations if t.strip()]

            logger.info(f"Got {len(translations)} translations (expected {len(texts)})")

            # If count matches, use batch result
            if len(translations) == len(texts):
                return translations

            # If mismatch, fall back to individual
            logger.warning(f"Batch mismatch, using individual translation")
            return [self.translate(text) for text in texts]

        except Exception as e:
            logger.error(f"Batch translation error: {e}")
            return [self.translate(text) for text in texts]

    def detect_language(self, text: str) -> Optional[str]:
        """
        Detect language of text.

        Args:
            text: Text to analyze

        Returns:
            Language code (e.g., 'en', 'ru'), or None if detection fails
        """
        try:
            from langdetect import detect
            lang = detect(text)
            return lang
        except Exception as e:
            return None

    def is_text_translatable(self, text: str) -> bool:
        """
        Check if text should be translated.

        Args:
            text: Text to check

        Returns:
            True if text should be translated, False otherwise
        """
        # Must be non-empty
        if not text or len(text.strip()) == 0:
            return False

        # Must have at least 3 characters
        if len(text.strip()) < 3:
            return False

        # Must contain at least one letter
        if not any(c.isalpha() for c in text):
            return False

        return True

    def change_languages(self, source_lang: str, target_lang: str):
        """
        Change translation languages.

        Args:
            source_lang: New source language code
            target_lang: New target language code
        """
        try:
            self.source_lang = source_lang
            self.target_lang = target_lang
            self.translator = GoogleTranslator(source=source_lang, target=target_lang)
        except Exception as e:
            logger.error(f"Failed to change languages: {e}")
            raise

    def get_supported_languages(self) -> dict:
        """
        Get list of supported languages.

        Returns:
            Dict of language codes and names
        """
        try:
            return GoogleTranslator().get_supported_languages(as_dict=True)
        except Exception as e:
            logger.error(f"Failed to get supported languages: {e}")
            return {}
