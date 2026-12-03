import cv2

"""UI theme definitions and color schemes."""

# Dark theme colors
COLORS = {
    'background': (20, 20, 30),
    'panel': (30, 30, 45),
    'panel_border': (50, 50, 70),
    'text_primary': (240, 240, 240),
    'text_secondary': (180, 180, 190),
    'text_dim': (120, 120, 130),
    'accent': (0, 180, 255),
    'success': (0, 255, 100),
    'warning': (255, 200, 0),
    'danger': (255, 50, 50),
    'info': (100, 200, 255),
    'graph_line': (100, 200, 255),
    'graph_fill': (40, 40, 40),
    'graph_bg': (30, 30, 30),
}

# Alert colors
ALERT_COLORS = {
    'SLEEP_DETECTED': COLORS['danger'],
    'SLEEPY_DETECTED': COLORS['warning'],
    'YAWN_DETECTED': COLORS['info'],
    'FOCUS_ALERT': COLORS['danger'],
    'SOS_TRIGGERED': COLORS['success']
}

# Fatigue level colors
FATIGUE_COLORS = {
    'safe': (0, 255, 100),      # Green
    'mild': (255, 255, 0),      # Yellow
    'moderate': (255, 165, 0),  # Orange
    'severe': (255, 50, 50)     # Red
}

# Typography
FONTS = {
    'header': cv2.FONT_HERSHEY_SIMPLEX,
    'body': cv2.FONT_HERSHEY_SIMPLEX,
    'alert': cv2.FONT_HERSHEY_DUPLEX,
    'mono': cv2.FONT_HERSHEY_PLAIN
}

FONT_SIZES = {
    'small': 0.4,
    'normal': 0.6,
    'large': 0.8,
    'xlarge': 1.2,
    'alert': 1.4
}

# Layout
PADDING = 10
MARGIN = 20
PANEL_RADIUS = 8
