
import cv2
import numpy as np


class ConflictZone:

    def __init__(self, zone_points):
        self.zone = np.array(zone_points, dtype=np.float32)

    def contains(self, x, y):
        point = (float(x), float(y))

        result = cv2.pointPolygonTest(
            self.zone,
            point,
            False
        )

        return result >= 0

    def check_position(self, x, y):
        if self.contains(x, y):
            return "INSIDE_CONFLICT_ZONE"

        return "OUTSIDE_CONFLICT_ZONE"


if __name__ == "__main__":

    zone_points = [
        [2, 2],
        [8, 2],
        [8, 10],
        [2, 10]
    ]

    conflict_zone = ConflictZone(zone_points)

    pedestrian_position = (5, 5)
    motorcycle_position = (10, 5)

    print("Pedestrian:",
          conflict_zone.check_position(*pedestrian_position))

    print("Motorcycle:",
          conflict_zone.check_position(*motorcycle_position))
