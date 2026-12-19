
class VisibilityStateManager:

    def __init__(self):
        self.previous_state = "NORMAL"

    def evaluate(self, quality_result, detection_reliable=True,
                 tracking_reliable=True):

        quality_status = quality_result.get("status", "UNRELIABLE")

        reasons = []

        # Check camera image quality
        if quality_status == "UNRELIABLE":
            reasons.append("Camera image quality is unreliable")

        elif quality_status == "DEGRADED":
            reasons.append("Camera image quality is degraded")

        # Check object detection reliability
        if not detection_reliable:
            reasons.append("Object detection is unreliable")

        # Check object tracking reliability
        if not tracking_reliable:
            reasons.append("Object tracking is unreliable")

        # Determine final visibility state
        if (
            quality_status == "UNRELIABLE"
            or not detection_reliable
            or not tracking_reliable
        ):
            state = "UNRELIABLE"

        elif quality_status == "DEGRADED":
            state = "DEGRADED"

        else:
            state = "NORMAL"

        self.previous_state = state

        return {
            "visibility_state": state,
            "reasons": reasons if reasons else ["All reliability checks passed"],
            "camera_quality": quality_status,
            "detection_reliable": detection_reliable,
            "tracking_reliable": tracking_reliable
        }


if __name__ == "__main__":

    manager = VisibilityStateManager()

    # Example 1: Good camera and reliable tracking
    good_quality = {"status": "NORMAL"}

    result = manager.evaluate(
        good_quality,
        detection_reliable=True,
        tracking_reliable=True
    )

    print("VEILVEX Visibility State")
    print("------------------------")
    print(result)

    # Example 2: Degraded camera image
    degraded_quality = {"status": "DEGRADED"}

    result = manager.evaluate(
        degraded_quality,
        detection_reliable=True,
        tracking_reliable=True
    )

    print("\nDegraded Camera:")
    print(result)

    # Example 3: Unreliable tracking
    result = manager.evaluate(
        good_quality,
        detection_reliable=True,
        tracking_reliable=False
    )

    print("\nUnreliable Tracking:")
    print(result)
