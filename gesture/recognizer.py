
import math

class HandGestureRecognizer:
    def __init__(self):
        self.finger_tips = [4, 8, 12, 16, 20]
        self.finger_pips = [2, 6, 10, 14, 18] # PIP joints (knuckles roughly)

    def count_fingers(self, lm_list):
        if not lm_list:
            return 0, []
        
        fingers = []

        # Thumb (for right hand) - Check x coordinate relative to other fingers?
        # A simpler check: compare tip x to ip x. But depends on hand (left/right).
        # Assuming Right Hand for simplicity or check handedness.
        # Let's try x-axis check for thumb.
        if lm_list[self.finger_tips[0]][1] > lm_list[self.finger_tips[0] - 1][1]:
             fingers.append(1)
        else:
             fingers.append(0)

        # 4 Fingers
        for id in range(1, 5):
            if lm_list[self.finger_tips[id]][2] < lm_list[self.finger_tips[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)
        
        total_fingers = fingers.count(1)
        return total_fingers, fingers

    def detect_gesture(self, lm_list, handedness_label="Right"):
        if not lm_list or len(lm_list) < 21:
            return "None"

        fingers = []
        
        # Get hand size for normalization (wrist to middle finger base)
        hand_size = math.hypot(
            lm_list[0][1] - lm_list[9][1],
            lm_list[0][2] - lm_list[9][2]
        )
        
        if hand_size < 10:  # Too small, probably detection error
            return "Unknown"
        
        # IMPROVED THUMB DETECTION
        # Use multiple reference points for more accuracy
        thumb_tip = lm_list[4]
        thumb_ip = lm_list[3]
        thumb_mcp = lm_list[2]
        index_mcp = lm_list[5]
        
        # Calculate thumb extension based on distance from palm center
        palm_center_x = (lm_list[0][1] + lm_list[5][1] + lm_list[17][1]) / 3
        
        if handedness_label == "Right":
            # Right hand: thumb extends to the right
            thumb_extended = thumb_tip[1] > thumb_mcp[1] + (hand_size * 0.15)
        else:
            # Left hand: thumb extends to the left
            thumb_extended = thumb_tip[1] < thumb_mcp[1] - (hand_size * 0.15)
        
        fingers.append(1 if thumb_extended else 0)
        
        # IMPROVED FINGER DETECTION (Index, Middle, Ring, Pinky)
        # Use better thresholds based on hand size
        for id in range(1, 5):
            tip_y = lm_list[self.finger_tips[id]][2]
            pip_y = lm_list[self.finger_pips[id]][2]
            mcp_y = lm_list[self.finger_pips[id] - 2][2]  # MCP joint
            
            # Finger is extended if tip is significantly above PIP
            # Use hand size for dynamic threshold
            threshold = hand_size * 0.12
            
            if tip_y < pip_y - threshold:
                fingers.append(1)
            else:
                fingers.append(0)
        
        total_fingers = fingers.count(1)
        
        # Calculate key distances for special gestures (normalized by hand size)
        dist_thumb_index = math.hypot(
            lm_list[4][1] - lm_list[8][1],
            lm_list[4][2] - lm_list[8][2]
        ) / hand_size
        
        dist_thumb_middle = math.hypot(
            lm_list[4][1] - lm_list[12][1],
            lm_list[4][2] - lm_list[12][2]
        ) / hand_size
        
        # GESTURE CLASSIFICATION (Priority order matters!)
        
        # OK Sign: Thumb and Index close, others extended
        if dist_thumb_index < 0.25 and fingers[2] == 1 and fingers[3] == 1 and fingers[4] == 1:
            return "OK / Perfect"
        
        # Pinch: Thumb and Index close, others closed
        if dist_thumb_index < 0.25 and total_fingers == 2:
            return "Pinch / Small"
        
        # Fist: All fingers closed
        if total_fingers == 0:
            return "Fist / Stop / No"
        
        # Open Palm: All fingers extended
        elif total_fingers == 5:
            return "Open Palm / Hello / Yes"
        
        # Victory/Peace: ONLY Index and middle finger up
        elif total_fingers == 2 and fingers[1] == 1 and fingers[2] == 1 and fingers[0] == 0 and fingers[3] == 0 and fingers[4] == 0:
            return "Peace / Victory / Two"
        
        # Pointing: Only index finger up
        elif total_fingers == 1 and fingers[1] == 1:
            return "Pointing / One / Attention"
        
        # Thumbs Up: Only thumb extended, pointing up
        elif total_fingers == 1 and fingers[0] == 1:
            # Check thumb direction
            if lm_list[4][2] < lm_list[2][2] - (hand_size * 0.1):
                return "Thumbs Up / Good / Like"
            else:
                return "Thumbs Down / Bad / Dislike"
        
        # Three: Index, middle, ring fingers up
        elif total_fingers == 3 and fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 1 and fingers[0] == 0:
            return "Three"
        
        # Four: All fingers except thumb
        elif total_fingers == 4 and fingers[0] == 0:
            return "Four"
        
        # Rock/Love: Index and pinky up
        elif fingers[1] == 1 and fingers[4] == 1 and fingers[2] == 0 and fingers[3] == 0:
            if fingers[0] == 1:
                return "I Love You"
            return "Rock / Metal"
        
        # Call Me: Thumb and pinky extended
        elif fingers[0] == 1 and fingers[4] == 1 and total_fingers == 2:
            return "Call Me / Phone"
        
        # Shaka (Hang Loose): Thumb and pinky, relaxed
        elif fingers[0] == 1 and fingers[4] == 1 and fingers[1] == 0 and fingers[2] == 0 and fingers[3] == 0:
            return "Shaka / Hang Loose"
        
        # If we have fingers up but no clear pattern
        if total_fingers > 0:
            return f"{total_fingers} Fingers"
        
        return "Unknown"

    def get_landmarks(self, hand_landmarks, image_shape):
        lm_list = []
        if hand_landmarks:
            for id, lm in enumerate(hand_landmarks.landmark):
                h, w, c = image_shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])
        return lm_list
