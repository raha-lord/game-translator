"""
Quick OCR test on a screenshot.
Usage: python quick_ocr_test.py path/to/screenshot.png
"""
import sys
from PIL import Image
from core.ocr_engine import OCREngine

if len(sys.argv) < 2:
    print("Usage: python quick_ocr_test.py <screenshot_path>")
    print("Example: python quick_ocr_test.py C:/screenshot.png")
    sys.exit(1)

screenshot_path = sys.argv[1]

print(f"Loading: {screenshot_path}")
img = Image.open(screenshot_path)
print(f"Size: {img.size}")

print("\nRunning OCR...")
ocr = OCREngine(language='en')
texts = ocr.extract_all_texts(img)

print(f"\nFound {len(texts)} texts:\n")
for i, t in enumerate(texts, 1):
    print(f"{i}. '{t['text']}'")
    print(f"   Confidence: {t['confidence']:.2f}")
    print(f"   Position: ({t['bbox']['x']}, {t['bbox']['y']})")
    print()
