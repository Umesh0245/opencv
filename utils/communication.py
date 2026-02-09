
import cv2
import numpy as np
from collections import deque
import time

class GestureTranslator:
    """Translates hand gestures to meaningful text for communication"""
    
    def __init__(self):
        # Common sign language gestures mapped to conversational meanings
        self.gesture_meanings = {
            "Fist / Stop / No": "Stop / No / Wait",
            "Open Palm / Hello / Yes": "Hello / Yes / Okay",
            "Peace / Victory / Two": "Peace / Two / Victory",
            "Pointing / One / Attention": "Look / One / Attention",
            "Thumbs Up / Good / Like": "Good / Yes / I Like",
            "Thumbs Down / Bad / Dislike": "Bad / No / I Don't Like",
            "Three": "Three",
            "Four": "Four",
            "OK / Perfect": "Okay / Perfect / Good",
            "Rock / Metal": "Rock On",
            "I Love You": "I Love You",
            "Call Me / Phone": "Call Me / Phone",
            "Shaka / Hang Loose": "Relax / Hang Loose",
            "Pinch / Small": "Small / Little Bit",
            # Common conversational needs
            "1 Fingers": "One",
            "2 Fingers": "Two",
            "3 Fingers": "Three",
            "4 Fingers": "Four",
            "5 Fingers": "Five",
        }
        
        # Gesture history for sentence building
        self.gesture_history = deque(maxlen=10)
        self.last_gesture = None
        self.gesture_start_time = None
        self.hold_duration = 0
        self.sentence = []
        
    def add_gesture(self, gesture):
        """Add detected gesture to history"""
        current_time = time.time()
        
        if gesture == self.last_gesture:
            # Same gesture held
            if self.gesture_start_time:
                self.hold_duration = current_time - self.gesture_start_time
        else:
            # New gesture detected
            if self.last_gesture and self.last_gesture not in ["None", "Unknown"]:
                # Previous gesture was held for sufficient time
                if self.hold_duration > 1.0:  # 1 second threshold
                    meaning = self.gesture_meanings.get(self.last_gesture, self.last_gesture)
                    self.sentence.append(meaning)
                    self.gesture_history.append((self.last_gesture, meaning, self.hold_duration))
            
            self.last_gesture = gesture
            self.gesture_start_time = current_time
            self.hold_duration = 0
    
    def get_sentence(self):
        """Get the current sentence built from gestures"""
        return " → ".join(self.sentence)
    
    def clear_sentence(self):
        """Clear the current sentence"""
        self.sentence = []
    
    def get_meaning(self, gesture):
        """Get the meaning of a gesture"""
        return self.gesture_meanings.get(gesture, gesture)


class VisualFeedback:
    """Provides visual feedback overlays on the video feed"""
    
    def __init__(self, width=640, height=480):
        self.width = width
        self.height = height
        self.panel_height = 200
        
    def create_info_panel(self, gesture_left, gesture_right, emotion, fps, sentence=""):
        """Create an information panel overlay"""
        panel = np.zeros((self.panel_height, self.width, 3), dtype=np.uint8)
        panel[:] = (40, 40, 40)  # Dark gray background
        
        # Title
        cv2.putText(panel, "AI Sign Language Assistant", (10, 30), 
                   cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 2)
        
        # Divider line
        cv2.line(panel, (0, 45), (self.width, 45), (100, 100, 100), 2)
        
        # Left Hand
        cv2.putText(panel, "Left Hand:", (10, 75), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1)
        cv2.putText(panel, gesture_left, (150, 75), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Right Hand
        cv2.putText(panel, "Right Hand:", (10, 105), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1)
        cv2.putText(panel, gesture_right, (150, 105), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Emotion
        cv2.putText(panel, "Emotion:", (10, 135), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1)
        cv2.putText(panel, emotion, (150, 135), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 150, 255), 2)
        
        # FPS
        cv2.putText(panel, f"FPS: {int(fps)}", (self.width - 120, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
        # Sentence/Message
        if sentence:
            cv2.putText(panel, "Message:", (10, 165), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
            # Truncate if too long
            display_sentence = sentence if len(sentence) < 60 else sentence[:57] + "..."
            cv2.putText(panel, display_sentence, (10, 190), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 200, 100), 1)
        
        return panel
    
    def draw_gesture_indicator(self, image, gesture, position, hand_label):
        """Draw a gesture indicator on the image"""
        x, y = position
        
        # Background box
        box_width = 200
        box_height = 60
        overlay = image.copy()
        cv2.rectangle(overlay, (x, y), (x + box_width, y + box_height), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, image, 0.4, 0, image)
        
        # Border
        cv2.rectangle(image, (x, y), (x + box_width, y + box_height), (0, 255, 0), 2)
        
        # Text
        cv2.putText(image, hand_label, (x + 10, y + 25), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(image, gesture, (x + 10, y + 50), 
                   cv2.FONT_HERSHEY_DUPLEX, 0.6, (0, 255, 0), 2)
        
        return image
