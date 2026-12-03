import cv2
import sys
import os
import shutil
import urllib.request

# Ensure we can import from local directories
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.face_monitor import FaceMonitor
from core.alert_manager import AlertManager
from core.analytics_engine import AnalyticsEngine
from services.audio_service import AudioService
from ui.display import DisplayManager
from utils.config import load_config
from utils.logger import SessionLogger

FACE_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "face_landmarker/face_landmarker/float16/1/face_landmarker.task"
)


def ensure_settings(config_path, example_path):
    """Create settings.json from settings.example.json if missing."""
    if not os.path.exists(config_path):
        if os.path.exists(example_path):
            print(f"Creating {config_path} from {example_path}...")
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            shutil.copyfile(example_path, config_path)
        else:
            print(f"ERROR: Neither {config_path} nor {example_path} found.")
            return False
    return True


def ensure_face_model(face_model_path):
    """Ensure the MediaPipe face landmarker model exists, downloading it if needed."""
    if os.path.exists(face_model_path):
        return True

    os.makedirs(os.path.dirname(face_model_path), exist_ok=True)

    # Fallback for dev: check if it's in root
    if os.path.exists('face_landmarker.task'):
        print("Found face model in root, copying to assets/models...")
        shutil.copy('face_landmarker.task', face_model_path)
        return True

    print(f"Face model not found at {face_model_path}. Downloading...")
    try:
        urllib.request.urlretrieve(FACE_MODEL_URL, face_model_path)
        print("Face model downloaded successfully.")
        return True
    except Exception as e:
        print(f"ERROR: Failed to download face model: {e}")
        return False


def main():
    print("Initializing Driver Safety System...")

    # 1. Load Configuration
    config_path = 'config/settings.json'
    example_config_path = 'config/settings.example.json'

    if not ensure_settings(config_path, example_config_path):
        return

    config = load_config(config_path)
    if not config:
        print("CRITICAL: Failed to load configuration.")
        return

    # 2. Check / Download Face Model
    face_model_path = 'assets/models/face_landmarker.task'
    if not ensure_face_model(face_model_path):
        return

    # 3. Initialize Services
    try:
        audio_service = AudioService(config)
    except Exception as e:
        print(f"Error initializing services: {e}")
        return

    # 4. Initialize Core
    try:
        face_monitor = FaceMonitor(face_model_path, config)
        alert_manager = AlertManager(audio_service)
        analytics = AnalyticsEngine(config)
    except Exception as e:
        print(f"Error initializing core modules: {e}")
        import traceback
        traceback.print_exc()
        return

    # 5. Initialize UI & Logging
    display = DisplayManager(config)
    logger = SessionLogger(config['logging']['log_directory'])
    logger.start_session()

    # 6. Camera Setup
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Cannot open camera.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config['display']['window_width'])
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config['display']['window_height'])

    print("System Running. Press 'q' to exit.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)  # Mirror view

            # --- DETECTION ---
            face_data = face_monitor.detect(frame)

            # --- ALERTS ---
            detection_alert = alert_manager.process_alerts(face_data)

            # --- ANALYTICS ---
            analytics.update(face_data, detection_alert)
            session_stats = analytics.get_session_summary()

            # --- LOGGING ---
            if face_data.get('blink_detected'):
                logger.log_blink(face_data['blink_duration'], face_data['avg_ear'])

            if detection_alert:
                logger.log_alert(detection_alert['type'])

            # --- RENDER UI ---
            display.render_frame(
                frame,
                face_data,
                session_stats,
                alert_manager.get_alert_history(),
                is_audio_playing=audio_service.is_playing
            )
            
            cv2.imshow(display.window_name, frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("Stopping...")
    except Exception as e:
        print(f"Runtime error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        cap.release()
        cv2.destroyAllWindows()
        logger.end_session(analytics.get_session_summary())

if __name__ == "__main__":
    main()
