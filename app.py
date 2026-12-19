import json
import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

import cv2
import streamlit as st
from ultralytics import YOLO

from integration.engine import VEILVEXEngine

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "yolo11n.pt"
OUTPUT_DIR = ROOT / "output"
CONFIG_PATH = ROOT / "config" / "scene_config.json"
TARGET_CLASSES = [0, 2, 3, 5]  # person, car, motorcycle, bus (COCO)

st.set_page_config(page_title="VEILVEX", page_icon="🚦", layout="wide")
st.title("🚦 VEILVEX")
st.subheader("Visibility-Aware Pedestrian–Two-Wheeler Conflict Monitoring")
st.caption("Phase 1 integration: YOLO + ByteTrack + movement + emergence + trajectory/occupancy prediction + visibility + warnings")


def read_default_config():
    if CONFIG_PATH.exists():
        return CONFIG_PATH.read_text(encoding="utf-8")
    return json.dumps({
        "calibration": {"enabled": False, "image_points": [], "world_points": []},
        "road_boundary_x": None,
        "conflict_zone": None,
    }, indent=2)


def convert_to_h264(source_path):
    candidates = [shutil.which("ffmpeg")]
    known = Path(r"C:\Program Files\GNU Octave\Octave-11.1.0\mingw64\bin\ffmpeg.exe")
    if known.is_file():
        candidates.append(str(known))
    ffmpeg = next((p for p in candidates if p and Path(p).is_file()), None)
    if not ffmpeg:
        return None

    destination = OUTPUT_DIR / f"veilvex_{uuid.uuid4().hex[:8]}.mp4"
    command = [ffmpeg, "-y", "-i", str(source_path), "-c:v", "libx264",
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(destination)]
    completed = subprocess.run(command, capture_output=True, text=True)
    if completed.returncode != 0 or not destination.exists() or destination.stat().st_size == 0:
        detail = completed.stderr[-2000:] if completed.stderr else "No FFmpeg error details."
        raise RuntimeError(f"FFmpeg conversion failed: {detail}")
    return destination


