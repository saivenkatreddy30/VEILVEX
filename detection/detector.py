
from ultralytics import YOLO

# Load the pretrained YOLO model
model = YOLO("yolo11n.pt")

# Objects we want to detect
TARGET_CLASSES = [0, 2, 3, 5]


def detect_objects():
    print("Starting VEILVEX detection...")

    # Detect objects in a sample image
    results = model.predict(
        source="https://ultralytics.com/images/bus.jpg",
        classes=TARGET_CLASSES,
        conf=0.25,
        save=True,
        project="output",
        name="first_detection",
        exist_ok=True
    )

    # Print detected objects and confidence
    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            name = model.names[class_id]

            print(f"{name}: {confidence:.2f}")

    print("Detection completed!")
    print("Check the output/first_detection folder.")


if __name__ == "__main__":
    detect_objects()
