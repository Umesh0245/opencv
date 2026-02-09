#!/bin/bash

echo "============================================================"
echo "  AI SIGN LANGUAGE ASSISTANT - PROJECT VERIFICATION"
echo "============================================================"
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version
echo ""

# Check if virtual environment exists
echo "Checking virtual environment..."
if [ -d "venv" ]; then
    echo "✓ Virtual environment found"
else
    echo "✗ Virtual environment not found"
    exit 1
fi
echo ""

# Check core files
echo "Checking core files..."
files=(
    "main.py"
    "demo.py"
    "test_system.py"
    "gesture/recognizer.py"
    "emotion/detector.py"
    "track/tracker.py"
    "object_detection/detector.py"
    "utils/text_to_speech.py"
    "utils/communication.py"
    "requirements.txt"
)

all_present=true
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "✓ $file"
    else
        echo "✗ $file (missing)"
        all_present=false
    fi
done
echo ""

# Check model files
echo "Checking model files..."
model_files=(
    "object_detection/yolov3-tiny.weights"
    "object_detection/yolov3-tiny.cfg"
    "object_detection/coco.names"
)

for file in "${model_files[@]}"; do
    if [ -f "$file" ]; then
        size=$(du -h "$file" | cut -f1)
        echo "✓ $file ($size)"
    else
        echo "⚠ $file (missing - optional)"
    fi
done
echo ""

# Check documentation
echo "Checking documentation..."
docs=(
    "README.md"
    "QUICKSTART.md"
    "CAMERA_SETUP.md"
    "BUILD_COMPLETE.md"
)

for doc in "${docs[@]}"; do
    if [ -f "$doc" ]; then
        echo "✓ $doc"
    else
        echo "✗ $doc (missing)"
    fi
done
echo ""

# Summary
echo "============================================================"
echo "  VERIFICATION SUMMARY"
echo "============================================================"

if [ "$all_present" = true ]; then
    echo "✓ All core files present"
    echo "✓ Project structure verified"
    echo ""
    echo "Next steps:"
    echo "  1. Run system test: ./venv/bin/python3 test_system.py"
    echo "  2. Try demo mode: ./venv/bin/python3 demo.py"
    echo "  3. Run full app: ./venv/bin/python3 main.py"
    echo ""
    echo "For help, see QUICKSTART.md"
else
    echo "✗ Some files are missing"
    echo "Please check the errors above"
fi

echo "============================================================"
