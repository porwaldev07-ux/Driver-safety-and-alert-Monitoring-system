import csv
import os
from datetime import datetime

class SessionLogger:
    def __init__(self, log_dir):
        self.log_dir = log_dir
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = os.path.join(log_dir, f"session_{timestamp}.csv")
        self.file = None
        self.writer = None

    def start_session(self):
        """Create and open the log file."""
        try:
            self.file = open(self.log_file, 'w', newline='')
            self.writer = csv.writer(self.file)
            self.writer.writerow(['timestamp', 'event_type', 'duration', 'value', 'details'])
            print(f"Session logging started: {self.log_file}")
        except Exception as e:
            print(f"Failed to start logger: {e}")

    def log_event(self, event_type, duration=0.0, value=0.0, details=""):
        """Log a generic event."""
        if self.writer:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.writer.writerow([timestamp, event_type, f"{duration:.2f}", f"{value:.2f}", details])

    def log_blink(self, duration, ear):
        """Log a blink event."""
        self.log_event("BLINK", duration, ear, "Normal blink")

    def log_alert(self, alert_type):
        """Log an alert trigger."""
        self.log_event("ALERT", 0.0, 0.0, alert_type)

    def end_session(self, summary):
        """Write summary and close the log file."""
        if self.writer:
            self.writer.writerow([])
            self.writer.writerow(['SESSION SUMMARY'])
            for key, value in summary.items():
                self.writer.writerow([key, value])
        
        if self.file:
            self.file.close()
            print("Session logging ended.")
