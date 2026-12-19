
import cv2
from pathlib import Path
from ultralytics import YOLO

# Find the main VEILVEX project folder
ROOT = Path(__file__).resolve().parent.parent

# Input video and YOLO model
VIDEO_PATH = ROOT / "data" / "videos" / "road_test.mp4"
MODEL_PATH = ROOT / "yolo11n.pt"

# Where to save the detected video
OUTPUT_PATH = ROOT / "output" / "road_test_detected.mp4"

# COCO class IDs:
# 0 = person, 2 = car, 3 = motorcycle, 5 = bus, 7 = truck
TARGET_CLASSES = [0, 2, 3, 5, 7]


def detect_video():

    print("Loading VEILVEX video detector...")

    # Load pretrained YOLO model
    model = YOLO(str(MODEL_PATH))

    # Open the input video
    cap = cv2.VideoCapture(str(VIDEO_PATH))

    if not cap.isOpened():
        print("ERROR: Could not open input video.")
        return

    # Read video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps <= 0:
        fps = 25

    print(f"Video FPS: {fps}")
    print(f"Resolution: {width} x {height}")
    print(f"Total frames: {total_frames}")

    # Create output video writer
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    writer = cv2.VideoWriter(
        str(OUTPUT_PATH),
        fourcc,
        fps,
        (width, height)
    )

    if not writer.isOpened():
        print("ERROR: Could not create output video.")
        cap.release()
        return

    frame_number = 0

    # Process video frame by frame
    while True:

        success, frame = cap.read()

        if not success:
            break

        # Detect selected objects in the current frame
        results = model.predict(
            frame,
            classes=TARGET_CLASSES,
            conf=0.25,
            verbose=False
        )

        # Draw bounding boxes and labels
        annotated_frame = results[0].plot()

        # Save processed frame
        writer.write(annotated_frame)

        frame_number += 1

        if frame_number % 30 == 0:
            print(f"Processed {frame_number}/{total_frames} frames")

    # Release video resources
    cap.release()
    writer.release()

    print("\nVEILVEX video detection completed!")
    print(f"Processed frames: {frame_number}")
    print(f"Output saved at: {OUTPUT_PATH}")


if __name__ == "__main__":
    detect_video()
