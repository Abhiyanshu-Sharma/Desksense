import time
from pathlib import Path
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


def run_presence(on_state_change, on_tick=None):
    # --- Model Setup ---
    model_path = Path(__file__).parent.parent / "models" / "face_landmarker.task"
    options = vision.FaceLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=str(model_path)),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=2,
    )
    landmarker = vision.FaceLandmarker.create_from_options(options)
    start_time = time.time()

    cap = cv2.VideoCapture(0)

    # Camera access guard
    if not cap.isOpened():
        on_state_change("NO_CAMERA", None)
        landmarker.close()
        return

    # State variables
    state = "AT_DESK"
    last_seen_time = time.time()
    AWAY_GRACE_SEC = 3.0
    SLEEP_GAP_SEC = 10.0
    last_loop_time = time.time()
    away_started_at = None
    on_state_change(state, None)

    try:
        while cap.isOpened():
            now = time.time()
            if now - last_loop_time >= SLEEP_GAP_SEC:
                sleep_seconds = int(now - last_loop_time)
                on_state_change("WAKE_FROM_SLEEP", sleep_seconds)
                cap.release()
                time.sleep(1.5)  # give Windows webcam driver a moment to wake up
                cap = cv2.VideoCapture(0)
                last_seen_time = time.time()
                last_loop_time = last_seen_time
                away_started_at = None
                state = "AT_DESK"
                continue
            last_loop_time = now

            if on_tick:
                on_tick()

            ret, frame = cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            timestamp_ms = int((now - start_time) * 1000)

            result = landmarker.detect_for_video(mp_image, timestamp_ms)
            face_count = len(result.face_landmarks or [])

            prev_state = state

            if face_count >= 1:
                last_seen_time = now
                state = "SHOULDER_SURF" if face_count >= 2 else "AT_DESK"
            elif now - last_seen_time >= AWAY_GRACE_SEC:
                state = "AWAY"

            if state != prev_state:
                if state == "AWAY":
                    away_started_at = now
                    on_state_change("AWAY", None)
                elif prev_state == "AWAY" and away_started_at is not None:
                    elapsed = int(now - away_started_at)
                    away_started_at = None
                    on_state_change(state, elapsed)
                else:
                    on_state_change(state, None)

            time.sleep(0.05)

    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        landmarker.close()


if __name__ == "__main__":
    def _print_state(state, away_seconds):
        if away_seconds is not None:
            print(f"State: {state} (away for {away_seconds}s)")
        else:
            print(f"State: {state}")

    run_presence(_print_state)