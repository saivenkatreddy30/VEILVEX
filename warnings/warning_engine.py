
class WarningEngine:

    def generate_warning(self, conflict_result, visibility_result):

        conflict = conflict_result.get("conflict", False)

        visibility = visibility_result.get(
            "visibility_state", "UNRELIABLE"
        )

        reasons = []

        # Unreliable camera or tracking
        if visibility == "UNRELIABLE":
            warning = "SENSOR_UNRELIABLE"
            reasons.append("Camera or tracking reliability is insufficient")

        # Conflict detected with degraded visibility
        elif conflict and visibility == "DEGRADED":
            warning = "POTENTIAL_CONFLICT"
            reasons.append("Conflict predicted")
            reasons.append("Visibility is degraded")

        # Conflict detected with normal visibility
        elif conflict:
            warning = "POTENTIAL_CONFLICT"
            reasons.append("Overlapping pedestrian and motorcycle occupancy")

        # No conflict, but image quality is degraded
        elif visibility == "DEGRADED":
            warning = "VISIBILITY_LIMITED"
            reasons.append("Image quality is degraded")

        # No conflict and reliable system
        else:
            warning = "CLEAR"
            reasons.append("No conflict predicted")

        return {
            "warning": warning,
            "conflict_detected": conflict,
            "visibility_state": visibility,
            "reasons": reasons
        }


if __name__ == "__main__":

    engine = WarningEngine()

    # Test 1: No conflict, normal visibility
    conflict_result = {"conflict": False}
    visibility_result = {"visibility_state": "NORMAL"}

    print("VEILVEX Warning Engine")
    print("----------------------")

    print("\nTest 1: Normal conditions")
    print(engine.generate_warning(
        conflict_result, visibility_result
    ))

    # Test 2: Conflict detected
    conflict_result = {"conflict": True}

    print("\nTest 2: Potential conflict")
    print(engine.generate_warning(
        conflict_result, visibility_result
    ))

    # Test 3: Degraded visibility
    visibility_result = {"visibility_state": "DEGRADED"}

    print("\nTest 3: Degraded visibility")
    print(engine.generate_warning(
        conflict_result, visibility_result
    ))

    # Test 4: Unreliable tracking
    visibility_result = {"visibility_state": "UNRELIABLE"}

    print("\nTest 4: Unreliable sensor")
    print(engine.generate_warning(
        conflict_result, visibility_result
    ))
