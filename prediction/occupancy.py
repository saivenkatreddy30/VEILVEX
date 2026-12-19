
import cv2
import numpy as np


class OccupancyPredictor:

    def __init__(self, horizon=3.0, step=0.1):
        self.horizon = horizon
        self.step = step

    def is_inside(self, point, polygon):
        polygon = np.array(polygon, dtype=np.float32)

        result = cv2.pointPolygonTest(
            polygon,
            (float(point[0]), float(point[1])),
            False
        )

        return result >= 0

    def estimate_occupancy(self, position, velocity, polygon):
        """
        Predict when an object enters and exits a conflict zone.

        position: (x, y)
        velocity: (vx, vy)
        polygon: conflict-zone boundary points
        """

        x, y = position
        vx, vy = velocity

        inside_times = []

        time = 0.0

        while time <= self.horizon:
            predicted_x = x + vx * time
            predicted_y = y + vy * time

            if self.is_inside(
                (predicted_x, predicted_y), polygon
            ):
                inside_times.append(round(time, 2))

            time += self.step

        if not inside_times:
            return None

        return {
            "entry_time": inside_times[0],
            "exit_time": inside_times[-1]
        }

    def check_overlap(self, pedestrian, motorcycle):
        """
        Check whether pedestrian and motorcycle
        occupy the conflict zone at overlapping times.
        """

        if pedestrian is None or motorcycle is None:
            return {
                "conflict": False,
                "reason": "No predicted occupancy"
            }

        overlap_start = max(
            pedestrian["entry_time"],
            motorcycle["entry_time"]
        )

        overlap_end = min(
            pedestrian["exit_time"],
            motorcycle["exit_time"]
        )

        conflict = overlap_start <= overlap_end

        return {
            "conflict": conflict,
            "overlap_start": round(overlap_start, 2),
            "overlap_end": round(overlap_end, 2),
            "reason": (
                "Overlapping occupancy"
                if conflict
                else "No overlapping occupancy"
            )
        }


if __name__ == "__main__":

    predictor = OccupancyPredictor(
        horizon=5.0,
        step=0.1
    )

    # Example conflict zone
    conflict_zone = [
        (0, 0),
        (10, 0),
        (10, 10),
        (0, 10)
    ]

    # Example pedestrian movement
    pedestrian = predictor.estimate_occupancy(
        position=(-5, 5),
        velocity=(2, 0),
        polygon=conflict_zone
    )

    # Example motorcycle movement
    motorcycle = predictor.estimate_occupancy(
        position=(5, -5),
        velocity=(0, 2),
        polygon=conflict_zone
    )

    result = predictor.check_overlap(
        pedestrian,
        motorcycle
    )

    print("VEILVEX Occupancy Prediction")
    print("Pedestrian:", pedestrian)
    print("Motorcycle:", motorcycle)
    print("Conflict Result:", result)
