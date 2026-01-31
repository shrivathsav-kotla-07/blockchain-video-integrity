import cv2
import numpy as np
import time
from ultralytics import YOLO
from sort import Sort  # SORT tracker
import os
from datetime import datetime

UPLOAD_FOLDER = './uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load YOLOv8 model
model = YOLO("yolov8n.pt")
tracker = Sort()

# Start video capture
cap = cv2.VideoCapture(0)
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
frame_width = int(cap.get(3))
frame_height = int(cap.get(4))
fps = int(cap.get(cv2.CAP_PROP_FPS)) or 30

buffer_time = 7  # Buffer after last detection before stopping recording
last_detected_time = 0
recording = False
out = None

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)
    detections = []
    for result in results:
        for det in result.boxes.data:
            x_center, y_center, width, height, conf, cls = det.tolist()
            if int(cls) == 0:  # Detect only people (class 0)
                x_min = x_center - width / 2
                y_min = y_center - height / 2
                x_max = x_center + width / 2
                y_max = y_center + height / 2
                detections.append([x_min, y_min, x_max, y_max])

    detections = np.array(detections)
    if detections.shape[0] > 0:
        tracker.update(detections)
        last_detected_time = time.time()
        if not recording:
            recording = True
            start_time = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            video_filename = os.path.join(UPLOAD_FOLDER, f"segment_{start_time}.mp4")
            out = cv2.VideoWriter(video_filename, fourcc, fps, (frame_width, frame_height))

    if recording and time.time() - last_detected_time > buffer_time:
        recording = False
        if out:
            out.release()

    if recording and out:
        out.write(frame)

    cv2.imshow("Person Detection & Tracking", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
