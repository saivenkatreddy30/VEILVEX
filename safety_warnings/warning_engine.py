class WarningEngine:
    """Conservative warning policy: never claim CLEAR without analysis."""

    def generate_warning(self, conflict_result, visibility_result):
        status = conflict_result.get("status", "INSUFFICIENT_DATA")
        conflict = bool(conflict_result.get("conflict", False))
        visibility = visibility_result.get("visibility_state", "UNRELIABLE")
        reasons = []

        if visibility == "UNRELIABLE":
            warning = "SENSOR_UNRELIABLE"
            reasons.append("Camera, detection, or tracking reliability is insufficient.")
        elif conflict:
            warning = "POTENTIAL_CONFLICT"
            reasons.append("Predicted pedestrian and motorcycle occupancy overlaps.")
            if visibility == "DEGRADED":
                reasons.append("Visibility is degraded; treat this prediction cautiously.")
        elif visibility == "DEGRADED":
            warning = "VISIBILITY_LIMITED"
            reasons.append("Image quality is degraded.")
        elif status in {"INSUFFICIENT_DATA", "ANALYSIS_UNAVAILABLE"}:
            warning = "CAUTION"
            reasons.append(conflict_result.get("reason", "Insufficient data for conflict analysis."))
        else:
            warning = "CLEAR"
            reasons.append("No overlapping occupancy predicted within the configured zone and horizon.")

        return {
            "warning": warning,
            "conflict_detected": conflict,
            "conflict_status": status,
            "visibility_state": visibility,
            "reasons": reasons,
        }
