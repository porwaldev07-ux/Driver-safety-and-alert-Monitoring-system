import cv2
import numpy as np
from .themes import COLORS, FONTS, FONT_SIZES, PANEL_RADIUS

def draw_ear_graph(img, ear_history, x, y, width, height, threshold=0.25):
    """Draw real-time EAR graph."""
    # Background
    cv2.rectangle(img, (x, y), (x+width, y+height), COLORS['graph_bg'], -1)
    cv2.rectangle(img, (x, y), (x+width, y+height), COLORS['panel_border'], 1)
    
    if len(ear_history) < 2:
        return

    # Normalize and map points
    points = []
    start_time = ear_history[-1][0] - 3.0 # Show last 3 seconds
    
    for t, ear in ear_history:
        if t < start_time: continue
        
        norm_x = (t - start_time) / 3.0
        norm_y = min(1.0, max(0.0, ear / 0.5)) # Map 0.0-0.5 EAR to height
        
        px = int(x + norm_x * width)
        py = int(y + height - (norm_y * height))
        
        points.append((px, py))
        
    if len(points) > 1:
        # Draw line
        pts_arr = np.array(points, np.int32)
        pts_arr = pts_arr.reshape((-1, 1, 2))
        cv2.polylines(img, [pts_arr], False, COLORS['graph_line'], 2)
        
        # Draw threshold line
        thr_y = int(y + height - (min(1.0, threshold/0.5) * height))
        cv2.line(img, (x, thr_y), (x+width, thr_y), (100, 100, 100), 1)

def draw_fatigue_meter(img, fatigue_score, x, y, radius):
    """Draw circular fatigue gauge."""
    # Background circle
    cv2.circle(img, (x+radius, y+radius), radius, COLORS['graph_bg'], -1)
    
    # Color based on score
    color = COLORS['success']
    if fatigue_score > 30: color = COLORS['warning']
    if fatigue_score > 60: color = COLORS['danger']
    
    # Progress arc
    axes = (radius, radius)
    angle = 360 * (fatigue_score / 100.0)
    
    cv2.ellipse(img, (x+radius, y+radius), axes, -90, 0, angle, color, 5)
    
    # Text
    text = f"{int(fatigue_score)}%"
    font = FONTS['body']
    scale = FONT_SIZES['normal']
    (tw, th), _ = cv2.getTextSize(text, font, scale, 1)
    cv2.putText(img, text, (x+radius-tw//2, y+radius+th//2), font, scale, COLORS['text_primary'], 1)

def draw_loading_circle(img, center, radius, progress):
    """Draw SOS loading circle around hands."""
    color = COLORS['warning']
    if progress >= 1.0: color = COLORS['success']
    
    # Draw arc
    axes = (radius, radius)
    angle = 360 * progress
    cv2.ellipse(img, center, axes, -90, 0, angle, color, 4)

def draw_panel(img, x, y, w, h, title=None):
    """Draw a styled panel."""
    # Semi-transparent background
    overlay = img.copy()
    cv2.rectangle(overlay, (x, y), (x+w, y+h), COLORS['panel'], -1)
    alpha = 0.85
    cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)
    
    # Border
    cv2.rectangle(img, (x, y), (x+w, y+h), COLORS['panel_border'], 1)
    
    if title:
        cv2.putText(img, title, (x+10, y+20), FONTS['header'], FONT_SIZES['normal'], COLORS['text_secondary'], 1)

def draw_metric_card(img, x, y, label, value, color=COLORS['text_primary']):
    """Draw simple key-value stat."""
    cv2.putText(img, label, (x, y), FONTS['body'], 0.5, COLORS['text_dim'], 1)
    cv2.putText(img, str(value), (x, y+20), FONTS['header'], 0.7, color, 2)
