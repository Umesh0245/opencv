#!/usr/bin/env python3
"""
Camera Permission Helper for macOS
This script helps grant camera access to Python
"""

import subprocess
import sys

print("="*60)
print("  CAMERA PERMISSION HELPER - macOS")
print("="*60)
print()

print("The application needs camera access to function.")
print("Since PhotoBooth works, your camera is functional.")
print()
print("To grant Python camera access on macOS:")
print()
print("1. Open System Settings (or System Preferences)")
print("   → Security & Privacy → Privacy → Camera")
print()
print("2. Look for 'Terminal' or 'iTerm' or 'Python' in the list")
print()
print("3. Check the box to allow camera access")
print()
print("4. If you don't see Terminal/Python in the list:")
print("   - The app will request permission on first camera access")
print("   - A popup should appear asking for permission")
print("   - Click 'OK' or 'Allow'")
print()
print("5. After granting permission, restart Terminal and try again")
print()
print("-"*60)
print("Alternative: Run from a different application")
print("-"*60)
print()
print("If Terminal doesn't get permission, try running from:")
print("  • VS Code (has its own camera permissions)")
print("  • PyCharm (has its own camera permissions)")
print("  • Python Launcher (double-click the .py file)")
print()
print("-"*60)
print("Quick Test")
print("-"*60)
print()
print("Let's try to access the camera now...")
print()

try:
    import cv2
    print("✓ OpenCV imported")
    
    print("Attempting to open camera...")
    cap = cv2.VideoCapture(0)
    
    if cap.isOpened():
        print("✓ Camera opened successfully!")
        ret, frame = cap.read()
        if ret:
            print(f"✓ Camera working! Resolution: {frame.shape[1]}x{frame.shape[0]}")
            print()
            print("SUCCESS! You can now run the main application:")
            print("  ./venv/bin/python3 main.py")
        else:
            print("✗ Could not read from camera")
        cap.release()
    else:
        print("✗ Could not open camera")
        print()
        print("This usually means:")
        print("  1. Camera permission not granted")
        print("  2. Another app is using the camera")
        print("  3. Camera is disabled in System Settings")
        print()
        print("Please follow the steps above to grant permission.")
        
except Exception as e:
    print(f"✗ Error: {e}")
    print()
    print("Please ensure:")
    print("  1. OpenCV is installed: ./venv/bin/pip install opencv-python")
    print("  2. Camera permissions are granted (see steps above)")

print()
print("="*60)
