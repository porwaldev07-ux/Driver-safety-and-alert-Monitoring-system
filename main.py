import cv2
import sys
import os

# Ensure we can import from local directories
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.face_monitor import FaceMonitor
from core.hand_gesture import HandGestureDetector
from core.alert_manager import AlertManager
from core.analytics_engine import AnalyticsEngine
from services.email_service import EmailService
from services.location_service import LocationService
from services.audio_service import AudioService
from ui.display import DisplayManager
from utils.config import load_config, load_contacts
from utils.logger import SessionLogger

def main():
    print("Initializing Driver Safety System...")
    
    # 1. Load Configuration
    config_path = 'config/settings.json'
    contacts_path = 'config/contacts.json'
    
    config = load_config(config_path)
    contacts = load_contacts(contacts_path)
    
    if not config or not contacts:
        print("CRITICAL: Failed to load configuration.")
        return

    # 2. Check Models
    face_model_path = 'assets/models/face_landmarker.task'
    hand_model_path = 'assets/models/hand_landmarker.task'
    
    if not os.path.exists(face_model_path):
        # Fallback for dev: check if it's in root
        if os.path.exists('face_landmarker.task'):
            print("Found face model in root, copying to assets/models...")
            import shutil
            if not os.path.exists('assets/models'): os.makedirs('assets/models')
            shutil.copy('face_landmarker.task', face_model_path)
        else:
            print(f"ERROR: Face model not found at {face_model_path}")
            print("Please download it from MediaPipe website.")
            return

    if not os.path.exists(hand_model_path):
        print(f"WARNING: Hand model not found at {hand_model_path}")
        print("SOS Gesture detection will be disabled until model is downloaded.")
    
    # 3. Initialize Services
    try:
        location_service = LocationService()
        email_service = EmailService(config, contacts)
        audio_service = AudioService(config)
    except Exception as e:
        print(f"Error initializing services: {e}")
        return

    # 4. Initialize Core
    try:
        face_monitor = FaceMonitor(face_model_path, config)
        
        hand_detector = None
        if os.path.exists(hand_model_path):
            hand_detector = HandGestureDetector(hand_model_path, config)
            
        alert_manager = AlertManager(audio_service, email_service)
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
                
            frame = cv2.flip(frame, 1) # Mirror view
            
            # --- DETECTION ---
            face_data = face_monitor.detect(frame)
            
            gesture_data = {}
            if hand_detector:
                gesture_data = hand_detector.detect_namaste(frame)
            
            # --- ALERTS ---
            detection_alert = alert_manager.process_alerts(face_data, gesture_data)
        
            # --- ANALYTICS ---
            analytics.update(face_data, detection_alert)
            session_stats = analytics.get_session_summary()
            
            # --- LOGGING ---
            if face_data.get('blink_detected'):
                logger.log_blink(face_data['blink_duration'], face_data['avg_ear'])
            
            if detection_alert:
                logger.log_alert(detection_alert['type'])
                
            # --- SOS HANDLING ---
            if gesture_data.get('sos_triggered') and not gesture_data.get('email_sent'):
                print("SOS TRIGGERED! Sending email in background...")
                gesture_data['email_sent'] = True
                
                # Send email in background thread to avoid freezing UI
                def send_sos_email():
                    loc = location_service.get_current_location()
                    success = email_service.send_sos_alert(loc)
                    if success:
                        audio_service.play_alert('SOS_TRIGGERED')
                
                import threading
                threading.Thread(target=send_sos_email, daemon=True).start()

            # --- RENDER UI ---
            display.render_frame(
                frame, 
                face_data, 
                gesture_data, 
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
