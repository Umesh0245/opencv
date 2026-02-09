
from collections import deque
import time

class GestureSmoothing:
    """Smooths gesture detection to reduce jitter and false positives"""
    
    def __init__(self, window_size=5, confidence_threshold=0.6):
        self.window_size = window_size
        self.confidence_threshold = confidence_threshold
        self.gesture_history = deque(maxlen=window_size)
        self.last_stable_gesture = "None"
        self.last_change_time = time.time()
        self.min_hold_time = 0.3  # Minimum time to hold gesture before considering it stable
        
    def add_gesture(self, gesture):
        """Add a gesture to the smoothing window"""
        self.gesture_history.append(gesture)
        
        # Count occurrences of each gesture in the window
        if len(self.gesture_history) < self.window_size:
            return self.last_stable_gesture
        
        gesture_counts = {}
        for g in self.gesture_history:
            gesture_counts[g] = gesture_counts.get(g, 0) + 1
        
        # Find the most common gesture
        most_common = max(gesture_counts, key=gesture_counts.get)
        confidence = gesture_counts[most_common] / len(self.gesture_history)
        
        # Only change if confidence is high enough and enough time has passed
        current_time = time.time()
        if confidence >= self.confidence_threshold:
            if most_common != self.last_stable_gesture:
                # Check if enough time has passed since last change
                if current_time - self.last_change_time >= self.min_hold_time:
                    self.last_stable_gesture = most_common
                    self.last_change_time = current_time
        
        return self.last_stable_gesture
    
    def reset(self):
        """Reset the smoothing history"""
        self.gesture_history.clear()
        self.last_stable_gesture = "None"
        self.last_change_time = time.time()


class EmotionSmoothing:
    """Smooths emotion detection to reduce jitter"""
    
    def __init__(self, window_size=10):
        self.window_size = window_size
        self.emotion_history = deque(maxlen=window_size)
        self.last_stable_emotion = "Neutral"
        
    def add_emotion(self, emotion):
        """Add an emotion to the smoothing window"""
        self.emotion_history.append(emotion)
        
        if len(self.emotion_history) < 3:  # Need at least 3 frames
            return self.last_stable_emotion
        
        # Count occurrences
        emotion_counts = {}
        for e in self.emotion_history:
            emotion_counts[e] = emotion_counts.get(e, 0) + 1
        
        # Find most common
        most_common = max(emotion_counts, key=emotion_counts.get)
        
        # Update if it appears in at least 40% of recent frames
        if emotion_counts[most_common] / len(self.emotion_history) >= 0.4:
            self.last_stable_emotion = most_common
        
        return self.last_stable_emotion
    
    def reset(self):
        """Reset the smoothing history"""
        self.emotion_history.clear()
        self.last_stable_emotion = "Neutral"
