
import streamlit as st
import cv2
import os
import tempfile
import subprocess
import uuid

from ultralytics import YOLO
from detection.movement import MovementTracker


# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="VEILVEX",
    page_icon="🚦",
    layout="wide"
)

MODEL_PATH = "yolo11n.pt"
OUTPUT_DIR = "output"

RAW_OUTPUT = os.path.join(
    OUTPUT_DIR,
    "dashboard_tracked.mp4"
)

FFMPEG_PATH = (
    r"C:\Program Files\GNU Octave\Octave-11.1.0"
    r"\mingw64\bin\ffmpeg.exe"
)

TARGET_CLASSES = [0, 2, 3, 5]


# =========================================================
# 2. DASHBOARD DESIGN
# =========================================================

st.title("🚦 VEILVEX")

st.subheader(
    "Visibility-Aware Road Safety Monitoring"
)

st.write(
    "AI-powered pedestrian and vehicle detection, "
    "tracking and movement analysis."
)

st.info(
    "Current prototype: YOLO11 + ByteTrack + "
    "Movement Tracking."
)

st.sidebar.header("System Controls")

uploaded_video = st.sidebar.file_uploader(
    "Upload Road Video",
    type=["mp4", "avi", "mov"]
)

run_button = st.sidebar.button(
    "Run Detection and Tracking",
    type="primary",
    disabled=uploaded_video is None
)


# =========================================================
# 3. MOVEMENT LABEL DRAWING
# =========================================================

def draw_movement_label(
    frame,
    x1,
    y2,
    label
):
    height, width = frame.shape[:2]

    x = max(5, int(x1))
    y = min(height - 10, int(y2) + 25)

    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.55
    thickness = 2

    (text_width, text_height), baseline = (
        cv2.getTextSize(
            label,
            font,
            scale,
            thickness
        )
    )

    if x + text_width > width:
        x = max(5, width - text_width - 10)

    cv2.rectangle(
        frame,
        (x - 3, y - text_height - 5),
        (x + text_width + 3, y + baseline),
        (0, 0, 0),
        -1
    )

    cv2.putText(
        frame,
        label,
        (x, y),
        font,
        scale,
        (0, 255, 255),
        thickness,
        cv2.LINE_AA
    )


# =========================================================
# 4. VIDEO PROCESSING
# =========================================================

def process_video(input_path):

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if not os.path.isfile(MODEL_PATH):
        raise FileNotFoundError(
            f"YOLO model not found: {MODEL_PATH}"
        )

    model = YOLO(MODEL_PATH)

    movement_tracker = MovementTracker(
        history_size=10
    )

    cap = cv2.VideoCapture(input_path)

    if not cap.isOpened():
        raise RuntimeError(
            "Could not open input video."
        )

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    fps = cap.get(cv2.CAP_PROP_FPS)

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    if width <= 0 or height <= 0:
        cap.release()
        raise RuntimeError(
            "Invalid video dimensions."
        )

    if fps <= 0:
        fps = 25.0

    writer = None
    frame_count = 0
    logged_tracks = set()

    progress = st.progress(0)
    status = st.empty()

    try:

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        writer = cv2.VideoWriter(
            RAW_OUTPUT,
            fourcc,
            fps,
            (width, height)
        )

        if not writer.isOpened():
            raise RuntimeError(
                "Could not create output video."
            )

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            # YOLO + BYTETRACK

            results = model.track(
                frame,
                persist=True,
                tracker="bytetrack.yaml",
                classes=TARGET_CLASSES,
                verbose=False
            )

            result = results[0]

            annotated_frame = result.plot()

            # MOVEMENT TRACKING

            if (
                result.boxes is not None
                and result.boxes.id is not None
            ):

                boxes = (
                    result.boxes.xyxy.cpu().numpy()
                )

                track_ids = (
                    result.boxes.id.int().cpu().tolist()
                )

                for box, track_id in zip(
                    boxes,
                    track_ids
                ):

                    x1, y1, x2, y2 = box

                    center_x = (x1 + x2) / 2
                    center_y = (y1 + y2) / 2

                    timestamp = frame_count / fps

                    movement = movement_tracker.update(
                        track_id=track_id,
                        x=center_x,
                        y=center_y,
                        timestamp=timestamp
                    )

                    if movement is None:
                        continue

                    label = (
                        f"ID {track_id} | "
                        f"{movement['direction']} | "
                        f"{movement['speed']} px/s"
                    )

                    draw_movement_label(
                        annotated_frame,
                        x1,
                        y2,
                        label
                    )

                    if track_id not in logged_tracks:

                        print(
                            f"Track {track_id}: "
                            f"Position={movement['position']}, "
                            f"Velocity={movement['velocity']}, "
                            f"Speed={movement['speed']} px/s, "
                            f"Direction={movement['direction']}"
                        )

                        logged_tracks.add(track_id)

            # WRITE FRAME

            writer.write(annotated_frame)

            frame_count += 1

            if total_frames > 0:

                progress.progress(
                    min(frame_count / total_frames, 1.0)
                )

            status.write(
                f"Processed {frame_count} / "
                f"{total_frames} frames"
            )

    finally:

        cap.release()

        if writer is not None:
            writer.release()

    if frame_count == 0:
        raise RuntimeError(
            "No frames were processed."
        )

    if (
        not os.path.exists(RAW_OUTPUT)
        or os.path.getsize(RAW_OUTPUT) == 0
    ):
        raise RuntimeError(
            "Output video is empty."
        )

    # Return BOTH values so the dashboard
    # can display the correct statistics.

    return frame_count, len(logged_tracks)


