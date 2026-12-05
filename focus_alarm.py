import cv2
import time
import os
import sys

def play_alarm(sound_enabled=True):
    if not sound_enabled:
        return
    try:
        if sys.platform == 'darwin':
            os.system('afplay /System/Library/Sounds/Glass.aiff')
        elif sys.platform.startswith('linux'):
            os.system('paplay /usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga 2>/dev/null || aplay /usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga 2>/dev/null || printf "\a"')
        else:
            print('\a', end='', flush=True)
    except Exception:
        print('\a', end='', flush=True)

def main():
    print("==========================================")
    print("🔥 POWERFUL FOCUS ALARM & HUD 2.0 🔥")
    print("==========================================")
    
    # Load Haar cascades for face and eye detection
    face_cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    eye_cascade_path = cv2.data.haarcascades + 'haarcascade_eye.xml'
    
    face_cascade = cv2.CascadeClassifier(face_cascade_path)
    eye_cascade = cv2.CascadeClassifier(eye_cascade_path)
    
    if face_cascade.empty():
        print("Error: Could not load face cascade classifier.")
        return

    # Open webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam. Make sure a webcam is connected.")
        return

    print("\n--- Controls ---")
    print(" [q] : Quit & View Session Summary")
    print(" [p] : Pause / Resume Monitoring")
    print(" [s] : Toggle Alarm Sound (ON/OFF)")
    print(" [r] : Reset Stats")
    print("------------------------------------------\n")

    # Session stats & settings
    session_start_time = time.time()
    total_focused_time = 0
    total_distracted_time = 0
    distraction_count = 0
    
    distracted_start_time = None
    distraction_threshold = 1.8  # seconds before alarm triggers
    alarm_sounding = False
    is_paused = False
    sound_enabled = True
    
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480
    center_x = frame_width / 2
    center_y = frame_height / 2

    last_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            print("Error: Failed to grab frame from webcam.")
            break

        current_time = time.time()
        dt = current_time - last_time
        last_time = current_time

        # Flip frame for mirror view
        frame = cv2.flip(frame, 1)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        status_text = "FOCUSED 🟢"
        status_color = (0, 255, 0)
        is_distracted = False
        sub_warning = ""

        if not is_paused:
            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(60, 60)
            )

            if len(faces) == 0:
                is_distracted = True
                status_text = "DISTRACTED: No Face! ❌"
                status_color = (0, 0, 255)
                sub_warning = "Please look at the screen!"
            else:
                # Largest face
                (x, y, w, h) = max(faces, key=lambda f: f[2] * f[3])
                face_center_x = x + w / 2
                face_center_y = y + h / 2
                
                allowed_deviation_x = frame_width * 0.30
                deviation_x = abs(face_center_x - center_x)

                # Check Posture / Slouching (if face is too low down)
                allowed_height_down = frame_height * 0.35
                is_slouching = (face_center_y - center_y) > allowed_height_down

                if deviation_x > allowed_deviation_x:
                    is_distracted = True
                    direction = "LEFT 👈" if face_center_x < center_x else "RIGHT 👉"
                    status_text = f"DISTRACTED: Looking {direction}"
                    status_color = (0, 0, 255)
                    sub_warning = "Head turned away from center!"
                elif is_slouching:
                    is_distracted = True
                    status_text = "DISTRACTED: Slouching! 🪑"
                    status_color = (0, 140, 255)
                    sub_warning = "Sit up straight!"
                else:
                    status_text = "FOCUSED 🟢"
                    status_color = (0, 255, 0)

                # Draw sleek face box & center crosshair
                cv2.rectangle(frame, (x, y), (x + w, y + h), status_color, 2)
                cv2.circle(frame, (int(face_center_x), int(face_center_y)), 5, status_color, -1)

            # Update stats timer
            if is_distracted:
                if distracted_start_time is None:
                    distracted_start_time = current_time
                    distraction_count += 1
                elif current_time - distracted_start_time >= distraction_threshold:
                    status_text += " [ALARM!]"
                    play_alarm(sound_enabled)
                    alarm_sounding = True
                total_distracted_time += dt
            else:
                if distracted_start_time is not None:
                    distracted_start_time = None
                alarm_sounding = False
                total_focused_time += dt
        else:
            status_text = "PAUSED ⏸️"
            status_color = (255, 165, 0)
            sub_warning = "Press 'p' to resume monitoring"

        # --- Draw HUD Overlay ---
        # Top Dashboard Banner Background
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame_width, 95), (20, 20, 20), -1)
        alpha = 0.75
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

        # Status text & Sub-warning
        cv2.putText(frame, status_text, (15, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.75, status_color, 2, cv2.LINE_AA)
        if sub_warning:
            cv2.putText(frame, sub_warning, (15, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1, cv2.LINE_AA)

        # HUD Stats (Right side)
        total_elapsed = total_focused_time + total_distracted_time
        focus_score = int((total_focused_time / total_elapsed * 100)) if total_elapsed > 0 else 100
        
        stats_str_1 = f"Score: {focus_score}% | Distractions: {distraction_count}"
        stats_str_2 = f"Sound: {'ON 🔊' if sound_enabled else 'OFF 🔇'}"
        
        cv2.putText(frame, stats_str_1, (frame_width - 330, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(frame, stats_str_2, (frame_width - 330, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1, cv2.LINE_AA)

        # Focus Score Progress Bar at the bottom
        bar_y = frame_height - 25
        bar_width = frame_width - 40
        cv2.rectangle(frame, (20, bar_y), (frame_width - 20, bar_y + 12), (50, 50, 50), -1)
        fill_width = int(bar_width * (focus_score / 100.0))
        bar_color = (0, 255, 0) if focus_score > 80 else ((0, 165, 255) if focus_score > 50 else (0, 0, 255))
        cv2.rectangle(frame, (20, bar_y), (20 + fill_width, bar_y + 12), bar_color, -1)
        cv2.putText(frame, f"Focus Efficiency: {focus_score}%", (25, bar_y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)

        # Flash border red if alarm is sounding
        if alarm_sounding:
            cv2.rectangle(frame, (0, 0), (frame_width, frame_height), (0, 0, 255), 4)

        cv2.imshow("Focus Alarm 2.0 - HUD", frame)

        # Handle Keyboard Input
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('p'):
            is_paused = not is_paused
            print(f"Status: {'Paused' if is_paused else 'Resumed'}")
        elif key == ord('s'):
            sound_enabled = not sound_enabled
            print(f"Sound Alarm: {'ON' if sound_enabled else 'OFF'}")
        elif key == ord('r'):
            session_start_time = time.time()
            total_focused_time = 0
            total_distracted_time = 0
            distraction_count = 0
            print("Stats reset successfully!")

    cap.release()
    cv2.destroyAllWindows()

    # Print Session Summary Report
    total_session_time = time.time() - session_start_time
    final_score = int((total_focused_time / (total_focused_time + total_distracted_time) * 100)) if (total_focused_time + total_distracted_time) > 0 else 100
    
    print("\n==========================================")
    print("📊 FOCUS SESSION SUMMARY REPORT 📊")
    print("==========================================")
    print(f"⏱️ Total Session Duration: {int(total_session_time)} seconds")
    print(f"🟢 Focused Time        : {int(total_focused_time)} seconds")
    print(f"❌ Distracted Time     : {int(total_distracted_time)} seconds")
    print(f"⚠️ Total Distractions  : {distraction_count}")
    print(f"🏆 Final Focus Score   : {final_score}%")
    print("==========================================")
    print("Keep up the great work! Goodbye.")

if __name__ == "__main__":
    main()
