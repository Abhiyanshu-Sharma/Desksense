import numpy as np
from PIL import Image, ImageDraw, ImageFont
import time
from pathlib import Path
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

model_path = Path(__file__).parent / "models" / "face_landmarker.task"
options = vision.FaceLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path=str(model_path)),
    running_mode=vision.RunningMode.VIDEO,
    num_faces=2,
)
landmarker = vision.FaceLandmarker.create_from_options(options)
start_time = time.time()

# Uses Windows' built-in clean sans-serif font (or swap in any .ttf path)
font = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 28)

cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    timestamp_ms = int((time.time() - start_time) * 1000)

    result = landmarker.detect_for_video(mp_image, timestamp_ms)
    face_count = len(result.face_landmarks or [])

    pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)
    draw.text((24, 20), f"Faces: {face_count}", font=font, fill=(140, 220, 150))
    frame = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    
    cv2.imshow("DeskSense", frame)

    if cv2.waitKey(1) & 0xFF in (27, ord("q")):
        break

cap.release()
landmarker.close()
cv2.destroyAllWindows()