#!/usr/bin/env python3
"""
Demo mode using a static image or generated frames
Useful for testing without camera access
"""

import cv2
import mediapipe as mp
import numpy as np
import time
from collections import deque

from gesture.recognizer import HandGestureRecognizer
from emotion.detector import EmotionDetector
from utils.communication import GestureTranslator, VisualFeedback

def create_demo_frame(width=640, height=480, frame_num=0):
    """Create a demo frame with some visual content"""
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Gradient background
    for y in range(height):
        color_val = int(30 + (y / height) * 50)
        frame[y, :] = (color_val, color_val // 2, color_val // 3)
    
    # Add some text
    cv2.putText(frame, "DEMO MODE - No Camera", (width//2 - 200, height//2), 
               cv2.FONT_HERSHEY_DUPLEX, 1, (255, 255, 255), 2)
    cv2.putText(frame, "Use a real camera for full functionality", (width//2 - 250, height//2 + 40), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 1)
    cv2.putText(frame, f"Frame: {frame_num}", (20, height - 20), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1)
    
    # Animated circle
    cx = int(width//2 + 100 * np.sin(frame_num * 0.05))
    cy = int(height//2 + 50 * np.cos(frame_num * 0.05))
    cv2.circle(frame, (cx, cy), 30, (0, 255, 255), -1)
    
    return frame

def main():
    print("\n" + "="*60)
    print("  AI SIGN LANGUAGE ASSISTANT - DEMO MODE")
    print("="*60)
    print("\nThis is demo mode without camera input.")
    print("To use the full application with camera:")
    print("  1. Grant camera permissions (see CAMERA_SETUP.md)")
    print("  2. Run: ./venv/bin/python3 main.py")
    print("\nControls:")
    print("  'q' - Quit")
    print("\nStarting demo...\n")
    
    # Initialize components
    mp_holistic = mp.solutions.holistic
    mp_drawing = mp.solutions.drawing_utils
    mp_drawing_styles = mp.solutions.drawing_styles
    
    hand_recognizer = HandGestureRecognizer()
    emotion_detector = EmotionDetector()
    gesture_translator = GestureTranslator()
    
    width, height = 640, 480
    visual_feedback = VisualFeedback(width, height)
    
    frame_num = 0
    prev_time = time.time()
    
    print("Demo running. Press 'q' to quit.")
    
    with mp_holistic.Holistic(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        refine_face_landmarks=True
    ) as holistic:
        
        while True:
            # Create demo frame
            image = create_demo_frame(width, height, frame_num)
            frame_num += 1
            
            # Process with MediaPipe (will likely find nothing in demo frame)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = holistic.process(image_rgb)
            image = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
            
            # Simulate some detections for demo
            gesture_left = "None"
            gesture_right = "None"
            emotion = "Demo Mode"
            
            # Add demo message
            cv2.putText(image, "Connect a camera for real-time detection", 
                       (width//2 - 220, height - 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (100, 255, 100), 1)
            
            # Calculate FPS
            curr_time = time.time()
            fps = 1 / (curr_time - prev_time) if prev_time > 0 else 0
            prev_time = curr_time
            
            # Create info panel
            sentence = "Demo - No gestures detected"
            info_panel = visual_feedback.create_info_panel(
                gesture_left, gesture_right, emotion, fps, sentence
            )
            
            # Combine
            combined = np.vstack([image, info_panel])
            
            cv2.imshow('AI Sign Language Assistant - DEMO', combined)
            
            if cv2.waitKey(30) & 0xFF == ord('q'):
                break
            
            # Limit frame rate
            time.sleep(0.03)
    
    cv2.destroyAllWindows()
    print("\nDemo ended. Thank you!")

if __name__ == "__main__":
    main()
