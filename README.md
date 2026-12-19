# VEILVEX
### Visibility-Aware Pedestrian–Two-Wheeler Conflict Monitoring

**Team:** AiSyn  
**Institution:** SRM Institute of Science and Technology, Kattankulathur

## Overview
VEILVEX is a computer-vision-based road-safety prototype designed to monitor interactions between pedestrians and two-wheelers near potentially hazardous road areas.

It combines object detection, multi-object tracking, motion analysis, pedestrian emergence detection, trajectory and occupancy prediction, visibility assessment, and warning generation.

## Key Features
- Vehicle and pedestrian detection
- Multi-object tracking
- Movement and trajectory analysis
- Pedestrian emergence monitoring
- Conflict-zone and occupancy analysis
- Visibility and image-quality assessment
- Warning-state generation

## System Architecture
- `detection/` – Object detection and tracking
- `geometry/` – Camera calibration and conflict-zone geometry
- `integration/` – Integrated processing engine
- `motion/` – Motion and trajectory analysis
- `pedestrian/` – Pedestrian emergence monitoring
- `prediction/` – Conflict and occupancy prediction
- `safety_warnings/` – Safety warning logic
- `visibility/` – Visibility assessment
- `warnings/` – Warning generation
- `tools/` – Configuration and selection utilities

## Prototype Demonstration
The prototype was tested on a sample road video.

| Metric | Result |
|---|---:|
| Frames processed | 588 / 588 |
| Unique tracked IDs | 274 |
| Processing speed | 2.27 FPS |

These are prototype processing results, not real-world safety accuracy measurements. The tested video had degraded visibility, and conflict cues should not be interpreted as confirmed crashes or near-misses.

## Installation

Clone the repository:

```bash
git clone https://github.com/saivenkatreddy30/VEILVEX.git
cd VEILVEX
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

**Note:** The dependency file, model weights, input videos, and machine-specific configuration may need to be supplied separately. The above commands describe the intended setup and should be verified on a clean machine before treating the project as independently reproducible.

## Limitations
- Current processing uses image-pixel coordinates where calibration is unavailable.
- Processing speed is not real-time.
- Performance can be affected by lighting, blur, occlusion, and camera placement.
- The prototype has not been validated as a deployed road-safety system.

## Team AiSyn
- Yeddula Sai Venkata Reddy
- Siranjeevi MR
- Simon Paul R
- Sujayanth S S

## Project Theme
**Theme 02 – Protecting Two-Wheeler Riders & Pedestrians**

Developed as a road-safety prototype for identifying potential pedestrian–two-wheeler conflicts.
