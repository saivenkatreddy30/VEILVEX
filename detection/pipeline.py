
import cv2
import time
from ultralytics import YOLO


class VEILVEXPipeline:

    def __init__(self, model_path="yolo11n.pt"):
        self.model = YOLO(model_path)

        # COCO classes
        self.target_classes = {
            0: "person",
            2: "car",
            3: "motorcycle",
            5: "bus"
        }

    def process_video(self, video_path, output_path):

        cap = cv2.VideoCapture(video_path)

        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")

        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)

        if fps <= 0:
            fps = 30.0

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        writer = cv2.VideoWriter(
            output_path,
            fourcc,
            fps,
            (width, height)
        )

        if not writer.isOpened():
            cap.release()
            raise ValueError("Could not create output video")

        frame_number = 0
        start_time = time.time()

        while True:

            success, frame = cap.read()

            if not success:
                break

            timestamp = frame_number / fps

            results = self.model.track(
                frame,
                persist=True,
                tracker="bytetrack.yaml",
                classes=list(self.target_classes.keys()),
                conf=0.25,
                verbose=False
            )

            detections = []

            if results and results[0].boxes is not None:

                boxes = results[0].boxes

                if boxes.id is not None:

                    xyxy = boxes.xyxy.cpu().numpy()
                    ids = boxes.id.cpu().numpy().astype(int)
                    classes = boxes.cls.cpu().numpy().astype(int)
                    confidences = boxes.conf.cpu().numpy()

                    for box, track_id, class_id, confidence in zip(
                        xyxy, ids, classes, confidences
                    ):

                        x1, y1, x2, y2 = box

                        center_x = (x1 + x2) / 2
                        center_y = (y1 + y2) / 2

                        name = self.target_classes.get(
                            class_id, "unknown"
                        )

                        detections.append({
                            "track_id": int(track_id),
                            "class_name": name,
                            "class_id": int(class_id),
                            "confidence": float(confidence),
                            "bbox": [
                                float(x1), float(y1),
                                float(x2), float(y2)
                            ],
                            "center": [
                                float(center_x), float(center_y)
                            ],
                            "timestamp": float(timestamp)
                        })

            annotated_frame = results[0].plot()

            writer.write(annotated_frame)

            frame_number += 1

            if frame_number % 30 == 0:
                print(
                    f"Processed {frame_number}/{total_frames} frames"
                )

        cap.release()
        writer.release()

        elapsed = time.time() - start_time

        print("\nVEILVEX Detection Pipeline")
        print("--------------------------")
        print("Frames processed:", frame_number)
        print("Processing time:", round(elapsed, 2), "seconds")
        print("Output saved:", output_path)

        return {
            "frames_processed": frame_number,
            "processing_time": round(elapsed, 2),
            "output_path": output_path
        }


if __name__ == "__main__":

    pipeline = VEILVEXPipeline()

    result = pipeline.process_video(
        "data/videos/road_test.mp4",
        "output/veilvex_pipeline.mp4"
    )

    print(result)
