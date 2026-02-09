
import cv2
import numpy as np
import os

class ObjectDetector:
    def __init__(self, config_path="object_detection/yolov3-tiny.cfg", weights_path="object_detection/yolov3-tiny.weights", names_path="object_detection/coco.names"):
        self.net = None
        self.classes = []
        self.output_layers = []

        if os.path.exists(config_path) and os.path.exists(weights_path) and os.path.exists(names_path):
            print("[INFO] Loading YOLOv3-Tiny object detection model...")
            self.net = cv2.dnn.readNet(weights_path, config_path)
            
            with open(names_path, "r") as f:
                self.classes = [line.strip() for line in f.readlines()]
                
            layer_names = self.net.getLayerNames()
            self.output_layers = [layer_names[i - 1] for i in self.net.getUnconnectedOutLayers()]
            
            # Generate random colors for each class
            self.colors = np.random.uniform(0, 255, size=(len(self.classes), 3))
        else:
            print("[WARNING] YOLOv3-Tiny model files not found. Object detection disabled.")

    def detect_objects(self, image):
        if self.net is None:
            return image

        height, width, channels = image.shape
        
        # Prepare valid input (scale to 416x416 for YOLO)
        blob = cv2.dnn.blobFromImage(image, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
        self.net.setInput(blob)
        outs = self.net.forward(self.output_layers)

        class_ids = []
        confidences = []
        boxes = []

        # Analyze detections
        for out in outs:
            for detection in out:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                if confidence > 0.3: # Confidence Threshold
                    # Object detected
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)

                    # Rectangle coordinates
                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)

                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)

        # Non-Maximum Suppression (remove overlapping boxes)
        indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
        
        # Draw bounding boxes
        if len(indexes) > 0:
            for i in indexes.flatten():
                x, y, w, h = boxes[i]
                label = str(self.classes[class_ids[i]])
                conf = str(round(confidences[i], 2))
                color = self.colors[class_ids[i]]
                
                cv2.rectangle(image, (x, y), (x + w, y + h), color, 2)
                cv2.putText(image, f"{label} {conf}", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        return image
