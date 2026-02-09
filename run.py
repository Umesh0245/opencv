#!/usr/bin/env python3
"""
Launcher script that requests camera permission properly
Run this instead of main.py
"""

import subprocess
import sys
import os

# This script will trigger the camera permission dialog
print("Starting AI Sign Language Assistant...")
print("If prompted, please allow camera access.")
print()

# Run the main application
python_path = os.path.join(os.path.dirname(__file__), 'venv', 'bin', 'python3')
main_path = os.path.join(os.path.dirname(__file__), 'main.py')

try:
    subprocess.run([python_path, main_path])
except KeyboardInterrupt:
    print("\nApplication closed.")
except Exception as e:
    print(f"Error: {e}")
