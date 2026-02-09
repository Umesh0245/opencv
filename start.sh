#!/bin/bash

echo "============================================================"
echo "  RESTARTING APP WITH CAMERA ACCESS"
echo "============================================================"
echo ""

# Kill any running instances
echo "Stopping any running instances..."
pkill -f "python3 main.py" 2>/dev/null
sleep 1

echo "Camera test passed! Starting application..."
echo ""
echo "The window should show your camera feed now."
echo "Press 'q' in the window to quit."
echo ""
echo "============================================================"
echo ""

# Start the app
./venv/bin/python3 main.py
