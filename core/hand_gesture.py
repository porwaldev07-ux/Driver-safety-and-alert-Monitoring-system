import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import time
import math

class HandGestureDetector:
    def __init__(self, model_path, config):
        self.config = config
        self.thresholds = config['thresholds']
        
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=2,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        
        # State
        self.gesture_start_time = None
        self.sos_triggered = False
        self.email_sent = False
        self.last_gesture_detected = False
        self.last_trigger_time = 0
        self.cooldown_duration = self.config['thresholds'].get('sos_cooldown', 300.0)

    def detect_namaste(self, frame):
        """Detect Namaste gesture and track hold time."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        
        result = self.detector.detect(mp_image)
        
        gesture_detected = False
        hand_positions = []
        
        if len(result.hand_landmarks) == 2:
            hand1 = result.hand_landmarks[0]
            hand2 = result.hand_landmarks[1]
            
            # Check if Namaste
            if self._is_namaste_pose(hand1, hand2):
                gesture_detected = True
                
                # Get center for UI
                h, w = frame.shape[:2]
                cx1 = int(hand1[0].x * w)
                cy1 = int(hand1[0].y * h)
                cx2 = int(hand2[0].x * w)
                cy2 = int(hand2[0].y * h)
                hand_positions = [(cx1, cy1), (cx2, cy2)]

        # Update Timer
        current_time = time.time()
        hold_progress = 0.0
        
        # Reset trigger flag each frame (it's a pulse) unless we just triggered
        self.sos_triggered = False 
        
        # Check cooldown
        in_cooldown = (current_time - self.last_trigger_time) < self.cooldown_duration
        
        if gesture_detected and not in_cooldown:
            if self.gesture_start_time is None:
                self.gesture_start_time = current_time
            
            elapsed = current_time - self.gesture_start_time
            hold_progress = min(1.0, elapsed / self.thresholds['sos_hold_time'])
            
            if elapsed >= self.thresholds['sos_hold_time']:
                self.sos_triggered = True
                self.last_trigger_time = current_time
                self.gesture_start_time = None # Reset timer after trigger
        else:
            self.gesture_start_time = None
            hold_progress = 0.0
            if in_cooldown and gesture_detected:
                # Show full circle if in cooldown? Or just 0?
                # Let's show 0 so user knows it wont trigger, or maybe a gray circle?
                # For now, just 0.
                pass
            
        return {
            'gesture_detected': gesture_detected,
            'hold_progress': hold_progress,
            'sos_triggered': self.sos_triggered,
            'email_sent': self.email_sent,
            'hand_positions': hand_positions,
            'all_landmarks': result.hand_landmarks # List of hand landmarks
        }

    def _is_namaste_pose(self, hand1, hand2):
        # MediaPipe Hands:
        # 0: Wrist
        # 4: Thumb tip
        # 8: Index tip
        # 12: Middle tip
        # 16: Ring tip
        # 20: Pinky tip
        
        # 1. Distances between corresponding landmarks of both hands
        wrist1, wrist2 = hand1[0], hand2[0]
        middle1, middle2 = hand1[12], hand2[12]
        pinky1, pinky2 = hand1[20], hand2[20]
        thumb1, thumb2 = hand1[4], hand2[4]
        
        # Calculate Euclidean distances
        def dist(p1, p2):
            return math.hypot(p1.x - p2.x, p1.y - p2.y)
            
        d_wrist = dist(wrist1, wrist2)
        d_middle = dist(middle1, middle2)
        
        # 2. Logic for "Hollow Namaste":
        # - Fingertips should be CLOSE (touching)
        # - Wrists should be separated (creating the "hollow" gap)
        # - Hands should generally be upright
        
        # Thresholds (relative to hand size? approximated in normalized coords)
        # 0.05 is remarkably close (touching), 0.2 is separated
        
        TIPS_TOUCHING_THRESH = 0.08
        WRISTS_APART_THRESH = 0.15 # Minimum gap for "hollow"
        
        # Check tips are touching (Middle fingers are good proxy for top of hand)
        tips_touching = d_middle < TIPS_TOUCHING_THRESH
        
        # Check wrists are APART (The "Hollow" part)
        wrists_apart = d_wrist > WRISTS_APART_THRESH
        
        # Check general vertical alignment (wrists below tips)
        # Note: y increases downwards in image coords
        upright = (wrist1.y > middle1.y) and (wrist2.y > middle2.y)
        
        if tips_touching and wrists_apart and upright:
            return True
            
        return False
