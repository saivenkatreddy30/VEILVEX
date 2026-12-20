# VEILVEX
### Visibility-Aware Pedestrian–Two-Wheeler Conflict Monitoring

**Team:** AiSyn  
**Institution:** SRM Institute of Science and Technology, Kattankulathur  
**Project Theme:** Theme 02 – Protecting Two-Wheeler Riders & Pedestrians

---

## Overview

VEILVEX is a computer-vision-based road-safety prototype designed to monitor potential conflicts between pedestrians and two-wheelers near hazardous road areas.

The system integrates object detection, multi-object tracking, motion analysis, pedestrian emergence detection, trajectory and occupancy prediction, visibility assessment, and safety-warning generation.

Its objective is to identify potentially dangerous pedestrian–two-wheeler interactions and generate warnings based on their movement and surrounding visibility conditions.

## Problem Statement

Pedestrians and two-wheeler riders are among the most vulnerable road users in India. Limited visibility, roadside obstructions, unpredictable pedestrian movement, and vehicle overtaking can create dangerous situations.

VEILVEX aims to address this challenge through computer vision and motion-based conflict monitoring.

## Key Features

- **Object Detection:** Identifies pedestrians and two-wheelers in video frames.
- **Multi-Object Tracking:** Maintains object identities across consecutive frames.
- **Motion Analysis:** Estimates object movement, speed, and direction.
- **Pedestrian Emergence Monitoring:** Monitors pedestrian movement and emergence into potentially hazardous areas.
- **Conflict-Zone Analysis:** Evaluates spatial relationships between road users and defined conflict zones.
- **Trajectory and Occupancy Prediction:** Analyses movement patterns to estimate potential spatial and temporal conflicts.
- **Visibility Assessment:** Evaluates image quality and visibility conditions.
- **Safety Warning Generation:** Produces warning states based on available detection, motion, and visibility information.

## System Architecture

| Module | Responsibility |
|---|---|
| `config/` | Configuration settings |
| `detection/` | Object detection and tracking |
| `geometry/` | Camera calibration and conflict-zone geometry |
| `integration/` | Integrated processing engine |
| `motion/` | Motion and trajectory analysis |
| `pedestrian/` | Pedestrian emergence monitoring |
| `prediction/` | Conflict and occupancy prediction |
| `safety_warnings/` | Safety warning logic |
| `visibility/` | Visibility and image-quality assessment |
| `warnings/` | Warning generation |
| `tools/` | Configuration and selection utilities |

## Technology Stack

- Python
- Computer Vision
- YOLO-based Object Detection
- ByteTrack-based Multi-Object Tracking
- OpenCV
- Streamlit
- Motion and Trajectory Analysis
- Geometric and Perspective-Based Analysis

## Demo Video

**Watch the VEILVEX prototype demonstration:**

[▶ WATCH VEILVEX – PROJECT DEMONSTRATION (MP4)](https://drive.google.com/file/d/1v6knUJOdGvpoLHZD78XKo1vs8G0tYoM_/view?usp=sharing)

The demonstration presents the prototype processing a sample road video and showcases its computer-vision pipeline, tracking, visibility assessment, and warning outputs.

## Prototype Results

The prototype was tested using a sample road video.

| Metric | Result |
|---|---:|
| Total frames processed | 588 / 588 |
| Unique tracked IDs | 274 |
| Processing speed | 2.27 FPS |

**Result interpretation:** These values represent the recorded processing results from the tested video. They are not real-world detection accuracy, crash prediction accuracy, or safety-effectiveness measurements.

The tested video also contained degraded visibility conditions. The system accounts for visibility limitations when generating warning states. Insufficient detection information is not treated as a confirmed conflict.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/saivenkatreddy30/VEILVEX.git
cd VEILVEX
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
streamlit run app.py
```

**Setup note:** Ensure that the required model weights, input videos, and configuration files are available in their expected locations before running the application. Refer to the source code for model filenames and paths.

## Limitations

- Processing currently operates at approximately 2.27 FPS on the recorded test configuration and is not demonstrated as a real-time deployment.
- Image-pixel coordinates are used where calibrated real-world coordinates are unavailable.
- Detection and tracking performance can be affected by lighting, blur, occlusion, camera placement, and image quality.
- Limited visibility can result in insufficient information for conflict analysis.
- The prototype has not been validated as a deployed road-safety system.

## Future Improvements

- Improve processing speed and real-time performance.
- Enhance detection and tracking under poor visibility.
- Improve camera calibration and real-world distance estimation.
- Expand testing across different road environments and weather conditions.
- Evaluate prediction performance using larger, annotated datasets.

## Team AiSyn

- Yeddula Sai Venkata Reddy
- Siranjeevi MR
- Simon Paul R
- Sujayanth S S

**Institution:** SRM Institute of Science and Technology, Kattankulathur

---

*VEILVEX – Visibility-Aware Pedestrian–Two-Wheeler Conflict Monitoring.*

*A computer-vision prototype developed for Theme 02: Protecting Two-Wheeler Riders & Pedestrians.*
