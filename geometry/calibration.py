
import cv2
import numpy as np


class CameraCalibration:

    def __init__(self):
        self.matrix = None

    def calibrate(self, image_points, world_points):
        """
        image_points: Pixel coordinates from the video.
        world_points: Corresponding ground-plane coordinates.
        """

        image_points = np.array(image_points, dtype=np.float32)
        world_points = np.array(world_points, dtype=np.float32)

        if len(image_points) < 4 or len(world_points) < 4:
            raise ValueError("At least 4 point pairs are required")

        if image_points.shape != (4, 2) or world_points.shape != (4, 2):
            raise ValueError("Exactly four 2D point pairs are required")

        self.matrix = cv2.getPerspectiveTransform(
            image_points,
            world_points
        )

        return self.matrix

    def transform_point(self, x, y):
        if self.matrix is None:
            raise ValueError("Calibrate the camera first")

        point = np.array([[[x, y]]], dtype=np.float32)

        transformed = cv2.perspectiveTransform(
            point,
            self.matrix
        )

        world_x, world_y = transformed[0][0]

        return round(float(world_x), 2), round(float(world_y), 2)


if __name__ == "__main__":

    calibration = CameraCalibration()

    # Four selected road-surface points from your video
    image_points = [
        [211, 1686],
        [1379, 1430],
        [1581, 1686],
        [570, 2090]
    ]

    # TEMPORARY test coordinates.
    # These are NOT measured real-world distances.
    world_points = [
        [0, 0],
        [10, 0],
        [10, 20],
        [0, 20]
    ]

    calibration.calibrate(image_points, world_points)

    print("Camera calibration matrix:")
    print(calibration.matrix)

    test_points = [
        (800, 1700),
        (1000, 1800),
        (1200, 1600)
    ]

    print("\nTransformed test points:")

    for point in test_points:
        result = calibration.transform_point(*point)
        print(f"{point} -> {result}")
