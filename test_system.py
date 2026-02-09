#!/usr/bin/env python3
"""
Quick test script to verify all components are working
"""

import sys
import cv2
import mediapipe as mp
import numpy as np

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    try:
        from gesture.recognizer import HandGestureRecognizer
        from emotion.detector import EmotionDetector
        from track.tracker import CentroidTracker
        from object_detection.detector import ObjectDetector
        from utils.text_to_speech import TextToSpeech
        from utils.communication import GestureTranslator, VisualFeedback
        print("✓ All modules imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_camera():
    """Test if camera is accessible"""
    print("\nTesting camera...")
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("✗ Camera not accessible")
        return False
    
    ret, frame = cap.read()
    cap.release()
    
    if ret:
        print(f"✓ Camera working (Resolution: {frame.shape[1]}x{frame.shape[0]})")
        return True
    else:
        print("✗ Could not read from camera")
        return False

def test_mediapipe():
    """Test MediaPipe initialization"""
    print("\nTesting MediaPipe...")
    try:
        mp_holistic = mp.solutions.holistic
        with mp_holistic.Holistic(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        ) as holistic:
            # Create a dummy image
            dummy_image = np.zeros((480, 640, 3), dtype=np.uint8)
            results = holistic.process(dummy_image)
        print("✓ MediaPipe Holistic initialized successfully")
        return True
    except Exception as e:
        print(f"✗ MediaPipe error: {e}")
        return False

def test_object_detection():
    """Test object detection model"""
    print("\nTesting object detection...")
    try:
        from object_detection.detector import ObjectDetector
        detector = ObjectDetector()
        if detector.net is not None:
            print("✓ Object detection model loaded successfully")
            return True
        else:
            print("⚠ Object detection model not found (optional)")
            return True  # Not critical
    except Exception as e:
        print(f"⚠ Object detection error: {e} (optional)")
        return True  # Not critical

def test_tts():
    """Test text-to-speech"""
    print("\nTesting text-to-speech...")
    try:
        from utils.text_to_speech import TextToSpeech
        tts = TextToSpeech()
        if tts.engine is not None:
            print("✓ Text-to-speech initialized successfully")
            return True
        else:
            print("⚠ Text-to-speech not available (optional)")
            return True  # Not critical
    except Exception as e:
        print(f"⚠ TTS error: {e} (optional)")
        return True  # Not critical

def main():
    print("="*60)
    print("  AI SIGN LANGUAGE ASSISTANT - SYSTEM TEST")
    print("="*60)
    
    tests = [
        ("Imports", test_imports),
        ("Camera", test_camera),
        ("MediaPipe", test_mediapipe),
        ("Object Detection", test_object_detection),
        ("Text-to-Speech", test_tts),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"✗ {name} test failed with exception: {e}")
            results.append((name, False))
    
    print("\n" + "="*60)
    print("  TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✓ All systems operational! Ready to run main.py")
        return 0
    else:
        print("\n⚠ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
