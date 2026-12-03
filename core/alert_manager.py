import time

class AlertManager:
    def __init__(self, audio_service, email_service):
        self.audio_service = audio_service
        self.email_service = email_service
        self.alert_history = []
        self.last_alert_time = 0
        self.alert_cooldown = 2.0  # seconds between audio alerts
        
        # Priority map (Higher number = higher priority)
        self.PRIORITY = {
            'SOS_TRIGGERED': 5,
            'SLEEP_DETECTED': 4,
            'FOCUS_ALERT': 3,
            'SLEEPY_DETECTED': 2,
            'YAWN_DETECTED': 1
        }
        
        self.MESSAGES = {
            'SOS_TRIGGERED': 'SOS ALERT SENT - Help Notified',
            'SLEEP_DETECTED': 'DROWSINESS ALERT - Pull Over Safely',
            'FOCUS_ALERT': 'ATTENTION - Keep Eyes on Road',
            'SLEEPY_DETECTED': 'FATIGUE DETECTED - Take a Break',
            'YAWN_DETECTED': 'YAWN DETECTED - Consider Resting'
        }

    def process_alerts(self, face_data, gesture_data):
        """Determine highest priority alert and trigger actions."""
        active_alerts = []
        
        # 1. Check SOS
        if gesture_data.get('sos_triggered'):
            active_alerts.append('SOS_TRIGGERED')
            
        # 2. Check Face Alerts
        if face_data.get('sleep_detected'):
            active_alerts.append('SLEEP_DETECTED')
        elif face_data.get('focus_alert'):
            active_alerts.append('FOCUS_ALERT')
        elif face_data.get('sleepy_detected'):
            active_alerts.append('SLEEPY_DETECTED')
        elif face_data.get('yawn_detected'):
            active_alerts.append('YAWN_DETECTED')
            
        if not active_alerts:
            return None
            
        # Get highest priority
        highest_alert = max(active_alerts, key=lambda x: self.PRIORITY.get(x, 0))
        
        # Trigger
        self._trigger_alert(highest_alert)
        
        return {
            'type': highest_alert,
            'message': self.MESSAGES.get(highest_alert, "ALERT"),
            'priority': self.PRIORITY.get(highest_alert, 0),
            'timestamp': time.time()
        }

    def _trigger_alert(self, alert_type):
        current_time = time.time()
        
        # Add to history if unique or time passed
        if not self.alert_history or self.alert_history[-1]['type'] != alert_type or (current_time - self.alert_history[-1]['timestamp'] > 5.0):
            self.alert_history.append({
                'type': alert_type,
                'message': self.MESSAGES.get(alert_type, ""),
                'timestamp': current_time
            })
            # Keep history short
            if len(self.alert_history) > 10:
                self.alert_history.pop(0)
        
        # Audio Alert (with cooldown)
        if current_time - self.last_alert_time > self.alert_cooldown:
            self.audio_service.play_alert(alert_type)
            self.last_alert_time = current_time

    def get_alert_history(self):
        return self.alert_history
