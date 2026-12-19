
import cv2
import json

VIDEO_PATH = "data/videos/two_wheeler_test.mp4"
OUTPUT_FILE = "conflict_zone.json"
PREVIEW_FILE = "conflict_zone_selected.jpg"

cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    raise FileNotFoundError(f"Cannot open video: {VIDEO_PATH}")

ret, frame = cap.read()
cap.release()

if not ret:
    raise RuntimeError("Could not read video frame.")

original_height, original_width = frame.shape[:2]

# Resize image to fit the screen
max_width = 1400
max_height = 800

scale = min(
    max_width / original_width,
    max_height / original_height,
    1.0
)

display_width = int(original_width * scale)
display_height = int(original_height * scale)

display_frame = cv2.resize(
    frame, (display_width, display_height)
)

selected_points = []

def mouse_callback(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN and len(selected_points) < 4:

        # Convert screen coordinates to original video coordinates
        original_x = int(x / scale)
        original_y = int(y / scale)

        selected_points.append([original_x, original_y])

        cv2.circle(display_frame, (x, y), 6, (0, 255, 0), -1)

        cv2.putText(
            display_frame,
            str(len(selected_points)),
            (x + 10, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        if len(selected_points) > 1:
            cv2.line(
                display_frame,
                tuple(
                    int(v * scale)
                    for v in selected_points[-2]
                ),
                (x, y),
                (0, 255, 255),
                2
            )

        if len(selected_points) == 4:
            cv2.line(
                display_frame,
                (x, y),
                tuple(
                    int(v * scale)
                    for v in selected_points[0]
                ),
                (0, 255, 255),
                2
            )

        cv2.imshow("Select Conflict Zone", display_frame)

cv2.namedWindow("Select Conflict Zone", cv2.WINDOW_NORMAL)
cv2.setMouseCallback("Select Conflict Zone", mouse_callback)

print("Click FOUR points around the road conflict area.")
print("Click in clockwise order.")
print("Press Q after selecting all four points.")
print("Press ESC to cancel.")

cv2.imshow("Select Conflict Zone", display_frame)

while True:
    key = cv2.waitKey(20) & 0xFF

    if key == ord("q") and len(selected_points) == 4:
        break

    if key == 27:
        break

cv2.destroyAllWindows()

if len(selected_points) == 4:
    with open(OUTPUT_FILE, "w") as file:
        json.dump(selected_points, file, indent=4)

    preview = frame.copy()

    import numpy as np

    polygon = np.array(selected_points, dtype=np.int32)

    cv2.polylines(
        preview,
        [polygon],
        True,
        (0, 255, 255),
        8
    )

    cv2.imwrite(PREVIEW_FILE, preview)

    print("\nSelected conflict-zone points:")
    for i, point in enumerate(selected_points, 1):
        print(f"Point {i}: {tuple(point)}")

    print("Saved:", OUTPUT_FILE)
    print("Preview saved:", PREVIEW_FILE)

else:
    print("Selection cancelled. Run the script again.")
