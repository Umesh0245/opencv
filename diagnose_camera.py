#!/usr/bin/env python3
"""
Direct camera test with detailed diagnostics
"""

import cv2
import sys

print("="*60)
print("  CAMERA DIAGNOSTIC TEST")
print("="*60)
print()

# Test 1: Check OpenCV version
print(f"OpenCV Version: {cv2.__version__}")
print()

# Test 2: Try to open camera
print("Test 1: Opening camera...")
cap = cv2.VideoCapture(0)

if cap.isOpened():
    print("✓ Camera device opened")
    
    # Test 3: Try to read a frame
    print("\nTest 2: Reading frame...")
    ret, frame = cap.read()
    
    if ret:
        print(f"✓ Frame read successfully!")
        print(f"  Frame shape: {frame.shape}")
        print(f"  Frame size: {frame.shape[1]}x{frame.shape[0]}")
        print()
        print("="*60)
        print("SUCCESS! Camera is working!")
        print("="*60)
        print("\nThe main app should work now.")
        print("Try running: ./venv/bin/python3 main.py")
    else:
        print("✗ Could not read frame")
        print()
        print("Camera opened but can't read frames.")
        print("This means:")
        print("  1. Permission was denied")
        print("  2. Camera is in use by another app")
        print()
        print("Solutions:")
        print("  1. Close this Terminal completely (Cmd+Q)")
        print("  2. Open a NEW Terminal window")
        print("  3. cd /Users/umeshreddy/opencv")
        print("  4. Run: ./venv/bin/python3 main.py")
        print("  5. Click 'OK' when popup asks for camera")
    
    cap.release()
else:
    print("✗ Could not open camera device")
    print()
    print("This means:")
    print("  1. No camera found")
    print("  2. Camera is in use")
    print("  3. Permission denied")
    print()
    print("Check:")
    print("  • Is PhotoBooth closed?")
    print("  • Is any video app running?")
    print("  • Try: sudo killall VDCAssistant")

print()
print("="*60)
