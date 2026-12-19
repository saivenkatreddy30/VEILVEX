
import cv2
import numpy as np


class ImageQualityAnalyzer:

    def __init__(self):
        self.blur_threshold = 100
        self.dark_threshold = 50
        self.bright_threshold = 220
        self.contrast_threshold = 25

    def analyze(self, frame):

        if frame is None or frame.size == 0:
            return {
                "status": "UNRELIABLE",
                "reason": "Invalid image",
                "brightness": 0,
                "contrast": 0,
                "blur": 0,
                "resolution": (0, 0)
            }

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        brightness = float(np.mean(gray))
        contrast = float(np.std(gray))
        blur = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        height, width = gray.shape

        problems = []

        if brightness < self.dark_threshold:
            problems.append("Too dark")

        if brightness > self.bright_threshold:
            problems.append("Too bright")

        if contrast < self.contrast_threshold:
            problems.append("Low contrast")

        if blur < self.blur_threshold:
            problems.append("Blurry image")

        if width < 320 or height < 240:
            problems.append("Low resolution")

        if len(problems) >= 3:
            status = "UNRELIABLE"
        elif problems:
            status = "DEGRADED"
        else:
            status = "NORMAL"

        return {
            "status": status,
            "reason": problems if problems else ["Image quality acceptable"],
            "brightness": round(brightness, 2),
            "contrast": round(contrast, 2),
            "blur": round(blur, 2),
            "resolution": (width, height)
        }


if __name__ == "__main__":

    image_path = "bus.jpg"
    frame = cv2.imread(image_path)

    analyzer = ImageQualityAnalyzer()
    result = analyzer.analyze(frame)

    print("VEILVEX Image Quality Assessment")
    print("--------------------------------")
    print("Status:", result["status"])
    print("Reason:", result["reason"])
    print("Brightness:", result["brightness"])
    print("Contrast:", result["contrast"])
    print("Blur:", result["blur"])
    print("Resolution:", result["resolution"])
