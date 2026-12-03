import cv2
from .visualizations import draw_panel, draw_fatigue_meter, draw_metric_card, draw_ear_graph
from .themes import COLORS, FONTS

class Dashboard:
    def __init__(self, config):
        self.config = config

    def render(self, frame, analytics_data, ear_history):
        """Render the dashboard overlay."""
        h, w = frame.shape[:2]
        
        # 1. Top Status Bar
        draw_panel(frame, 10, 10, w-20, 60)
        
        # FPS and Time
        dur = analytics_data.get('duration', 0)
        m, s = divmod(int(dur), 60)
        time_str = f"{m:02d}:{s:02d}"
        
        draw_metric_card(frame, 30, 25, "SESSION", time_str)
        draw_metric_card(frame, 150, 25, "FPS", "30.0") # Placeholder or pass real FPS
        
        # Status Text
        score = analytics_data.get('fatigue_score', 0)
        status = "ALERT"
        s_color = COLORS['success']
        if score > 30: status = "MILD FATIGUE"; s_color = COLORS['warning']
        if score > 60: status = "DROWSY"; s_color = COLORS['danger']
        
        cv2.putText(frame, f"STATUS: {status}", (w//2 - 50, 45), FONTS['header'], 0.8, s_color, 2)

        # 2. Stats Panel (Left)
        draw_panel(frame, 10, 80, 200, 280, "STATISTICS")
        
        y_off = 120
        draw_metric_card(frame, 25, y_off, "BLINKS", analytics_data.get('blink_count', 0))
        draw_metric_card(frame, 120, y_off, "RATE/MIN", f"{analytics_data.get('blink_rate', 0):.1f}")
        
        y_off += 60
        draw_metric_card(frame, 25, y_off, "YAWNS", analytics_data.get('yawn_count', 0))
        draw_metric_card(frame, 120, y_off, "LAPSES", analytics_data.get('attention_lapses', 0))
        
        y_off += 60
        mskill_count = analytics_data.get('drowsy_events', 0)
        draw_metric_card(frame, 25, y_off, "DROWSY EVENTS", mskill_count, COLORS['danger'] if mskill_count > 0 else COLORS['text_primary'])

        # 3. Fatigue Meter (Bottom Left)
        draw_panel(frame, 10, h-160, 150, 150, "FATIGUE")
        draw_fatigue_meter(frame, score, 35, h-120, 50)

        # 4. EAR Graph (Bottom Right)
        g_w, g_h = 300, 100
        draw_panel(frame, w-g_w-10, h-g_h-10, g_w, g_h, "EYE ASPECT RATIO")
        # Need EAR history passed properly
        if ear_history:
            draw_ear_graph(frame, ear_history, w-g_w-5, h-g_h+15, g_w-10, g_h-25)
