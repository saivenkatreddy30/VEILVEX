
import cv2

IMAGE_PATH = "reference_frame_two_wheeler.jpg"

image = cv2.imread(IMAGE_PATH)

if image is None:
    print("Could not load reference image.")
    raise SystemExit

points = []

def click_point(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        points.append((x, y))
        print(f"Point {len(points)}: ({x}, {y})")

        cv2.circle(display, (x, y), 10, (0, 255, 0), -1)
        cv2.putText(
            display,
            str(len(points)),
            (x + 10, y - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )
        cv2.imshow("Select Road Points", display)

display = image.copy()

cv2.namedWindow("Select Road Points", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Select Road Points", 1200, 675)
cv2.setMouseCallback("Select Road Points", click_point)

print("Click the points you want to mark.")
print("Press Q to finish.")

cv2.imshow("Select Road Points", display)

while True:
    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break

cv2.destroyAllWindows()

print("\nSelected coordinates:")
for i, point in enumerate(points, start=1):
    print(f"{i}: {point}")

cv2.imwrite("road_points_selected.jpg", display)
print("Saved road_points_selected.jpg")