def draw_overlay(frame, summary, tracks, config):
    # Draw configured conflict polygon only in pixel-coordinate mode.
    zone = config.get("conflict_zone")
    calibration_enabled = (config.get("calibration") or {}).get("enabled", False)
    if zone and not calibration_enabled:
        import numpy as np
        polygon = np.array(zone, dtype="int32").reshape((-1, 1, 2))
        cv2.polylines(frame, [polygon], True, (255, 180, 0), 2)

    for item in summary.get("tracks", []):
        track_id = item["track_id"]
        matching = next((t for t in tracks if t["track_id"] == track_id), None)
        if matching is None:
            continue
        x1, y1, x2, y2 = map(int, matching["bbox"])
        label = f"{item['class_name']} ID:{track_id} {item['direction']} {item['speed']:.1f}"
        cv2.putText(frame, label, (max(5, x1), max(20, y1 - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 255), 2, cv2.LINE_AA)
        if item["class_name"] == "person" and item["emergence"] not in {
            "INSUFFICIENT_DATA", "BOUNDARY_NOT_CONFIGURED", "NOT_APPLICABLE"
        }:
            cv2.putText(frame, item["emergence"], (max(5, x1), min(frame.shape[0]-8, y2+18)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 0), 1, cv2.LINE_AA)

    warning = summary["warning"]["warning"]
    colors = {
        "POTENTIAL_CONFLICT": (0, 0, 255),
        "SENSOR_UNRELIABLE": (0, 0, 255),
        "VISIBILITY_LIMITED": (0, 165, 255),
        "CAUTION": (0, 165, 255),
        "CLEAR": (0, 180, 0),
    }
    cv2.rectangle(frame, (8, 8), (min(frame.shape[1]-8, 430), 48), (20, 20, 20), -1)
    cv2.putText(frame, f"VEILVEX: {warning}", (18, 35), cv2.FONT_HERSHEY_SIMPLEX,
                0.75, colors.get(warning, (255, 255, 255)), 2, cv2.LINE_AA)
    return frame


def process_video(input_path, scene_config):
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(f"Model file not found: {MODEL_PATH}. Put yolo11n.pt in the VEILVEX root folder.")

    OUTPUT_DIR.mkdir(exist_ok=True)
    raw_output = OUTPUT_DIR / f"veilvex_phase1_{uuid.uuid4().hex[:8]}.mp4"
    model = YOLO(str(MODEL_PATH))
    engine = VEILVEXEngine(scene_config)
    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError("Could not open the uploaded video.")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if width <= 0 or height <= 0:
        cap.release()
        raise RuntimeError("The uploaded video has invalid dimensions.")

    writer = cv2.VideoWriter(str(raw_output), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    if not writer.isOpened():
        cap.release()
        raise RuntimeError("Could not create the output video. Check the output folder permissions.")

    progress = st.progress(0.0)
    status_line = st.empty()
    frame_number = 0
    latest_summary = {}
    all_track_ids = set()

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            timestamp = frame_number / fps
            result = model.track(frame, persist=True, tracker="bytetrack.yaml",
                                 classes=TARGET_CLASSES, conf=0.25, verbose=False)[0]
            tracks = []
            if result.boxes is not None and result.boxes.id is not None:
                boxes = result.boxes.xyxy.cpu().numpy()
                ids = result.boxes.id.int().cpu().tolist()
                classes = result.boxes.cls.int().cpu().tolist()
                confidences = result.boxes.conf.cpu().tolist()
                for box, track_id, class_id, confidence in zip(boxes, ids, classes, confidences):
                    tracks.append({"track_id": int(track_id), "class_id": int(class_id),
                                   "bbox": [float(v) for v in box], "confidence": float(confidence)})
                    all_track_ids.add(int(track_id))

            latest_summary = engine.process_frame(frame, tracks, timestamp)
            annotated = result.plot()
            annotated = draw_overlay(annotated, latest_summary, tracks, scene_config)
            writer.write(annotated)
            frame_number += 1
            if total_frames > 0:
                progress.progress(min(frame_number / total_frames, 1.0))
            status_line.write(f"Processed {frame_number} / {total_frames or '?'} frames")
    finally:
        cap.release()
        writer.release()

    if frame_number == 0 or not raw_output.exists() or raw_output.stat().st_size == 0:
        raise RuntimeError("No usable frames were processed.")

    return raw_output, frame_number, len(all_track_ids), latest_summary


with st.sidebar:
    st.header("System controls")
    uploaded_video = st.file_uploader("Upload road video", type=["mp4", "avi", "mov", "mkv"])
    st.divider()
    st.subheader("Scene configuration")
    st.caption("Use pixel coordinates for an initial fixed-camera experiment. Do not enter guessed calibration or conflict-zone points.")
    config_text = st.text_area("Scene configuration (JSON)", value=read_default_config(), height=260)
    run_button = st.button("Run integrated VEILVEX", type="primary", disabled=uploaded_video is None)

if uploaded_video is None:
    st.info("Upload a road video from the sidebar to start.")
    st.markdown("**Integrated processing:** detection → tracking → movement/emergence → trajectory and occupancy → visibility assessment → warning engine.")
else:
    st.subheader("Input video")
    st.video(uploaded_video.getvalue())

    if run_button:
        try:
            scene_config = json.loads(config_text)
            if not isinstance(scene_config, dict):
                raise ValueError("Scene configuration must be a JSON object.")
            zone = scene_config.get("conflict_zone")
            if zone is not None and (not isinstance(zone, list) or len(zone) < 3):
                raise ValueError("conflict_zone must be null or a list of at least 3 [x, y] points.")
            calibration_cfg = scene_config.get("calibration") or {}
            if calibration_cfg.get("enabled"):
                if len(calibration_cfg.get("image_points", [])) != 4 or len(calibration_cfg.get("world_points", [])) != 4:
                    raise ValueError("Enabled calibration requires exactly 4 image_points and 4 corresponding world_points.")
                if zone is None:
                    raise ValueError("When calibration is enabled, provide a conflict_zone in ground-plane metres too.")

            suffix = Path(uploaded_video.name).suffix or ".mp4"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
                temp.write(uploaded_video.getvalue())
                input_path = Path(temp.name)

            try:
                with st.spinner("Running integrated detection, tracking and safety analysis..."):
                    raw_path, frames, track_count, summary = process_video(input_path, scene_config)
            finally:
                input_path.unlink(missing_ok=True)

            st.success(f"Processing finished: {frames} frames, {track_count} unique tracked IDs.")
            final_path = None
            try:
                final_path = convert_to_h264(raw_path)
            except Exception as conversion_error:
                st.warning(f"H.264 conversion was not available: {conversion_error}. Trying the OpenCV output directly.")
            video_to_show = final_path if final_path else raw_path
            st.subheader("Integrated output video")
            st.video(video_to_show.read_bytes())

            warning = summary.get("warning", {})
            st.subheader("Latest-frame system status")
            st.metric("Warning state", warning.get("warning", "UNKNOWN"))
            st.write("**Reasons:**", " ".join(warning.get("reasons", [])))
            a, b, c = st.columns(3)
            a.metric("Camera quality", summary.get("quality", {}).get("status", "UNKNOWN"))
            b.metric("Visibility state", summary.get("visibility", {}).get("visibility_state", "UNKNOWN"))
            c.metric("Coordinate mode", summary.get("coordinate_mode", "unknown"))
            st.write("**Conflict analysis:**", summary.get("conflict", {}))
            st.write("**Tracked objects in final frame:**", summary.get("tracks", []))

            if not summary.get("configured_conflict_zone"):
                st.warning("Conflict-zone prediction is intentionally not activated: no measured zone was supplied. The system will show CAUTION rather than falsely claiming CLEAR.")
            if summary.get("coordinate_mode") == "pixel":
                st.caption("Pixel-space mode: movement and geometry are experimental image-coordinate calculations, not metres or real-world speeds.")
            st.caption(f"Raw output: {raw_path}")
            if final_path:
                st.caption(f"H.264 output: {final_path}")
        except Exception as exc:
            st.error(f"VEILVEX processing failed: {exc}")
