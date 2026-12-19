
from .occupancy import OccupancyPredictor
from motion.trajectory import TrajectoryPredictor


class ConflictPredictionEngine:

    def __init__(self, conflict_zone):
        self.conflict_zone = conflict_zone
        self.trajectory = TrajectoryPredictor()

        self.occupancy = OccupancyPredictor(
            horizon=5.0,
            step=0.1
        )

    def update_object(self, track_id, x, y, timestamp):
        self.trajectory.update(
            track_id, x, y, timestamp
        )

    def predict_conflict(
        self,
        pedestrian_id,
        motorcycle_id
    ):

        pedestrian = self.trajectory.predict(
            pedestrian_id, future_time=5.0
        )

        motorcycle = self.trajectory.predict(
            motorcycle_id, future_time=5.0
        )

        if pedestrian is None or motorcycle is None:
            return {
                "status": "INSUFFICIENT_DATA",
                "conflict": False
            }

        pedestrian_occupancy = self.occupancy.estimate_occupancy(
            pedestrian["current_position"],
            pedestrian["velocity"],
            self.conflict_zone
        )

        motorcycle_occupancy = self.occupancy.estimate_occupancy(
            motorcycle["current_position"],
            motorcycle["velocity"],
            self.conflict_zone
        )

        result = self.occupancy.check_overlap(
            pedestrian_occupancy,
            motorcycle_occupancy
        )

        return {
            "status": (
                "POTENTIAL_CONFLICT"
                if result["conflict"]
                else "NO_PREDICTED_CONFLICT"
            ),
            "conflict": result["conflict"],
            "pedestrian_occupancy": pedestrian_occupancy,
            "motorcycle_occupancy": motorcycle_occupancy,
            "details": result
        }


if __name__ == "__main__":

    zone = [
        (0, 0),
        (10, 0),
        (10, 10),
        (0, 10)
    ]

    engine = ConflictPredictionEngine(zone)

    # Simulated pedestrian movement
    for t, x, y in [
        (0.0, -5, 5),
        (0.5, -4, 5),
        (1.0, -3, 5),
        (1.5, -2, 5)
    ]:
        engine.update_object(1, x, y, t)

    # Simulated motorcycle movement
    for t, x, y in [
        (0.0, 5, -5),
        (0.5, 5, -4),
        (1.0, 5, -3),
        (1.5, 5, -2)
    ]:
        engine.update_object(2, x, y, t)

    result = engine.predict_conflict(1, 2)

    print("VEILVEX Conflict Prediction")
    print(result)
