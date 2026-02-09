
import cv2
import mediapipe as mp
import time
from collections import deque
import numpy as np

# Import our modules
from gesture.recognizer import HandGestureRecognizer
from emotion.detector import EmotionDetector
from track.tracker import CentroidTracker
from object_detection.detector import ObjectDetector
from utils.text_to_speech import TextToSpeech
from utils.communication import GestureTranslator, VisualFeedback
from utils.smoothing import GestureSmoothing, EmotionSmoothing
from utils.visual_3d import Visual3DEffects

def main():
    # Initialize MediaPipe Holistic
    mp_holistic = mp.solutions.holistic
    mp_drawing = mp.solutions.drawing_utils
    mp_drawing_styles = mp.solutions.drawing_styles

    # Initialize our Recognizers
    hand_recognizer = HandGestureRecognizer()
    emotion_detector = EmotionDetector()
    object_detector = ObjectDetector()
    
    # Initialize Communication Tools
    tts = TextToSpeech()
    gesture_translator = GestureTranslator()
    
    # Initialize Smoothing (reduces jitter and false detections)
    gesture_smoother_right = GestureSmoothing(window_size=5, confidence_threshold=0.6)
    gesture_smoother_left = GestureSmoothing(window_size=5, confidence_threshold=0.6)
    emotion_smoother = EmotionSmoothing(window_size=10)
    
    # Initialize 3D Visual Effects
    visual_3d = Visual3DEffects()
    
    # Tracking
    trail_points = deque(maxlen=64)



    # Initialize Webcam with retry logic
    print("Attempting to open camera...")
    cap = cv2.VideoCapture(0)
    
    # Try multiple times in case of permission delays
    retry_count = 0
    max_retries = 3
    
    while not cap.isOpened() and retry_count < max_retries:
        print(f"Camera not ready, retrying... ({retry_count + 1}/{max_retries})")
        time.sleep(1)
        cap = cv2.VideoCapture(0)
        retry_count += 1
    
    if not cap.isOpened():
        print("\n" + "="*60)
        print("ERROR: Could not open webcam.")
        print("="*60)
        print("\nPossible solutions:")
        print("1. Grant camera permission to Terminal:")
        print("   - Open System Settings → Privacy & Security → Camera")
        print("   - Enable 'Terminal' or your terminal app")
        print("   - Restart terminal and try again")
        print("\n2. Run from VS Code instead:")
        print("   - Open this folder in VS Code")
        print("   - Run from VS Code's terminal")
        print("\n3. Try demo mode (no camera needed):")
        print("   ./venv/bin/python3 demo.py")
        print("\n4. Check if another app is using the camera")
        print("   (Close PhotoBooth, Zoom, etc.)")
        print("="*60)
        return

    # Set camera resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    visual_feedback = VisualFeedback(width, height)

    print("\n" + "="*60)
    print("  AI SIGN LANGUAGE ASSISTANT FOR DEAF & MUTE COMMUNICATION")
    print("="*60)
    print("\nFeatures:")
    print("  • Hand Gesture Recognition (Sign Language)")
    print("  • Emotion Detection")
    print("  • Human Pose Tracking")
    print("  • Object Detection")
    print("  • Text-to-Speech for Accessibility")
    print("\nControls:")
    print("  'q' - Quit")
    print("  'c' - Clear message sentence")
    print("  's' - Speak current sentence")
    print("  'o' - Toggle object detection")
    print("\nStarting...\n")

    # State variables
    object_detection_enabled = False
    last_speech_time = 0
    speech_cooldown = 3.0  # seconds between automatic speech

    with mp_holistic.Holistic(
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5,
        refine_face_landmarks=True
    ) as holistic:
        
        prev_time = 0
        
        while cap.isOpened():
            success, image = cap.read()
            if not success:
                print("\n⚠️  Camera opened but cannot read frames!")
                print("This usually means:")
                print("  • Camera permission not fully granted")
                print("  • Another app is using the camera")
                print("\nTrying to continue...")
                time.sleep(0.1)
                continue

            # Flip image horizontally for selfie-view
            image = cv2.flip(image, 1)

            # Performance: Mark writeable False to pass by reference
            image.flags.writeable = False
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = holistic.process(image_rgb)

            # Draw annotations
            image.flags.writeable = True
            image = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)

            h, w, c = image.shape
            
            # --- Object Detection (Optional) ---
            if object_detection_enabled:
                try:
                    object_detector.detect_objects(image)
                except Exception as e:
                    pass

            # --- Hand Gesture Recognition ---
            gesture_right_raw = "None"
            gesture_left_raw = "None"
            
            # Right Hand
            if results.right_hand_landmarks:
                mp_drawing.draw_landmarks(
                    image,
                    results.right_hand_landmarks,
                    mp_holistic.HAND_CONNECTIONS,
                    mp_drawing_styles.get_default_hand_landmarks_style(),
                    mp_drawing_styles.get_default_hand_connections_style())
                
                lm_list_right = hand_recognizer.get_landmarks(results.right_hand_landmarks, (h, w, c))
                gesture_right_raw = hand_recognizer.detect_gesture(lm_list_right, "Right")
            
            # Apply smoothing to right hand gesture
            gesture_right = gesture_smoother_right.add_gesture(gesture_right_raw)
            
            # Add to translator (only if not "None" or "Unknown")
            if gesture_right not in ["None", "Unknown"]:
                gesture_translator.add_gesture(gesture_right)

            # Left Hand
            if results.left_hand_landmarks:
                mp_drawing.draw_landmarks(
                    image,
                    results.left_hand_landmarks,
                    mp_holistic.HAND_CONNECTIONS,
                    mp_drawing_styles.get_default_hand_landmarks_style(),
                    mp_drawing_styles.get_default_hand_connections_style())
                
                lm_list_left = hand_recognizer.get_landmarks(results.left_hand_landmarks, (h, w, c))
                gesture_left_raw = hand_recognizer.detect_gesture(lm_list_left, "Left")
            
            # Apply smoothing to left hand gesture
            gesture_left = gesture_smoother_left.add_gesture(gesture_left_raw)
            
            # Prefer right hand for translation, but use left if right is not detected
            if gesture_right in ["None", "Unknown"] and gesture_left not in ["None", "Unknown"]:
                gesture_translator.add_gesture(gesture_left)

            # --- Emotion Recognition ---
            emotion_raw = "No Face"
            if results.face_landmarks:
                mp_drawing.draw_landmarks(
                    image,
                    results.face_landmarks,
                    mp_holistic.FACEMESH_TESSELATION,
                    landmark_drawing_spec=None,
                    connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_tesselation_style())
                
                face_points = emotion_detector.get_landmarks(results.face_landmarks, w, h)
                emotion_raw = emotion_detector.detect_emotion(face_points)
            
            # Apply smoothing to emotion
            emotion = emotion_smoother.add_emotion(emotion_raw)
            
            # --- 3D Visual Effects ---
            # Get hand centers and landmarks for 3D effects
            left_hand_center = None
            right_hand_center = None
            
            if results.left_hand_landmarks:
                # Get wrist position as hand center
                wrist = results.left_hand_landmarks.landmark[0]
                left_hand_center = (int(wrist.x * w), int(wrist.y * h))
            
            if results.right_hand_landmarks:
                # Get wrist position as hand center
                wrist = results.right_hand_landmarks.landmark[0]
                right_hand_center = (int(wrist.x * w), int(wrist.y * h))
            
            # Draw all 3D effects
            image = visual_3d.draw_all_effects(
                image,
                left_hand_center,
                right_hand_center,
                results.left_hand_landmarks,
                results.right_hand_landmarks,
                (h, w, c)
            )

            # --- Human Pose Detection & Tracking ---
            if results.pose_landmarks:
                # Draw pose
                mp_drawing.draw_landmarks(
                    image,
                    results.pose_landmarks,
                    mp_holistic.POSE_CONNECTIONS,
                    landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style())

                # Track center point (hips)
                try:
                    left_hip = results.pose_landmarks.landmark[23]
                    right_hip = results.pose_landmarks.landmark[24]
                    
                    cx = int((left_hip.x + right_hip.x) / 2 * w)
                    cy = int((left_hip.y + right_hip.y) / 2 * h)
                    
                    trail_points.appendleft((cx, cy))
                    
                    # Draw movement trail
                    for i in range(1, len(trail_points)):
                        if trail_points[i - 1] is None or trail_points[i] is None:
                            continue
                        thickness = int(np.sqrt(64 / float(i + 1)) * 2.5)
                        cv2.line(image, trail_points[i - 1], trail_points[i], (255, 100, 0), thickness)
                    
                    # Draw center point
                    cv2.circle(image, (cx, cy), 5, (0, 255, 255), -1)

                except (IndexError, AttributeError):
                    pass

            # --- Text-to-Speech (Automatic with cooldown) ---
            current_time = time.time()
            if current_time - last_speech_time > speech_cooldown:
                if gesture_right not in ["None", "Unknown"]:
                    meaning = gesture_translator.get_meaning(gesture_right)
                    tts.speak(meaning)
                    last_speech_time = current_time
                elif gesture_left not in ["None", "Unknown"]:
                    meaning = gesture_translator.get_meaning(gesture_left)
                    tts.speak(meaning)
                    last_speech_time = current_time

            # --- FPS Calculation ---
            curr_time = time.time()
            fps = 1 / (curr_time - prev_time) if prev_time > 0 else 0
            prev_time = curr_time

            # --- Visual Feedback Panel ---
            sentence = gesture_translator.get_sentence()
            info_panel = visual_feedback.create_info_panel(
                gesture_left, gesture_right, emotion, fps, sentence
            )
            
            # Combine image and panel
            combined = np.vstack([image, info_panel])

            # Display status indicators
            if object_detection_enabled:
                cv2.putText(combined, "OBJ DETECT: ON", (10, h + 20), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

            cv2.imshow('AI Sign Language Assistant', combined)

            # --- Keyboard Controls ---
            key = cv2.waitKey(5) & 0xFF
            
            if key == ord('q'):
                print("\nExiting...")
                break
            elif key == ord('c'):
                gesture_translator.clear_sentence()
                print("Message cleared.")
            elif key == ord('s'):
                if sentence:
                    tts.speak(sentence, force=True)
                    print(f"Speaking: {sentence}")
            elif key == ord('o'):
                object_detection_enabled = not object_detection_enabled
                status = "ON" if object_detection_enabled else "OFF"
                print(f"Object Detection: {status}")

    cap.release()
    cv2.destroyAllWindows()
    print("\nThank you for using AI Sign Language Assistant!")

if __name__ == "__main__":
    main()
