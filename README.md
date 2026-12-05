# Focous (Focus Alarm System 2.0)

A powerful Python project that monitors your webcam feed to ensure you stay focused, detect slouching, track focus efficiency, and alert you when distracted.

## 🚀 What's New in Version 2.0
- **Advanced HUD Overlay**: Real-time Heads-Up Display showing focus status, warnings, and session statistics.
- **Posture & Slouching Detection**: Automatically detects if you lean too low or slouch in front of the camera.
- **Focus Score & Progress Bar**: Live efficiency percentage calculation (0-100%) with a dynamic progress bar.
- **Interactive Keyboard Controls**:
  - `[q]` : Quit & view comprehensive session summary report.
  - `[p]` : Pause / Resume monitoring.
  - `[s]` : Toggle alarm sound ON/OFF.
  - `[r]` : Reset stats and timers.
- **Session Summary Report**: Prints a detailed breakdown of your focus efficiency, total distracted time, and distraction count when exiting.

## Requirements
- Python 3.x
- OpenCV (`opencv-python`)
- NumPy (`numpy`)
- Working Webcam

## Installation & Running

1. Activate virtual environment:
   ```bash
   cd focous
   source venv/bin/activate
   ```

2. Run the focus alarm:
   ```bash
   python focus_alarm.py
   ```
