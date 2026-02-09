
#!/bin/bash
mkdir -p object_detection

echo "Downloading YOLOv3-Tiny Weights..."
curl -L -o object_detection/yolov3-tiny.weights "https://pjreddie.com/media/files/yolov3-tiny.weights"

echo "Downloading YOLOv3-Tiny Config..."
curl -L -o object_detection/yolov3-tiny.cfg "https://raw.githubusercontent.com/pjreddie/darknet/master/cfg/yolov3-tiny.cfg"

echo "Downloading COCO Names..."
curl -L -o object_detection/coco.names "https://raw.githubusercontent.com/pjreddie/darknet/master/data/coco.names"

# Verify downloads
if [ -s object_detection/yolov3-tiny.weights ] && [ -s object_detection/yolov3-tiny.cfg ]; then
    echo "YOLOv3-Tiny files downloaded successfully."
else
    echo "Failed to download YOLOv3-Tiny files."
    exit 1
fi
