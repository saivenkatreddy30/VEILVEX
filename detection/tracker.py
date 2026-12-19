
from ultralytics import YOLO
import cv2

MODEL_PATH = "yolo11n.pt"
VIDEO_PATH = "data/videos/road_test.mp4"
OUTPUT_PATH = "output/road_test_tracked.mp4"

model = YOLO(MODEL_PATH)

cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("Error: Cannot open video")
    exit()

width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)

writer = cv2.VideoWriter(
    OUTPUT_PATH,
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (width, height)
)

while True:
    ret, frame = cap.read()

    if not ret:
        break

    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        conf=0.3,
        verbose=False
    )

    annotated_frame = results[0].plot()
    writer.write(annotated_frame)

cap.release()
writer.release()

print("Tracking completed!")
print("Saved to:", OUTPUT_PATH)
