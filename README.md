# VEILVEX
### Visibility-Aware Pedestrian–Two-Wheeler Conflict Monitoring

**Hackathon Theme:** Theme 02 – Protecting Two-Wheeler Riders & Pedestrians  
**Team:** AiSyn  
**Institution:** SRM Institute of Science and Technology, Kattankulathur

---

## 1. Problem Statement

Pedestrians and two-wheeler riders are particularly vulnerable road users in Indian traffic environments. Roadside bus stops, roadside parking, and obstructed road visibility can create dangerous interactions between pedestrians and approaching motorcycles.

A pedestrian emerging from behind a stationary vehicle may enter the path of an approaching two-wheeler. These situations are difficult to anticipate because the vehicle can obstruct the rider's view of the pedestrian.

VEILVEX aims to identify potential pedestrian–two-wheeler conflicts by analysing object movement, trajectories, visibility conditions, and spatial interactions in video footage.

## 2. Proposed Solution

VEILVEX is a computer-vision-based monitoring prototype designed to detect pedestrians and two-wheelers, track their movement, and analyse potential collision scenarios.

The system combines:

- **Object Detection:** YOLO11n identifies relevant road users.
- **Object Tracking:** ByteTrack maintains object identities across video frames.
- **Movement Analysis:** Tracks object positions, movement direction, and estimated velocity.
- **Pedestrian Emergence Analysis:** Analyses pedestrian movement into potentially hazardous areas.
- **Trajectory Prediction:** Estimates future movement based on observed trajectories.
- **Conflict Analysis:** Evaluates potential spatial and temporal overlap between pedestrians and two-wheelers.
- **Visibility Assessment:** Evaluates video and visibility conditions that may affect reliable detection.
- **Safety Warnings:** Generates warning states based on the available observations and analysis.

The goal is to move beyond simple object detection and towards understanding interactions between vulnerable road users.

## 3. System Architecture

The project is organised into modular components:

| Component | Responsibility |
|---|---|
| `detection/` | Object detection and tracking |
| `motion/` | Movement and trajectory analysis |
| `pedestrian/` | Pedestrian movement and emergence analysis |
| `prediction/` | Future movement estimation |
| `geometry/` | Spatial and geometric calculations |
| `visibility/` | Visibility and image-quality assessment |
| `safety_warnings/` | Safety warning analysis |
| `warnings/` | Warning generation and handling |
| `integration/` | Integration of system components |
| `tools/` | Supporting utilities |
| `config/` | Configuration files |

The main application entry point is `app.py`.

## 4. How It Works

1. **Video Input:** The system receives road-scene video footage.
2. **Detection:** YOLO11n detects pedestrians and two-wheelers.
3. **Tracking:** ByteTrack maintains object identities across frames.
4. **Movement Analysis:** The system analyses tracked positions and movement patterns.
5. **Pedestrian Emergence:** Pedestrian movement into potentially dangerous areas is examined.
6. **Trajectory Analysis:** The system estimates future movement using available tracking information.
7. **Conflict Assessment:** Potential interactions are evaluated using spatial and temporal information.
8. **Visibility Assessment:** Image quality and visibility conditions are considered when interpreting results.
9. **Warning Generation:** The system produces warning states based on the available evidence.

## 5. Technology Stack

- **Programming Language:** Python
- **Computer Vision:** OpenCV
- **Object Detection:** Ultralytics YOLO11n
- **Object Tracking:** ByteTrack
- **Numerical Processing:** NumPy
- **Video Processing:** OpenCV and FFmpeg

## 6. Repository Structure

```text
VEILVEX/
│
├── app.py
├── app_backup.py
├── README.md
├── README_PHASE1.txt
├── requirements.txt
├── yolo11n.pt
│
├── config/
├── detection/
├── geometry/
├── integration/
├── motion/
├── pedestrian/
├── prediction/
├── safety_warnings/
├── tools/
├── visibility/
└── warnings/
```

The YOLO11n model weights are included in the repository root alongside `app.py`.

## 7. Installation and Setup

### Prerequisites

- Python installed on your system
- Git
- A webcam or compatible video input
- A computer capable of running YOLO11n
- NVIDIA GPU support is recommended for faster inference, but actual performance depends on the hardware and configuration.

### Step 1: Clone the Repository

```bash
git clone https://github.com/saivenkatreddy30/VEILVEX.git
cd VEILVEX
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux/macOS**
```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify Model Placement

Ensure that `yolo11n.pt` is present in the project root directory, in the same directory as `app.py`.

```text
VEILVEX/
├── app.py
├── yolo11n.pt
└── requirements.txt
```

The application loads the model from this location.

### Step 5: Run the Application

```bash
python app.py
```

Follow the application's input and configuration requirements when selecting video or camera input.

## 8. Testing and Observations

The integrated prototype was evaluated using road-scene video footage.

Observed processing results from one test run:

- Total frames processed: **588**
- Unique tracked IDs: **274**
- Video processing completed for all 588 frames.
- An integrated output video was generated.

The system also produced visibility-related warning states during testing.

One observed conflict-analysis result was `INSUFFICIENT_DATA` when both a pedestrian track and a motorcycle track were not simultaneously available.

These observations demonstrate the importance of considering detection availability and visibility conditions when interpreting potential conflicts.

*These figures represent a particular test run, not a general accuracy or performance benchmark.*

## 9. Limitations and Future Improvements

### Current Limitations

- Detection reliability can decrease in poor lighting, rain, and low-quality video.
- Occlusion can prevent continuous tracking of pedestrians and two-wheelers.
- Conflict analysis requires sufficient observations of the relevant road users.
- Pixel-based movement estimates can be affected by camera perspective.
- Real-world deployment requires additional calibration and field testing.
- Warning reliability has not yet been established through large-scale real-world validation.

### Future Improvements

- Improve camera calibration and real-world distance estimation.
- Enhance trajectory and time-to-intersection prediction.
- Evaluate performance under night-time, rainy, and low-visibility conditions.
- Improve handling of occlusion and interrupted tracking.
- Integrate roadside visual or audible warning systems.
- Conduct larger-scale testing using diverse Indian road scenarios.

## 10. Demo

**Project Demo Video:**  
[Watch VEILVEX Demo](https://drive.google.com/file/d/1v6knUJOdGvpoLHZD78XKo1vs8G0tYoM_/view?usp=sharing)

## 11. Team

**Team Name:** AiSyn  
**Institution:** SRM Institute of Science and Technology, Kattankulathur

## 12. Project Repository

[GitHub – VEILVEX](https://github.com/saivenkatreddy30/VEILVEX)

---

**VEILVEX – Making road interactions more visible, predictable, and safer for vulnerable road users.**
