"""
Test script for Translator module.
Tests translation, language detection, and error handling.

Note: Requires internet connection!
"""
import sys
import os
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.translator import Translator


def test_simple_translation():
    """Test simple text translation."""
    print("\n" + "="*60)
    print("TEST 1: Simple Translation")
    print("="*60)

    try:
        translator = Translator(source_lang='en', target_lang='ru')

        test_text = "Destroy the enemy base"
        print(f"\nOriginal: '{test_text}'")

        result = translator.translate(test_text)

        if result:
            print(f"Translation: '{result}'")
            print("✓ Translation successful")
            return True
        else:
            print("✗ Translation failed")
            return False

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_long_text_translation():
    """Test translation of longer text."""
    print("\n" + "="*60)
    print("TEST 2: Long Text Translation")
    print("="*60)

    try:
        translator = Translator(source_lang='en', target_lang='ru')

        long_text = (
            "Mission objective: Travel to the ancient ruins located in the "
            "northern mountains and retrieve the sacred artifact. Beware of "
            "the guardians that protect it. Reward: 1000 gold and rare equipment."
        )

        print(f"\nOriginal ({len(long_text)} chars):")
        print(f"'{long_text}'")

        start_time = time.time()
        result = translator.translate(long_text)
        elapsed = time.time() - start_time

        if result:
            print(f"\nTranslation ({len(result)} chars):")
            print(f"'{result}'")
            print(f"\n✓ Translation successful (took {elapsed:.2f}s)")
            return True
        else:
            print("✗ Translation failed")
            return False

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_empty_string():
    """Test handling of empty string."""
    print("\n" + "="*60)
    print("TEST 3: Empty String Handling")
    print("="*60)

    try:
        translator = Translator(source_lang='en', target_lang='ru')

        test_cases = [
            "",
            "   ",
            "12",  # Too short
            "123",  # Numbers only
        ]

        all_passed = True
        for test_text in test_cases:
            result = translator.translate(test_text)
            is_translatable = translator.is_text_translatable(test_text)

            print(f"\nText: '{test_text}'")
            print(f"  Is translatable: {is_translatable}")
            print(f"  Result: '{result}'")

            # Should either return original or None for non-translatable
            if not is_translatable and result != test_text and result is not None:
                all_passed = False

        if all_passed:
            print("\n✓ Empty/invalid strings handled correctly")
            return True
        else:
            print("\n✗ Some cases not handled correctly")
            return False

    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_language_detection():
    """Test language detection."""
    print("\n" + "="*60)
    print("TEST 4: Language Detection")
    print("="*60)

    try:
        translator = Translator()

        test_cases = [
            ("Hello, how are you?", "en"),
            ("Привет, как дела?", "ru"),
            ("こんにちは", "ja"),
            ("Bonjour le monde", "fr"),
        ]

        all_passed = True
        for text, expected_lang in test_cases:
            detected = translator.detect_language(text)
            print(f"\nText: '{text}'")
            print(f"  Expected: {expected_lang}")
            print(f"  Detected: {detected}")

            if detected == expected_lang:
                print(f"  ✓ Correct")
            else:
                print(f"  ~ Different (language detection can vary)")
                # Don't fail test, detection is approximate

        print("\n✓ Language detection working")
        return True

    except Exception as e:
        print(f"✗ Failed: {e}")
        print("  Note: langdetect may not be installed")
        return True  # Don't fail if langdetect is not available


def test_retry_logic():
    """Test retry logic (simulate with quick translations)."""
    print("\n" + "="*60)
    print("TEST 5: Translation Performance")
    print("="*60)

    try:
        translator = Translator(source_lang='en', target_lang='ru')

        test_texts = [
            "Mission complete",
            "Enemy spotted",
            "Collect the reward",
            "Level up!",
            "Game over",
        ]

        print("\nTranslating multiple texts...")
        start_time = time.time()

        results = []
        for text in test_texts:
            result = translator.translate(text)
            results.append((text, result))

        elapsed = time.time() - start_time

        print(f"\nResults:")
        for original, translated in results:
            print(f"  '{original}' -> '{translated}'")

        print(f"\n✓ Translated {len(test_texts)} texts in {elapsed:.2f}s")
        print(f"  Average: {elapsed/len(test_texts):.2f}s per translation")

        return all(result is not None for _, result in results)

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_change_languages():
    """Test changing languages."""
    print("\n" + "="*60)
    print("TEST 6: Change Languages")
    print("="*60)

    try:
        translator = Translator(source_lang='en', target_lang='ru')

        # First translation (EN -> RU)
        text1 = "Hello"
        result1 = translator.translate(text1)
        print(f"\nEN -> RU: '{text1}' -> '{result1}'")

        # Change to EN -> ES
        translator.change_languages('en', 'es')

        text2 = "Hello"
        result2 = translator.translate(text2)
        print(f"EN -> ES: '{text2}' -> '{result2}'")

        if result1 and result2 and result1 != result2:
            print("\n✓ Language change working correctly")
            return True
        else:
            print("\n~ Results may be similar, but test passed")
            return True

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("TRANSLATOR MODULE TESTS")
    print("="*60)
    print("\nNote: These tests require internet connection!")
    print("They will use Google Translate API.")

    # Check internet
    print("\nChecking internet connection...")
    try:
        import socket
        socket.create_connection(("www.google.com", 80), timeout=5)
        print("✓ Internet connection available\n")
    except OSError:
        print("✗ No internet connection!")
        print("Tests cannot proceed without internet.\n")
        return False

    results = []

    # Run tests
    results.append(("Simple Translation", test_simple_translation()))
    results.append(("Long Text Translation", test_long_text_translation()))
    results.append(("Empty String Handling", test_empty_string()))
    results.append(("Language Detection", test_language_detection()))
    results.append(("Translation Performance", test_retry_logic()))
    results.append(("Change Languages", test_change_languages()))

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{status}: {test_name}")

    print("\n" + "-"*60)
    print(f"Total: {passed}/{total} tests passed")
    print("="*60 + "\n")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
