import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import time
from collections import deque
import math

class FaceMonitor:
    def __init__(self, model_path, config):
        self.config = config
        self.thresholds = config['thresholds']
        
        # Initialize MediaPipe Face Landmarker
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            num_faces=1,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
        )
        self.detector = vision.FaceLandmarker.create_from_options(options)
        
        # Indices
        self.LEFT_EYE = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE = [362, 385, 387, 263, 373, 380]
        self.MOUTH_UPPER = 13
        self.MOUTH_LOWER = 14
        self.MOUTH_LEFT = 61
        self.MOUTH_RIGHT = 291
        
        # State variables
        self.ear_history = deque(maxlen=300)
        self.long_blink_times = deque()
        self.blink_count = 0
        self.closed_start_time = None
        self.is_closed = False
        self.mouth_open_start_time = None
        self.head_away_start_time = None
        self.no_face_start_time = None
        
        # Current status
        self.sleep_detected = False
        self.sleepy_detected = False
        self.yawn_detected = False
        self.focus_alert = False

    def detect(self, frame):
        """Process frame and return detection metrics."""
        h, w = frame.shape[:2]
        current_time = time.time()
        
        # Convert to RGB for MediaPipe
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        
        # Detect
        result = self.detector.detect(mp_image)
        
        detection_data = {
            'face_detected': False,
            'avg_ear': 0.0,
            'mar': 0.0,
            'yaw': 0.0,
            'blink_detected': False,
            'blink_duration': 0.0,
            'is_closed': False,
            'sleep_detected': False,
            'sleepy_detected': False,
            'yawn_detected': False,
            'focus_alert': False,
            'landmarks': None
        }

        if result.face_landmarks:
            face = result.face_landmarks[0]
            detection_data['face_detected'] = True
            detection_data['landmarks'] = face
            self.no_face_start_time = None
            
            # 1. Calculate EAR
            left_ear, _ = self.compute_ear(face, self.LEFT_EYE, w, h)
            right_ear, _ = self.compute_ear(face, self.RIGHT_EYE, w, h)
            avg_ear = (left_ear + right_ear) / 2.0
            detection_data['avg_ear'] = avg_ear
            self.ear_history.append((current_time, avg_ear))
            
            # 2. Calculate MAR
            mar = self.compute_mar(face, w, h)
            detection_data['mar'] = mar
            
            # 3. Head Pose
            yaw = self.estimate_head_pose(face, w, h)
            detection_data['yaw'] = yaw
            
            # 4. Update States
            self._update_eye_state(avg_ear, current_time, detection_data)
            self._update_yawn_state(mar, current_time, detection_data)
            self._update_attention_state(yaw, current_time, detection_data)
            
        else:
            # Handle no face
            self.ear_history.append((current_time, 0.0))
            self._handle_no_face(current_time, detection_data)
        
        # Update persistent flags from internal state
        detection_data['sleep_detected'] = self.sleep_detected
        detection_data['sleepy_detected'] = self.sleepy_detected
        detection_data['ear_history'] = list(self.ear_history)
        detection_data['blink_count'] = self.blink_count
        
        return detection_data

    def _update_eye_state(self, ear, current_time, data):
        # Blink/Closed Logic
        if ear < self.thresholds['ear_threshold']:
            if not self.is_closed:
                self.closed_start_time = current_time
                self.is_closed = True
            
            # Check for drowsy (eyes closed too long)
            duration = current_time - self.closed_start_time
            if duration >= self.thresholds['sleep_time']:
                self.sleep_detected = True
        else:
            if self.is_closed:
                # Eyes just opened
                duration = current_time - (self.closed_start_time or current_time)
                self.is_closed = False
                self.sleep_detected = False
                self.closed_start_time = None
                
                # Check if valid blink
                if self.thresholds['min_blink_time'] <= duration <= self.thresholds['max_blink_time']:
                    self.blink_count += 1
                    data['blink_detected'] = True
                    data['blink_duration'] = duration
                    
                    # Check for long blink (sleepy sign)
                    if self.thresholds['long_blink_min'] <= duration <= self.thresholds['long_blink_max']:
                        self.long_blink_times.append(current_time)

        data['is_closed'] = self.is_closed

        # Sleepy Logic (Multiple long blinks)
        while self.long_blink_times and current_time - self.long_blink_times[0] > self.thresholds['sleepy_window']:
            self.long_blink_times.popleft()
        
        self.sleepy_detected = len(self.long_blink_times) >= self.thresholds['sleepy_blink_count']

    def _update_yawn_state(self, mar, current_time, data):
        if mar > self.thresholds['mar_threshold']:
            if self.mouth_open_start_time is None:
                self.mouth_open_start_time = current_time
            elif current_time - self.mouth_open_start_time >= self.thresholds['yawn_time']:
                self.yawn_detected = True
        else:
            self.mouth_open_start_time = None
            self.yawn_detected = False
            
        data['yawn_detected'] = self.yawn_detected

    def _update_attention_state(self, yaw, current_time, data):
        if abs(yaw) > self.thresholds['yaw_threshold_degrees']:
            if self.head_away_start_time is None:
                self.head_away_start_time = current_time
            elif current_time - self.head_away_start_time >= self.thresholds['inattention_time']:
                self.focus_alert = True
        else:
            self.head_away_start_time = None
            self.focus_alert = False
            
        data['focus_alert'] = self.focus_alert

    def _handle_no_face(self, current_time, data):
        if self.no_face_start_time is None:
            self.no_face_start_time = current_time
        elif current_time - self.no_face_start_time >= self.thresholds['inattention_time']:
            self.focus_alert = True
            
        data['focus_alert'] = self.focus_alert
        # Reset other states
        self.is_closed = False
        self.mouth_open_start_time = None
        self.head_away_start_time = None

    def compute_ear(self, face, indices, w, h):
        pts = []
        for idx in indices:
            lm = face[idx]
            pts.append((int(lm.x * w), int(lm.y * h)))
            
        # Euclidean distance
        def dist(p1, p2):
            return math.hypot(p1[0] - p2[0], p1[1] - p2[1])
            
        A = dist(pts[1], pts[5])
        B = dist(pts[2], pts[4])
        C = dist(pts[0], pts[3])
        
        if C == 0: return 0.0, pts
        return (A + B) / (2.0 * C), pts

    def compute_mar(self, face, w, h):
        def get_pt(idx):
            return (int(face[idx].x * w), int(face[idx].y * h))
            
        def dist(p1, p2):
            return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

        upper = get_pt(self.MOUTH_UPPER)
        lower = get_pt(self.MOUTH_LOWER)
        left = get_pt(self.MOUTH_LEFT)
        right = get_pt(self.MOUTH_RIGHT)
        
        vertical = dist(upper, lower)
        horizontal = dist(left, right)
        
        if horizontal == 0: return 0.0
        return vertical / horizontal

    def estimate_head_pose(self, face, w, h):
        # 3D Model Points
        model_points = np.array([
            (0.0, 0.0, 0.0),             # Nose tip
            (0.0, -330.0, -65.0),        # Chin
            (-225.0, 170.0, -135.0),     # Left eye left corner
            (225.0, 170.0, -135.0),      # Right eye right corner
            (-150.0, -150.0, -125.0),    # Left Mouth corner
            (150.0, -150.0, -125.0)      # Right mouth corner
        ], dtype="double")
        
        # Image Points (indices: nose=1, chin=199, le=33, re=263, lm=61, rm=291)
        # Note: These indices are standard for MediaPipe Face Mesh
        idx_list = [1, 199, 33, 263, 61, 291]
        image_points = []
        for idx in idx_list:
            lm = face[idx]
            image_points.append((lm.x * w, lm.y * h))
            
        image_points = np.array(image_points, dtype="double")
        
        # Camera internals
        focal_length = w
        center = (w/2, h/2)
        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype="double")
        
        dist_coeffs = np.zeros((4, 1))
        
        success, vector_rotation, vector_translation = cv2.solvePnP(
            model_points, image_points, camera_matrix, dist_coeffs, flags=cv2.SOLVEPNP_ITERATIVE
        )
        
        if success:
            rmat, _ = cv2.Rodrigues(vector_rotation)
            proj_mat = np.hstack((rmat, vector_translation))
            _, _, _, _, _, _, euler = cv2.decomposeProjectionMatrix(proj_mat)
            pitch, yaw, roll = euler.flatten()
            return yaw
        return 0.0