# =========================================================
# 5. FFMPEG H.264 CONVERSION
# =========================================================

def convert_to_h264():

    if not os.path.isfile(FFMPEG_PATH):
        raise FileNotFoundError(
            "FFmpeg executable not found. "
            "Check the configured FFmpeg path."
        )

    unique_name = (
        "dashboard_tracked_"
        + uuid.uuid4().hex[:8]
        + ".mp4"
    )

    final_path = os.path.join(
        OUTPUT_DIR,
        unique_name
    )

    command = [
        FFMPEG_PATH,
        "-y",
        "-i", RAW_OUTPUT,
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        final_path
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            "FFmpeg conversion failed:\n"
            + result.stderr[-3000:]
        )

    if (
        not os.path.exists(final_path)
        or os.path.getsize(final_path) == 0
    ):
        raise RuntimeError(
            "H.264 output was not created."
        )

    return final_path


# =========================================================
# 6. MAIN DASHBOARD
# =========================================================

if uploaded_video is None:

    st.warning(
        "Upload a road video to begin."
    )

    st.subheader(
        "VEILVEX Processing Pipeline"
    )

    st.markdown(
        """
        1. Upload a road video.
        2. Detect pedestrians and vehicles.
        3. Track objects using ByteTrack.
        4. Estimate movement direction and speed.
        5. Generate annotated video.
        6. Convert video to H.264.
        7. Display processed video.
        """
    )

else:

    st.subheader("Input Road Video")

    st.video(uploaded_video.getvalue())

    if run_button:

        input_path = None

        try:

            # SAVE INPUT VIDEO

            suffix = os.path.splitext(
                uploaded_video.name
            )[1]

            if not suffix:
                suffix = ".mp4"

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as temp_file:

                temp_file.write(
                    uploaded_video.getvalue()
                )

                input_path = temp_file.name

            # PROCESS VIDEO

            st.subheader("Processing Status")

            with st.spinner(
                "Running YOLO11 and ByteTrack..."
            ):

                frame_count, tracked_objects = (
                    process_video(input_path)
                )

            st.success(
                f"Detection and tracking completed! "
                f"{frame_count} frames processed."
            )

            # CONVERT VIDEO

            with st.spinner(
                "Converting video to H.264..."
            ):

                final_video_path = convert_to_h264()

            st.success(
                "Video conversion completed!"
            )

            # DISPLAY FINAL VIDEO

            st.subheader(
                "Tracked Output with Movement"
            )

            with open(
                final_video_path,
                "rb"
            ) as video_file:

                video_bytes = video_file.read()

            st.video(video_bytes)

            # PROCESSING STATISTICS

            st.subheader("Processing Statistics")

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Total Processed Frames",
                    frame_count
                )

            with col2:

                st.metric(
                    "Tracked Objects Observed",
                    tracked_objects
                )

            st.caption(
                f"Output saved at: {final_video_path}"
            )

        except Exception as error:

            st.error(
                f"Processing failed: {error}"
            )

        finally:

            if (
                input_path is not None
                and os.path.exists(input_path)
            ):

                os.remove(input_path)
