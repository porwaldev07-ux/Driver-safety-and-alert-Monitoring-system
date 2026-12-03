import os
import pygame
import threading
import time

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

class AudioService:
    def __init__(self, config):
        self.config = config['audio']
        self.enabled = self.config.get('enabled', True)
        self.volume = self.config.get('volume', 0.8)
        self.use_tts = self.config.get('use_tts', True) and TTS_AVAILABLE
        
        self.is_playing = False
        self._lock = threading.Lock()
        
        # Initialize pygame mixer for wav files
        try:
            pygame.mixer.init()
        except Exception as e:
            print(f"Pygame mixer init failed: {e}")
            
        self.sounds = {}
        # Predefined messages for TTS
        self.TTS_MESSAGES = {
            'SOS_TRIGGERED': 'S O S alert sent. Help is on the way.',
            'SLEEP_DETECTED': 'Drowsiness alert. Pull over immediately.',
            'FOCUS_ALERT': 'Please keep your eyes on the road.',
            'SLEEPY_DETECTED': 'You are showing signs of fatigue. Take a break.',
            'YAWN_DETECTED': 'You are yawning. Consider resting.'
        }
        
        # File mappings (if using WAVs)
        self.SOUND_FILES = {
            'SLEEP_DETECTED': 'assets/sounds/drowsiness_alert.wav',
            'SLEEPY_DETECTED': 'assets/sounds/fatigue_warning.wav',
            'YAWN_DETECTED': 'assets/sounds/yawn_alert.wav',
            'FOCUS_ALERT': 'assets/sounds/attention_beep.wav',
            'SOS_TRIGGERED': 'assets/sounds/sos_sent.wav'
        }

    def play_alert(self, alert_type):
        """Play alert sound or speak message."""
        if not self.enabled:
            return

        # If already playing, don't overlap unless it's SOS
        if self.is_playing and alert_type != 'SOS_TRIGGERED':
            return

        # Run in separate thread to avoid blocking main loop
        threading.Thread(target=self._play_worker, args=(alert_type,)).start()

    def _play_worker(self, alert_type):
        with self._lock:
            self.is_playing = True
            try:
                if self.use_tts:
                    self._speak_message(alert_type)
                else:
                    self._play_sound_file(alert_type)
            except Exception as e:
                print(f"Audio Error: {e}")
            finally:
                self.is_playing = False

    def _speak_message(self, alert_type):
        message = self.TTS_MESSAGES.get(alert_type, "Alert detected")
        try:
            # Initialize a new engine instance for this thread
            engine = pyttsx3.init()
            engine.setProperty('rate', 160)
            engine.setProperty('volume', self.volume)
            engine.say(message)
            engine.runAndWait()
            # engine.stop() is sometimes needed to clear the queue
            engine.stop()
        except Exception as e:
            print(f"TTS Engine Error: {e}")

    def _play_sound_file(self, alert_type):
        filepath = self.SOUND_FILES.get(alert_type)
        if filepath and os.path.exists(filepath):
            try:
                sound = pygame.mixer.Sound(filepath)
                sound.set_volume(self.volume)
                sound.play()
                # Wait for sound to finish so is_playing stays True during playback
                while pygame.mixer.get_busy():
                    time.sleep(0.1)
            except Exception as e:
                print(f"Sound play error: {e}")
        else:
            # If sound file missing, try system beep or simple print
            print(f"Audio File Missing: {filepath}")
