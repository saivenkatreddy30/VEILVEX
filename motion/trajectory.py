
from collections import defaultdict, deque
import numpy as np


class TrajectoryPredictor:

    def __init__(self, history_length=10):
        self.history_length = history_length
        self.positions = defaultdict(
            lambda: deque(maxlen=history_length)
        )

    def update(self, track_id, x, y, timestamp):
        """
        Store an object's position and timestamp.
        Coordinates can be pixels or calibrated metres.
        """
        self.positions[track_id].append(
            (float(x), float(y), float(timestamp))
        )

    def predict(self, track_id, future_time=2.0):
        """
        Predict future position using average velocity
        estimated from the stored observations.
        """

        history = self.positions[track_id]

        if len(history) < 2:
            return None

        points = np.array(history, dtype=float)

        times = points[:, 2]
        x_values = points[:, 0]
        y_values = points[:, 1]

        elapsed = times[-1] - times[0]

        if elapsed <= 0:
            return None

        # Estimate average velocity
        vx = (x_values[-1] - x_values[0]) / elapsed
        vy = (y_values[-1] - y_values[0]) / elapsed

        # Current position
        current_x = x_values[-1]
        current_y = y_values[-1]

        # Predict future position
        predicted_x = current_x + vx * future_time
        predicted_y = current_y + vy * future_time

        return {
            "track_id": track_id,
            "current_position": (
                round(current_x, 2),
                round(current_y, 2)
            ),
            "velocity": (
                round(vx, 2),
                round(vy, 2)
            ),
            "predicted_position": (
                round(predicted_x, 2),
                round(predicted_y, 2)
            ),
            "prediction_time": future_time
        }


if __name__ == "__main__":

    predictor = TrajectoryPredictor()

    # Simulated pedestrian observations
    predictor.update(1, 100, 200, 0.0)
    predictor.update(1, 110, 195, 0.5)
    predictor.update(1, 120, 190, 1.0)
    predictor.update(1, 130, 185, 1.5)

    result = predictor.predict(
        track_id=1,
        future_time=2.0
    )

    print("VEILVEX Trajectory Prediction")
    print(result)
