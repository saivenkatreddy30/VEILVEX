
import cv2

VIDEO_PATH = "data/videos/two_wheeler_test.mp4"
OUTPUT_FILE = "road_boundary.txt"
PREVIEW_FILE = "road_boundary_selected.jpg"

# Open video and read the first frame
cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    raise FileNotFoundError(f"Cannot open video: {VIDEO_PATH}")

ret, frame = cap.read()
cap.release()

if not ret:
    raise RuntimeError("Could not read video frame.")

original_height, original_width = frame.shape[:2]

# Resize frame to fit the screen
MAX_WIDTH = 1200
MAX_HEIGHT = 700

scale = min(
    MAX_WIDTH / original_width,
    MAX_HEIGHT / original_height,
    1.0
)

display_width = int(original_width * scale)
display_height = int(original_height * scale)

display_frame = cv2.resize(
    frame,
    (display_width, display_height)
)

selected_points = []


def mouse_callback(event, x, y, flags, param):

    if event == cv2.EVENT_LBUTTONDOWN and len(selected_points) < 2:

        # Convert resized coordinates to original video coordinates
        original_x = int(round(x / scale))
        original_y = int(round(y / scale))

        selected_points.append((original_x, original_y))

        print(
            f"Point {len(selected_points)}: "
            f"({original_x}, {original_y})"
        )

        # Draw on the resized display frame
        cv2.circle(display_frame, (x, y), 7, (0, 255, 0), -1)

        if len(selected_points) == 2:

            first = (
                int(round(selected_points[0][0] * scale)),
                int(round(selected_points[0][1] * scale))
            )

            second = (
                int(round(selected_points[1][0] * scale)),
                int(round(selected_points[1][1] * scale))
            )

            cv2.line(
                display_frame,
                first,
                second,
                (0, 255, 255),
                3
            )

        cv2.imshow("Select Road Boundary", display_frame)


# Create selection window
cv2.namedWindow("Select Road Boundary", cv2.WINDOW_NORMAL)
cv2.setMouseCallback("Select Road Boundary", mouse_callback)

print("\nSELECT ROAD BOUNDARY")
print("1. Click the first endpoint of the road-entry boundary.")
print("2. Click the second endpoint.")
print("3. Press Q after selecting both points.")
print("Coordinates will be saved in original video resolution.\n")

cv2.imshow("Select Road Boundary", display_frame)

while True:

    key = cv2.waitKey(20) & 0xFF

    if key == ord("q") and len(selected_points) == 2:
        break

    if key == 27:
        break

cv2.destroyAllWindows()

# Save results
if len(selected_points) == 2:

    print("\nSelected road boundary:")
    print("Point 1:", selected_points[0])
    print("Point 2:", selected_points[1])

    with open(OUTPUT_FILE, "w") as file:
        file.write(f"{selected_points[0]}\n")
        file.write(f"{selected_points[1]}\n")

    cv2.imwrite(PREVIEW_FILE, display_frame)

    print("\nSaved coordinates to:", OUTPUT_FILE)
    print("Saved preview to:", PREVIEW_FILE)

else:
    print("\nSelection cancelled. Please run again.")
