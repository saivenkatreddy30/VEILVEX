VEILVEX Phase 1 integration patch

Files in this patch:
- app.py (replace the existing root app.py)
- integration/__init__.py (new)
- integration/engine.py (new)
- safety_warnings/__init__.py and safety_warnings/warning_engine.py (new; avoids collision with Python's built-in warnings module)
- config/scene_config.json (new; safe defaults, no invented camera geometry)
- requirements.txt (clean UTF-8 minimal dependency list)

Apply by extracting this ZIP into the VEILVEX project root and allowing app.py and requirements.txt to be replaced. The new safety_warnings folder
contains the integrated warning engine; leave your original warnings folder untouched. Keep yolo11n.pt
in the project root. Keep the existing detection, geometry, motion, pedestrian,
prediction, and visibility folders unchanged.

Important: the default scene config has no conflict-zone polygon or camera
calibration. The app therefore does not claim a CLEAR result without sufficient
analysis. To activate conflict prediction, measure a polygon in the actual fixed
camera frame and enter it in config/scene_config.json or the sidebar JSON editor.
All points must be in the same coordinate system. With calibration enabled,
conflict_zone must be expressed in ground-plane metres.
