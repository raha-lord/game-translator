"""
Test script for ScreenCapture module.
Tests screen capture, resizing, scaling, and file saving.
"""
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.screen_capture import ScreenCapture
import config


def test_screen_capture():
    """Test full screen capture."""
    print("\n" + "="*60)
    print("TEST 1: Full Screen Capture")
    print("="*60)

    try:
        capture = ScreenCapture()
        img = capture.capture_full_screen()

        print(f"✓ Screen captured successfully")
        print(f"  Resolution: {img.size[0]}x{img.size[1]}")
        print(f"  Format: {img.format}")
        print(f"  Mode: {img.mode}")

        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_screen_capture_with_resize():
    """Test screen capture with resizing."""
    print("\n" + "="*60)
    print("TEST 2: Screen Capture with Resize")
    print("="*60)

    try:
        capture = ScreenCapture()
        img, scale_factor = capture.capture_and_resize(max_width=1920, max_height=1080)

        print(f"✓ Screen captured and resized successfully")
        print(f"  Final resolution: {img.size[0]}x{img.size[1]}")
        print(f"  Scale factor: {scale_factor:.2f}")

        if scale_factor > 1.0:
            print(f"  Note: Image was downscaled by {scale_factor:.2f}x")
        else:
            print(f"  Note: No resize needed (within limits)")

        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_save_screenshot():
    """Test saving screenshot to file."""
    print("\n" + "="*60)
    print("TEST 3: Save Screenshot")
    print("="*60)

    try:
        capture = ScreenCapture()
        img = capture.capture_full_screen()

        # Create test filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(config.OUTPUT_DIR, f"test_screenshot_{timestamp}.png")

        success = capture.save_screenshot(img, filepath)

        if success and os.path.exists(filepath):
            file_size = os.path.getsize(filepath)
            print(f"✓ Screenshot saved successfully")
            print(f"  Path: {filepath}")
            print(f"  Size: {file_size / 1024:.2f} KB")
            return True
        else:
            print(f"✗ Failed to save screenshot")
            return False

    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_monitor_info():
    """Test getting monitor information."""
    print("\n" + "="*60)
    print("TEST 4: Monitor Information")
    print("="*60)

    try:
        capture = ScreenCapture()
        info = capture.get_monitor_info()

        print(f"✓ Monitor info retrieved successfully")
        print(f"  Width: {info['width']} pixels")
        print(f"  Height: {info['height']} pixels")
        print(f"  Monitor count: {info['monitor_count']}")

        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_coordinate_scaling():
    """Test coordinate scaling."""
    print("\n" + "="*60)
    print("TEST 5: Coordinate Scaling")
    print("="*60)

    try:
        capture = ScreenCapture()

        # Test with scale factor 2.0 (image was halved)
        original_bbox = {"x": 100, "y": 50, "width": 800, "height": 60}
        scale_factor = 2.0

        scaled_bbox = capture.scale_coordinates(original_bbox, scale_factor)

        print(f"✓ Coordinates scaled successfully")
        print(f"  Original: {original_bbox}")
        print(f"  Scale factor: {scale_factor}")
        print(f"  Scaled: {scaled_bbox}")

        # Verify scaling
        expected = {
            "x": 200,
            "y": 100,
            "width": 1600,
            "height": 120
        }

        if scaled_bbox == expected:
            print(f"  ✓ Scaling calculation correct!")
        else:
            print(f"  ✗ Scaling mismatch! Expected: {expected}")
            return False

        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def test_roundtrip_scaling():
    """Test scaling coordinates back and forth."""
    print("\n" + "="*60)
    print("TEST 6: Roundtrip Coordinate Scaling")
    print("="*60)

    try:
        capture = ScreenCapture()

        # Simulate: capture with resize, get bbox from OCR, scale back
        img, scale_factor = capture.capture_and_resize(max_width=1920, max_height=1080)

        # Simulated OCR bbox on resized image
        ocr_bbox = {"x": 100, "y": 50, "width": 400, "height": 30}

        # Scale back to original resolution
        original_bbox = capture.scale_coordinates(ocr_bbox, scale_factor)

        print(f"✓ Roundtrip scaling test")
        print(f"  Captured at scale: {scale_factor:.2f}")
        print(f"  OCR bbox (on resized): {ocr_bbox}")
        print(f"  Scaled to original: {original_bbox}")

        return True
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("SCREEN CAPTURE MODULE TESTS")
    print("="*60)

    # Ensure directories exist
    config.ensure_directories()

    results = []
    results.append(("Full Screen Capture", test_screen_capture()))
    results.append(("Capture with Resize", test_screen_capture_with_resize()))
    results.append(("Save Screenshot", test_save_screenshot()))
    results.append(("Monitor Info", test_monitor_info()))
    results.append(("Coordinate Scaling", test_coordinate_scaling()))
    results.append(("Roundtrip Scaling", test_roundtrip_scaling()))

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
