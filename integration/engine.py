from itertools import product

from detection.movement import MovementTracker
from geometry.calibration import CameraCalibration
from geometry.conflict_zone import ConflictZone
from pedestrian.emergence import PedestrianEmergence
from prediction.conflict_prediction import ConflictPredictionEngine
from visibility.image_quality import ImageQualityAnalyzer
from visibility.visibility_state import VisibilityStateManager
from safety_warnings.warning_engine import WarningEngine


class VEILVEXEngine:
    """Connects the existing VEILVEX modules for each tracked video frame.

    Coordinates remain pixels unless a real camera calibration is supplied.
    A conflict polygon must use the same coordinate system as the tracks.
    """

    CLASS_NAMES = {0: "person", 2: "car", 3: "motorcycle", 5: "bus"}

    def __init__(self, scene_config=None):
        self.config = scene_config or {}
        self.movement = MovementTracker(history_size=12)
        self.emergence = PedestrianEmergence(history_size=12)
        self.quality = ImageQualityAnalyzer()
        self.visibility = VisibilityStateManager()
        self.warning_engine = WarningEngine()
        self.calibration = None
        self.coordinate_mode = "pixel"

        calibration_cfg = self.config.get("calibration") or {}
        if calibration_cfg.get("enabled"):
            self.calibration = CameraCalibration()
            self.calibration.calibrate(
                calibration_cfg["image_points"],
                calibration_cfg["world_points"],
            )
            self.coordinate_mode = "ground_metres"

        zone_points = self.config.get("conflict_zone")
        self.conflict_zone = ConflictZone(zone_points) if zone_points else None
        self.conflict_engine = (
            ConflictPredictionEngine(zone_points) if zone_points else None
        )
        self.road_boundary_x = self.config.get("road_boundary_x")
        self.last_summary = {}

    def _project_point(self, x, y):
        if self.calibration is None:
            return float(x), float(y)
        return self.calibration.transform_point(x, y)

    def process_frame(self, frame, tracks, timestamp):
        """Process one frame. `tracks` contains tracked YOLO boxes and IDs."""
        quality_result = self.quality.analyze(frame)
        visible_ids = set()
        persons, motorcycles = [], []
        track_summaries = []

        for item in tracks:
            track_id = int(item["track_id"])
            class_id = int(item["class_id"])
            x1, y1, x2, y2 = item["bbox"]
            # Bottom-centre approximates the ground-contact point better
            # than the bounding-box centre for road-plane projection.
            px, py = self._project_point((x1 + x2) / 2.0, y2)
            movement = self.movement.update(track_id, px, py, timestamp)
            visible_ids.add(track_id)

            name = self.CLASS_NAMES.get(class_id, "unknown")
            if self.conflict_engine is not None:
                self.conflict_engine.update_object(track_id, px, py, timestamp)

            if class_id == 0:
                persons.append(track_id)
                self.emergence.update(track_id, px, py)
                emergence_state = (
                    self.emergence.analyze(track_id, self.road_boundary_x)
                    if self.road_boundary_x is not None
                    else "BOUNDARY_NOT_CONFIGURED"
                )
            else:
                emergence_state = "NOT_APPLICABLE"

            if class_id == 3:
                motorcycles.append(track_id)

            track_summaries.append({
                "track_id": track_id,
                "class_name": name,
                "position": (round(px, 2), round(py, 2)),
                "speed": movement["speed"],
                "direction": movement["direction"],
                "emergence": emergence_state,
                "confidence": float(item.get("confidence", 0.0)),
            })

        # Only report a conflict when both road users have enough history
        # and a user-provided conflict polygon exists.
        conflict_results = []
        best_conflict = {"status": "INSUFFICIENT_DATA", "conflict": False}
        if self.conflict_engine is not None and persons and motorcycles:
            for pedestrian_id, motorcycle_id in product(persons, motorcycles):
                result = self.conflict_engine.predict_conflict(
                    pedestrian_id, motorcycle_id
                )
                conflict_results.append({
                    "pedestrian_id": pedestrian_id,
                    "motorcycle_id": motorcycle_id,
                    **result,
                })
                if result.get("conflict"):
                    best_conflict = result
                    break
                if result.get("status") == "NO_PREDICTED_CONFLICT":
                    best_conflict = result

        tracking_reliable = len(visible_ids) > 0
        detection_reliable = bool(tracks) and all(
            float(t.get("confidence", 0.0)) >= 0.25 for t in tracks
        )
        visibility_result = self.visibility.evaluate(
            quality_result,
            detection_reliable=detection_reliable,
            tracking_reliable=tracking_reliable,
        )

        if self.conflict_zone is None:
            warning_conflict = {
                "status": "ANALYSIS_UNAVAILABLE",
                "conflict": False,
                "reason": "Conflict-zone polygon has not been configured.",
            }
        elif not persons or not motorcycles:
            warning_conflict = {
                "status": "INSUFFICIENT_DATA",
                "conflict": False,
                "reason": "Both a pedestrian and a motorcycle track are required.",
            }
        else:
            warning_conflict = best_conflict

        warning = self.warning_engine.generate_warning(
            warning_conflict, visibility_result
        )
        summary = {
            "warning": warning,
            "quality": quality_result,
            "visibility": visibility_result,
            "conflict": warning_conflict,
            "pair_results": conflict_results,
            "tracks": track_summaries,
            "coordinate_mode": self.coordinate_mode,
            "configured_conflict_zone": self.conflict_zone is not None,
        }
        self.last_summary = summary
        return summary
