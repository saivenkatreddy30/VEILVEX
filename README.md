\# VEILVEX

\### Visibility-Aware Pedestrian–Two-Wheeler Conflict Monitoring



\*\*Team:\*\* AiSyn  

\*\*Institution:\*\* SRM Institute of Science and Technology, KTR Campus  

\*\*Theme:\*\* Theme 02 — Protecting Two-Wheeler Riders \& Pedestrians



\## Overview

VEILVEX is a computer-vision prototype designed to monitor potential pedestrian–two-wheeler conflicts in road environments. It combines object detection, object tracking, movement analysis, visibility assessment, trajectory-based conflict cues, and warning logic.



The objective is to identify potentially unsafe interactions and provide visibility-aware warnings.



\## System Modules

\- `detection/` — object detection components

\- `motion/` — movement and tracking analysis

\- `geometry/` — road geometry and spatial calculations

\- `pedestrian/` — pedestrian-related processing

\- `prediction/` — trajectory and conflict prediction

\- `visibility/` — visibility and image-quality assessment

\- `safety\_warnings/` and `warnings/` — warning logic

\- `integration/` — integration components

\- `config/` — configuration files

\- `tools/` — supporting utilities



\## Requirements

Install the Python dependencies listed in `requirements.txt`:



```bash

pip install -r requirements.txt

```



The project may also require external model weights, configuration files, and machine-specific setup. These are not guaranteed to be included in this repository.



\## Running the Prototype

The main application entry point is:



```bash

streamlit run app.py

```



Configure the required model files and dependencies before running. The exact setup may vary depending on the environment.



\## Latest Demonstration

The included prototype run processed:

\- Input resolution: 3840 × 2160

\- Frames processed: 588 / 588

\- Unique tracked IDs: 274

\- Potential-conflict frames: 40

\- Predicted-conflict event starts: 16

\- Processing speed: 2.27 FPS



These are outputs from one recorded test video, not validated safety-performance metrics.



\## Limitations

\- Processing speed is not real-time.

\- Coordinates are in pixels; physical camera calibration is disabled.

\- Visibility and camera quality were marked degraded in the recorded test.

\- Potential-conflict frames and event starts are algorithmic cues, not confirmed near-misses or crashes.

\- This is a prototype demonstration, not a validated road-safety product.



\## Team

\- Yeddula Sai Venkata Reddy

\- Siranjeevi MR

\- Simon Paul R

\- Sujayanth S S

