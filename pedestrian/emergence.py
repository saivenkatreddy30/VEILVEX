
import math
from collections import defaultdict, deque


class PedestrianEmergence:

    def __init__(self, history_size=10):
        self.history = defaultdict(
            lambda: deque(maxlen=history_size)
        )

    def update(self, track_id, x, y):
        self.history[track_id].append((x, y))

    def analyze(self, track_id, road_boundary_x):

        points = self.history[track_id]

        if len(points) < 3:
            return "INSUFFICIENT_DATA"

        x1, y1 = points[0]
        x2, y2 = points[-1]

        dx = x2 - x1
        dy = y2 - y1

        distance = math.sqrt(dx**2 + dy**2)

        if distance < 3:
            return "STATIONARY"

        # Example assumes the road is to the right
        # of a vertical boundary.
        if x2 >= road_boundary_x and dx > 0:
            return "ENTERING_ROAD"

        if x2 < road_boundary_x and dx > 0:
            return "APPROACHING_ROAD"

        if dx < 0:
            return "MOVING_AWAY"

        return "PARALLEL_OR_UNCERTAIN"


if __name__ == "__main__":

    detector = PedestrianEmergence()

    detector.update(1, 100, 200)
    detector.update(1, 110, 198)
    detector.update(1, 125, 195)

    print(
        "Pedestrian state:",
        detector.analyze(1, road_boundary_x=120)
    )
