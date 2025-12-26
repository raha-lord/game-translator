"""
Translation cache module for Game Translator.
Implements LRU cache for translation results to speed up repeated translations.
"""
import json
import hashlib
from typing import Optional, Dict
from collections import OrderedDict
from utils.logger import get_logger
import config

logger = get_logger(__name__)

# Global cache instance (singleton)
_cache_instance = None


def get_cache_instance():
    """Get singleton cache instance."""
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = TranslationCache()
    return _cache_instance


class TranslationCache:
    """LRU cache for translation results."""

    def __init__(self, max_size: int = None):
        """
        Initialize translation cache.

        Args:
            max_size: Maximum number of cached translations (default: from config)
        """
        self.max_size = max_size or config.CACHE_SIZE
        self.cache = OrderedDict()
        self.stats = {
            "hits": 0,
            "misses": 0,
            "total_lookups": 0
        }
        logger.info(f"TranslationCache initialized (max_size: {self.max_size})")

    def _get_key(self, text: str) -> str:
        """
        Generate cache key from text.

        Args:
            text: Text to hash

        Returns:
            MD5 hash of the text
        """
        return hashlib.md5(text.encode('utf-8')).hexdigest()

    def get(self, text: str) -> Optional[str]:
        """
        Get translation from cache.

        Args:
            text: Original text to lookup

        Returns:
            Cached translation if found, None otherwise
        """
        self.stats["total_lookups"] += 1
        key = self._get_key(text)

        if key in self.cache:
            # Move to end (most recently used)
            self.cache.move_to_end(key)
            self.stats["hits"] += 1
            translation = self.cache[key]
            logger.debug(f"Cache HIT: '{text[:30]}...' -> '{translation[:30]}...'")
            return translation
        else:
            self.stats["misses"] += 1
            logger.debug(f"Cache MISS: '{text[:30]}...'")
            return None

    def set(self, text: str, translation: str):
        """
        Store translation in cache.

        Args:
            text: Original text
            translation: Translated text
        """
        key = self._get_key(text)

        # If key exists, move to end
        if key in self.cache:
            self.cache.move_to_end(key)

        # Add new entry
        self.cache[key] = translation

        # Check size limit and remove oldest if needed
        if len(self.cache) > self.max_size:
            oldest_key = next(iter(self.cache))
            removed_value = self.cache.pop(oldest_key)
            logger.debug(f"Cache full, evicted oldest entry")

        logger.debug(f"Cache SET: '{text[:30]}...' -> '{translation[:30]}...'")

    def clear(self):
        """Clear all cache entries."""
        size_before = len(self.cache)
        self.cache.clear()
        logger.info(f"Cache cleared ({size_before} entries removed)")

    def get_stats(self) -> Dict:
        """
        Get cache statistics.

        Returns:
            Dict with cache stats:
            {
                "size": int,
                "max_size": int,
                "hits": int,
                "misses": int,
                "total_lookups": int,
                "hit_rate": float (0.0-1.0)
            }
        """
        total = self.stats["total_lookups"]
        hit_rate = (self.stats["hits"] / total) if total > 0 else 0.0

        stats = {
            "size": len(self.cache),
            "max_size": self.max_size,
            "hits": self.stats["hits"],
            "misses": self.stats["misses"],
            "total_lookups": total,
            "hit_rate": hit_rate
        }

        return stats

    def save_to_file(self, filepath: str) -> bool:
        """
        Save cache to file.

        Args:
            filepath: Path to save cache file

        Returns:
            True if successful, False otherwise
        """
        try:
            # Convert OrderedDict to regular dict for JSON
            cache_data = {
                "cache": dict(self.cache),
                "stats": self.stats
            }

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)

            logger.info(f"Cache saved to: {filepath} ({len(self.cache)} entries)")
            return True

        except Exception as e:
            logger.error(f"Failed to save cache: {e}")
            return False

    def load_from_file(self, filepath: str) -> bool:
        """
        Load cache from file.

        Args:
            filepath: Path to cache file

        Returns:
            True if successful, False otherwise
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)

            # Restore cache
            self.cache = OrderedDict(cache_data.get("cache", {}))

            # Restore stats if available
            if "stats" in cache_data:
                self.stats = cache_data["stats"]

            # Trim if over max size
            while len(self.cache) > self.max_size:
                self.cache.popitem(last=False)

            logger.info(f"Cache loaded from: {filepath} ({len(self.cache)} entries)")
            return True

        except FileNotFoundError:
            logger.warning(f"Cache file not found: {filepath}")
            return False
        except Exception as e:
            logger.error(f"Failed to load cache: {e}")
            return False

    def __len__(self):
        """Get current cache size."""
        return len(self.cache)

    def __contains__(self, text: str):
        """Check if text is in cache."""
        key = self._get_key(text)
        return key in self.cache
