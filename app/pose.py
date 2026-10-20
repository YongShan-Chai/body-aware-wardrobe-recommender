"""Pose landmark extraction behind one swappable function (docs/unresolved-decisions.md D2).

`estimate_landmarks(image_bytes)` decodes the image in memory and returns plain dicts.
The body photo is never written to disk by this module. MediaPipe and OpenCV are imported
lazily so the rest of the app and its tests do not need them.
"""
import atexit
import threading

from .paths import MODEL_PATH

_lock = threading.Lock()
_landmarker = None


def close():
    """Close the landmarker before interpreter shutdown (MediaPipe's own __del__ raises noisy errors on exit)."""
    global _landmarker
    if _landmarker is not None:
        _landmarker.close()
        _landmarker = None


atexit.register(close)


class ImageDecodeError(ValueError):
    pass


class PoseUnavailable(RuntimeError):
    pass


def _get_landmarker():
    global _landmarker
    if _landmarker is not None:
        return _landmarker
    if not MODEL_PATH.exists():
        raise PoseUnavailable(
            f"Pose model file not found at {MODEL_PATH}. See README for the one-time download step."
        )
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision

    options = vision.PoseLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=vision.RunningMode.IMAGE,
        num_poses=2,  # ask for two so a second person can be detected and rejected
    )
    _landmarker = vision.PoseLandmarker.create_from_options(options)
    return _landmarker


def estimate_landmarks(image_bytes: bytes) -> dict:
    """Return {"width", "height", "num_poses", "landmarks"} for the first detected pose.

    `landmarks` is a list of 33 dicts with x, y, z, visibility, presence (image-normalised),
    or an empty list when no pose was found.
    """
    import cv2
    import mediapipe as mp
    import numpy as np

    buffer = np.frombuffer(image_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
    if bgr is None:
        raise ImageDecodeError("The file could not be read as an image.")
    height, width = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

    with _lock:
        result = _get_landmarker().detect(mp_image)

    poses = result.pose_landmarks or []
    landmarks = [
        {"x": p.x, "y": p.y, "z": p.z,
         "visibility": p.visibility if p.visibility is not None else 0.0,
         "presence": p.presence if p.presence is not None else 0.0}
        for p in (poses[0] if poses else [])
    ]
    return {"width": width, "height": height, "num_poses": len(poses), "landmarks": landmarks}
