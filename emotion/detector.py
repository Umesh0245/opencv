
import math

class EmotionDetector:
    def __init__(self):
        # MediaPipe Face Mesh landmarks indices for key features
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]
        self.LIPS_OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]
        
    def get_landmarks(self, face_landmarks, img_w, img_h):
        if not face_landmarks:
            return None
        
        points = []
        for lm in face_landmarks.landmark:
            points.append([int(lm.x * img_w), int(lm.y * img_h)])
        return points

    def detect_emotion(self, points):
        if not points or len(points) < 468:
            return "No Face"

        try:
            # Key facial landmark indices (MediaPipe Face Mesh)
            # Mouth: 61 (left), 291 (right), 0 (top center), 17 (bottom center), 13 (upper lip), 14 (lower lip)
            # Eyes: Left - 33, 133, 159, 145 | Right - 362, 263, 386, 374
            # Eyebrows: Left - 70, 63, 105, 107 | Right - 300, 293, 334, 336
            # Nose: 1 (tip), 4 (bridge)
            # Face: 10 (forehead), 152 (chin), 234 (left cheek), 454 (right cheek)
            
            # === DISTANCE CALCULATIONS ===
            
            # Mouth measurements
            mouth_left = points[61]
            mouth_right = points[291]
            mouth_top = points[13]
            mouth_bottom = points[14]
            
            mouth_width = math.hypot(
                mouth_left[0] - mouth_right[0],
                mouth_left[1] - mouth_right[1]
            )
            
            mouth_height = math.hypot(
                mouth_top[0] - mouth_bottom[0],
                mouth_top[1] - mouth_bottom[1]
            )
            
            # Face dimensions for normalization
            face_height = math.hypot(
                points[10][0] - points[152][0],
                points[10][1] - points[152][1]
            )
            
            face_width = math.hypot(
                points[234][0] - points[454][0],
                points[234][1] - points[454][1]
            )
            
            if face_height == 0 or face_width == 0:
                return "Neutral"
            
            # Eye measurements (both eyes for better accuracy)
            # Left eye
            left_eye_height = math.hypot(
                points[159][0] - points[145][0],
                points[159][1] - points[145][1]
            )
            left_eye_width = math.hypot(
                points[33][0] - points[133][0],
                points[33][1] - points[133][1]
            )
            
            # Right eye
            right_eye_height = math.hypot(
                points[386][0] - points[374][0],
                points[386][1] - points[374][1]
            )
            right_eye_width = math.hypot(
                points[362][0] - points[263][0],
                points[362][1] - points[263][1]
            )
            
            # Average eye aspect ratio
            left_ear = left_eye_height / left_eye_width if left_eye_width > 0 else 0
            right_ear = right_eye_height / right_eye_width if right_eye_width > 0 else 0
            avg_ear = (left_ear + right_ear) / 2
            
            # Eyebrow positions (for surprise, anger, sadness)
            left_eyebrow_inner = points[70]
            left_eyebrow_outer = points[63]
            left_eye_top = points[159]
            
            right_eyebrow_inner = points[300]
            right_eyebrow_outer = points[293]
            right_eye_top = points[386]
            
            # Eyebrow to eye distance (raised = surprise, lowered = anger/sad)
            left_brow_dist = left_eye_top[1] - left_eyebrow_inner[1]
            right_brow_dist = right_eye_top[1] - right_eyebrow_inner[1]
            avg_brow_dist = (left_brow_dist + right_brow_dist) / 2
            
            # === NORMALIZE MEASUREMENTS ===
            
            mouth_width_ratio = mouth_width / face_width
            mouth_height_ratio = mouth_height / face_height
            mouth_aspect_ratio = mouth_height / mouth_width if mouth_width > 0 else 0
            eyebrow_ratio = avg_brow_dist / face_height
            
            # Mouth corner curvature (smile vs frown)
            # Compare mouth corners Y position to mouth center
            mouth_center_y = (mouth_top[1] + mouth_bottom[1]) / 2
            mouth_corners_y = (mouth_left[1] + mouth_right[1]) / 2
            mouth_curvature = (mouth_center_y - mouth_corners_y) / face_height
            
            # === EMOTION CLASSIFICATION ===
            # Using improved thresholds and combinations
            
            # EYES CLOSED
            if avg_ear < 0.15:
                return "Eyes Closed"
            
            # SURPRISE: Wide eyes + raised eyebrows + open mouth
            if avg_ear > 0.35 and eyebrow_ratio > 0.08 and mouth_height_ratio > 0.10:
                return "Surprise / Shocked"
            
            # HAPPY / SMILE: Wide mouth + corners up
            if mouth_width_ratio > 0.40:
                if mouth_curvature > 0.01:  # Corners higher than center
                    if mouth_height_ratio > 0.08:
                        return "Happy / Laughing"
                    else:
                        return "Happy / Smiling"
                else:
                    return "Happy"
            
            # SAD: Mouth corners down + eyebrows slightly down + narrow mouth
            if mouth_curvature < -0.008 and eyebrow_ratio < 0.055 and mouth_width_ratio < 0.36:
                return "Sad / Unhappy"
            
            # ANGRY: Eyebrows lowered + tense mouth + narrow eyes
            if eyebrow_ratio < 0.045 and mouth_width_ratio < 0.37 and avg_ear < 0.25:
                return "Angry / Annoyed"
            
            # DISGUST: Nose wrinkled + upper lip raised + eyebrows slightly down
            if mouth_top[1] < mouth_bottom[1] - (face_height * 0.02) and eyebrow_ratio < 0.06:
                return "Disgust"
            
            # FEAR: Wide eyes + raised eyebrows + mouth slightly open
            if avg_ear > 0.30 and eyebrow_ratio > 0.075 and mouth_height_ratio > 0.05:
                return "Fear / Worried"
            
            # TALKING / MOUTH OPEN
            if mouth_aspect_ratio > 0.35 and mouth_height_ratio > 0.08:
                return "Talking / Mouth Open"
            
            # THINKING / CONCENTRATED (slightly narrowed eyes, neutral mouth)
            if avg_ear < 0.22 and 0.35 < mouth_width_ratio < 0.40:
                return "Thinking / Focused"
            
            # Default to Neutral if no strong emotion detected
            return "Neutral / Calm"
            
        except (IndexError, ZeroDivisionError, KeyError) as e:
            return "Neutral"
