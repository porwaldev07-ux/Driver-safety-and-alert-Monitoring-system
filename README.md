# 🚗 Driver Safety & Alert System (DSAS)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green?style=for-the-badge&logo=opencv)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Pose%20Estimation-orange?style=for-the-badge&logo=google)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success?style=for-the-badge)

A **driver monitoring solution** engineered to prevent accidents caused by drowsiness, fatigue, and distraction. This system leverages **computer vision** and **real-time biometric analysis** to continuously assess driver state and trigger multi-modal alerts (Audio & Visual) in critical situations.

DSAS features a **modular architecture** and a **real-time analytics dashboard**, making it suitable for driver safety monitoring applications.

---

## 📸 System Capabilities

### 1. Intelligent Drowsiness Detection
*   **PERCLOS Analysis**: Monitors percentage of eye closure over time using EAR (Eye Aspect Ratio).
*   **Micro-Sleep Detection**: Identifies brief, involuntary sleep episodes and long blinks.
*   **Yawn Frequency**: Tracks mouth opening duration (MAR) to detect early signs of fatigue.

### 2. Attention Monitoring
*   **Head Pose Estimation**: Calculates head yaw to detect when the driver looks away from the road.
*   **Distraction Alerts**: Triggers immediate warnings for sustained inattention.

### 3. Real-Time Analytics Dashboard
*   **Visual Feedback**: Live graphs for EAR (Eye Aspect Ratio) and Fatigue Scores.
*   **Session Metrics**: Tracks blink rate, drowsy events, yawns, and attention lapses.
*   **Dynamic UI**: Dark-themed interface designed for low-light vehicle environments.

---

## 🏗️ Technical Architecture

The project follows a modular architecture separating processing, services, UI, and utilities:

```text
Driver safety and alert Monitoring system/
├── main.py                # Application entry point & auto-setup
├── core/                  # Intelligent Processing Units
│   ├── face_monitor.py    # Facial Landmarks & State Machine (EAR/MAR/Pose)
│   ├── alert_manager.py   # Priority Queueing & Alert Orchestration
│   └── analytics_engine.py# Statistical Analysis & Scoring Algorithms
│
├── services/              # System Services
│   └── audio_service.py   # Multi-threaded Audio/TTS Engine
│
├── ui/                    # Visualization Layer
│   ├── dashboard.py       # Analytics Rendering Engine
│   ├── display.py         # Main Video Compositor & Overlay Manager
│   ├── themes.py          # Centralized Design System (Colors/Fonts)
│   └── visualizations.py  # Graphs, Gauges & Panels
│
├── utils/                 # Utilities
│   ├── config.py          # Configuration Loader
│   └── logger.py          # CSV Session Logger
│
├── config/                # Configuration Management
│   ├── settings.example.json # Default Settings Template
│   └── settings.json      # Auto-created from settings.example.json on first run
│
└── assets/                # Static Resources
    ├── models/            # Auto-downloaded MediaPipe Face Landmarker model
    └── sounds/            # WAV Alert Sounds
```

---

## 🚀 Key Features

### 🛡️ Core Safety Engine
-   **Multi-Factor Fatigue Score**: Calculates a 0-100% fatigue index based on drowsy events, long blinks, yawn frequency, and attention lapses.
-   **Configurable Thresholds**: Adjustable sensitivity settings in `config/settings.json`.
-   **Thread-Safe Audio**: Non-blocking audio playback and TTS using `pygame`, `pyttsx3`, and `threading`.

### 📊 Professional UI/UX
-   **High-FPS Rendering**: Optimized `cv2` drawing routines for smooth real-time display.
-   **Visual Debugging**: Eye landmark tracking overlay for verification.
-   **Dark Mode**: Reduces screen glare for night driving safety.

---

## 🛠️ Installation & Setup

### Prerequisites
-   Python 3.10+
-   Webcam (Built-in or USB)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the System
```bash
python main.py
```

On the first run:
- `config/settings.json` is created automatically from `config/settings.example.json` if missing.
- `assets/models/face_landmarker.task` is downloaded automatically if missing.

Press `q` in the video window to exit.

---

## ⚙️ Configuration Guide

The system is customizable via `config/settings.json`:

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `sleep_time` | `4.0` | Seconds of eye closure to trigger **DROWSINESS** alert. |
| `yawn_time` | `3.0` | Seconds of mouth open to trigger **YAWN** alert. |
| `inattention_time` | `4.0` | Seconds of looking away to trigger **FOCUS** alert. |
| `ear_threshold` | `0.25` | Eye Aspect Ratio threshold for closed eyes. |
| `mar_threshold` | `0.50` | Mouth Aspect Ratio threshold for yawning. |

---

**Original Author: Kavya Krishna**

