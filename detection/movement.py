
from collections import defaultdict, deque
import math


class MovementTracker:

    def __init__(self, history_size=10):

        self.history_size = history_size

        self.positions = defaultdict(
            lambda: deque(maxlen=history_size)
        )

    def update(self, track_id, x, y, timestamp):

        # Store the current position and timestamp
        self.positions[track_id].append(
            (float(x), float(y), float(timestamp))
        )

        history = self.positions[track_id]

        current_x, current_y, current_time = history[-1]

        # Not enough history to calculate movement
        if len(history) < 2:

            return {
                "track_id": track_id,
                "position": (current_x, current_y),
                "velocity": (0.0, 0.0),
                "speed": 0.0,
                "direction": "UNKNOWN",
                "status": "COLLECTING_HISTORY"
            }

        # Calculate velocity using recent history
        first_x, first_y, first_time = history[0]

        elapsed = current_time - first_time

        if elapsed <= 0:

            vx = 0.0
            vy = 0.0

        else:

            vx = (current_x - first_x) / elapsed
            vy = (current_y - first_y) / elapsed

        # Calculate speed in pixels per second
        speed = math.sqrt(vx ** 2 + vy ** 2)

        # Determine movement direction
        if speed < 2:

            direction = "STATIONARY"

        elif abs(vx) > abs(vy):

            direction = "RIGHT" if vx > 0 else "LEFT"

        else:

            direction = "DOWN" if vy > 0 else "UP"

        return {
            "track_id": track_id,
            "position": (
                round(current_x, 2),
                round(current_y, 2)
            ),
            "velocity": (
                round(vx, 2),
                round(vy, 2)
            ),
            "speed": round(speed, 2),
            "direction": direction,
            "status": "MOVING" if speed >= 2 else "STATIONARY"
        }


# =====================================================
# STANDALONE TEST
# =====================================================

if __name__ == "__main__":

    tracker = MovementTracker(history_size=10)

    print("VEILVEX Movement Tracking Test")

    sample_positions = [
        (100, 200, 0.0),
        (110, 195, 0.5),
        (120, 190, 1.0),
        (130, 185, 1.5)
    ]

    for x, y, timestamp in sample_positions:

        result = tracker.update(
            track_id=1,
            x=x,
            y=y,
            timestamp=timestamp
        )

        print(result)
