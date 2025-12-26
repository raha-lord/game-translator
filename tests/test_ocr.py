"""
Test script for OCR Engine module.
Creates test images with text and tests OCR recognition, filtering, and prioritization.
"""
import sys
import os
from PIL import Image, ImageDraw, ImageFont

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.ocr_engine import OCREngine
import config


def create_test_image():
    """Create a test image with various texts."""
    print("\n" + "="*60)
    print("Creating test image with sample texts...")
    print("="*60)

    # Create blank image (1920x1080)
    img = Image.new('RGB', (1920, 1080), color='black')
    draw = ImageDraw.Draw(img)

    # Try to use a default font, fallback to basic if not available
    try:
        # Try Windows fonts first
        font_large = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 48)
        font_medium = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 32)
        font_small = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20)
        print("  Using Arial font (Windows)")
    except:
        try:
            # Try Linux fonts
            font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
            font_medium = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
            font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
            print("  Using DejaVu font (Linux)")
        except:
            # Fallback to default font (very small!)
            print("  WARNING: Using default font - text may be too small for OCR!")
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()

    # Add test texts
    texts_to_add = [
        ("Mission: Destroy the enemy base", (100, 100), 'white', font_large),
        ("Reward: 500 XP", (100, 180), 'yellow', font_medium),
        ("FPS: 60", (1800, 30), 'green', font_small),  # Should be filtered (short, UI)
        ("123", (1800, 60), 'red', font_small),  # Should be filtered (numbers only)
        ("Talk to the village elder to continue the quest", (100, 300), 'white', font_medium),
        ("HP: 100/100", (50, 30), 'green', font_small),  # Should be filtered
    ]

    for text, position, color, font in texts_to_add:
        draw.text(position, text, fill=color, font=font)
        print(f"  Added: '{text}' at {position}")

    # Save test image
    test_img_path = os.path.join(config.OUTPUT_DIR, "test_ocr_image.png")
    img.save(test_img_path)
    print(f"\n✓ Test image saved: {test_img_path}")

    return img


def test_ocr_extraction():
    """Test basic OCR text extraction."""
    print("\n" + "="*60)
    print("TEST 1: OCR Text Extraction")
    print("="*60)

    try:
        # Create test image
        img = create_test_image()

        # Run OCR
        print("\nRunning OCR (this may take a moment on first run)...")
        ocr = OCREngine(language='en')
        texts = ocr.extract_all_texts(img)

        print(f"\n✓ OCR completed")
        print(f"  Found {len(texts)} text blocks")

        for idx, text_data in enumerate(texts, 1):
            print(f"\n  [{idx}] Text: '{text_data['text']}'")
            print(f"      Confidence: {text_data['confidence']:.2f}")
            print(f"      Position: ({text_data['bbox']['x']}, {text_data['bbox']['y']})")
            print(f"      Size: {text_data['bbox']['width']}x{text_data['bbox']['height']}")

        return len(texts) > 0

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_filtering():
    """Test text filtering."""
    print("\n" + "="*60)
    print("TEST 2: Text Filtering")
    print("="*60)

    try:
        img = create_test_image()
        ocr = OCREngine(language='en')

        # Extract all texts
        all_texts = ocr.extract_all_texts(img)
        print(f"\nTotal texts found: {len(all_texts)}")

        # Apply filters
        filtered = ocr.filter_texts(
            all_texts,
            min_length=5,
            min_confidence=0.6
        )

        print(f"After filtering (min_length=5, min_confidence=0.6): {len(filtered)}")
        print("\nFiltered texts:")
        for idx, text_data in enumerate(filtered, 1):
            print(f"  [{idx}] '{text_data['text']}' (conf: {text_data['confidence']:.2f})")

        return True

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_prioritization():
    """Test text prioritization."""
    print("\n" + "="*60)
    print("TEST 3: Text Prioritization")
    print("="*60)

    try:
        img = create_test_image()
        ocr = OCREngine(language='en')

        # Extract and filter
        all_texts = ocr.extract_all_texts(img)
        filtered = ocr.filter_texts(all_texts, min_length=5)

        # Prioritize
        prioritized = ocr.prioritize_texts(filtered)

        print(f"\nTexts sorted by priority (highest first):")
        for idx, text_data in enumerate(prioritized, 1):
            print(f"  [{idx}] '{text_data['text']}'")
            print(f"      Length: {len(text_data['text'])}, Height: {text_data['bbox']['height']}")

        return True

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_preprocessing():
    """Test image preprocessing."""
    print("\n" + "="*60)
    print("TEST 4: Image Preprocessing")
    print("="*60)

    try:
        img = create_test_image()
        ocr = OCREngine(language='en')

        # Test different presets
        presets = ['game', 'text', 'subtitle']

        for preset in presets:
            processed = ocr.preprocess_image(img, preset=preset)
            print(f"✓ Preprocessed with preset: '{preset}'")
            print(f"  Original size: {img.size}")
            print(f"  Processed size: {processed.size}")
            print(f"  Processed mode: {processed.mode}")

            # Save preprocessed image
            output_path = os.path.join(
                config.OUTPUT_DIR,
                f"test_preprocessed_{preset}.png"
            )
            processed.save(output_path)
            print(f"  Saved to: {output_path}\n")

        return True

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_text_cleaning():
    """Test OCR text cleaning."""
    print("\n" + "="*60)
    print("TEST 5: Text Cleaning")
    print("="*60)

    try:
        ocr = OCREngine(language='en')

        test_cases = [
            "  Extra   spaces   here  ",
            "Text~with`unwanted|chars",
            "Normal text",
        ]

        for original in test_cases:
            cleaned = ocr.clean_ocr_text(original)
            print(f"  Original: '{original}'")
            print(f"  Cleaned:  '{cleaned}'\n")

        return True

    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("OCR ENGINE MODULE TESTS")
    print("="*60)
    print("\nNote: First run will download PaddleOCR models (~100MB)")
    print("This may take a few minutes...")

    # Ensure directories exist
    config.ensure_directories()

    results = []

    # Run tests
    results.append(("OCR Text Extraction", test_ocr_extraction()))
    results.append(("Text Filtering", test_filtering()))
    results.append(("Text Prioritization", test_prioritization()))
    results.append(("Image Preprocessing", test_preprocessing()))
    results.append(("Text Cleaning", test_text_cleaning()))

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
