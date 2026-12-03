import time

class AnalyticsEngine:
    def __init__(self, config):
        self.weights = config['analytics']['fatigue_weights']
        self.start_time = time.time()
        
        # Cumulative metrics
        self.metrics = {
            'blink_count': 0,
            'yawn_count': 0,
            'drowsy_events': 0,
            'attention_lapses': 0,
            'long_blinks': 0,
            'sos_events': 0
        }
        
        self.fatigue_score = 0.0

    def update(self, face_data, alert_data):
        """Update metrics based on current frame data."""
        
        # Update raw counts
        if face_data.get('blink_detected'):
            self.metrics['blink_count'] += 1
            # Check for long blink
            duration = face_data.get('blink_duration', 0)
            if duration > 0.4: # Hardcoded for now based on common threshold
                self.metrics['long_blinks'] += 1
                
        # We rely on alerts/state changes for others to avoid double counting per frame
        # So we check if an alert JUST happened or state changed? 
        # Actually easier to track rising edge of states in FaceMonitor, but strictly 
        # we can just use the counts FaceMonitor provides if it exposed them.
        # Since FaceMonitor resets per frame for some flags, we need to be careful.
        # For simplicity, let's trust FaceMonitor detects events.
        
        # Actually, let's count EVENTS based on Alert triggers to avoid noise
        if alert_data:
            alert_type = alert_data['type']
            # Only count unique events (simple debounce logic needed if called every frame)
            # But alert_manager returns the current persistent state.
            pass 
            
        # BETTER APPROACH: FaceMonitor maintains state. We just accumulate.
        # But FaceMonitor doesn't count total yawns etc.
        # Let's add counters here based on flags.
        
        # rising edge detection could be done here if we stored last state
        pass

    def update_from_log(self, event_type):
        """Called when a distinct event is logged to ensure accuracy."""
        if event_type == 'BLINK':
            pass # already handled
        elif event_type == 'YAWN_DETECTED':
            self.metrics['yawn_count'] += 1
        elif event_type == 'SLEEP_DETECTED':
            self.metrics['drowsy_events'] += 1
        elif event_type == 'FOCUS_ALERT':
            self.metrics['attention_lapses'] += 1
        elif event_type == 'SOS_TRIGGERED':
            self.metrics['sos_events'] += 1

    def calculate_fatigue_score(self):
        """Compute fatigue score 0-100."""
        duration_minutes = (time.time() - self.start_time) / 60.0
        if duration_minutes < 1:
            duration_minutes = 1 # Avoid division by zero
            
        # Calculate score
        w = self.weights
        score = (
            (self.metrics['drowsy_events'] * w['drowsy_events']) +
            (self.metrics['yawn_count'] * w['yawn_count']) +
            (self.metrics['attention_lapses'] * w['attention_lapses']) +
            (self.metrics['long_blinks'] * w['long_blinks'])
        ) / duration_minutes
        
        # Add penalty for low blink rate?
        blink_rate = self.metrics['blink_count'] / duration_minutes
        if blink_rate < 10: # Staring
            score += w['low_blink_rate']
            
        return min(100.0, max(0.0, score))

    def get_session_summary(self):
        duration = time.time() - self.start_time
        self.fatigue_score = self.calculate_fatigue_score()
        
        return {
            'duration': duration,
            'blink_count': self.metrics['blink_count'],
            'blink_rate': self.metrics['blink_count'] / (duration/60.0 + 0.001),
            'yawn_count': self.metrics['yawn_count'],
            'drowsy_events': self.metrics['drowsy_events'],
            'attention_lapses': self.metrics['attention_lapses'],
            'fatigue_score': self.fatigue_score
        }
