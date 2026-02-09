
import threading
import queue

class TextToSpeech:
    def __init__(self):
        self.engine = None
        self.speech_queue = queue.Queue()
        self.last_spoken = ""
        
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 150)  # Speed of speech
            self.engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
            
            # Start speech worker thread
            self.worker_thread = threading.Thread(target=self._speech_worker, daemon=True)
            self.worker_thread.start()
            print("[INFO] Text-to-Speech initialized successfully.")
        except Exception as e:
            print(f"[WARNING] Text-to-Speech not available: {e}")
    
    def _speech_worker(self):
        """Background worker to process speech queue"""
        while True:
            try:
                text = self.speech_queue.get()
                if text and self.engine:
                    self.engine.say(text)
                    self.engine.runAndWait()
                self.speech_queue.task_done()
            except Exception as e:
                print(f"[ERROR] Speech error: {e}")
    
    def speak(self, text, force=False):
        """Add text to speech queue (non-blocking)"""
        if not self.engine or not text:
            return
        
        # Avoid repeating the same message
        if text != self.last_spoken or force:
            self.speech_queue.put(text)
            self.last_spoken = text
    
    def speak_gesture(self, gesture):
        """Speak gesture recognition result"""
        if gesture and gesture not in ["None", "Unknown"]:
            self.speak(f"Gesture detected: {gesture}")
    
    def speak_emotion(self, emotion):
        """Speak emotion detection result"""
        if emotion and emotion not in ["No Face", "Neutral"]:
            self.speak(f"Emotion: {emotion}")
