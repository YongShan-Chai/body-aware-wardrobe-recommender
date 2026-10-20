"""Validation of pose landmarks and the small set of proportion observations.

Landmarks are expected as a list of 33 dicts with x, y (image-normalised) and
visibility, as produced by `app.pose.estimate_landmarks`. Nothing here needs
MediaPipe, so it can be tested with synthetic landmarks.

All values are rough estimates from joint positions in one 2D photo. They are
not body measurements.
"""
import json
import math

from .paths import THRESHOLDS_PATH

OBSERVATIONS = {
    "torso_leg": {
        "label": "Upper body to leg balance",
        "values": ["upper_longer", "balanced", "legs_longer"],
        "rule_key": "OBS_TORSO_LEG",
    },
    "shoulder_hip": {
        "label": "Shoulder to hip width relation",
        "values": ["shoulders_broader", "similar", "hips_broader"],
        "rule_key": "OBS_SHOULDER_HIP",
    },
    "waist_pos": {
        "label": "Waist position",
        "values": ["higher", "mid", "lower"],
        "rule_key": "OBS_WAIST_POS",
    },
}

# Observations that are derived from landmarks. Waist position is user-entered (no waist landmark).
ESTIMATED = ("torso_leg", "shoulder_hip")

ESTIMATE_NOTICE = (
    "These are rough estimates from joint positions in one 2D photo, not body measurements. "
    "Clothing, posture and camera angle affect them. Please confirm or change each one."
)
QUALITY_NOTICE = (
    "Landmark quality describes how clearly the pose model found the joints used. "
    "It does not describe how accurate the observations are."
)


def load_thresholds(path=THRESHOLDS_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class Failure(dict):
    def __init__(self, code, message):
        super().__init__(code=code, message=message)


def _pt(landmarks, index, width, height):
    lm = landmarks[index]
    return (lm["x"] * width, lm["y"] * height)


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _mid(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def validate_landmarks(landmarks, width, height, thresholds=None, num_poses=1):
    """Return a list of Failure objects. An empty list means the checks passed."""
    th = thresholds or load_thresholds()
    failures = []

    if num_poses == 0 or not landmarks:
        return [Failure("no_pose", "No person was detected. Use a clear, well-lit photo of one person standing and facing the camera.")]
    if num_poses > 1:
        failures.append(Failure("multiple_people", "More than one person was detected. Use a photo with only one person."))

    req = th["required_landmarks"]
    needed = {name: idx for name, idx in req.items()}
    if len(landmarks) <= max(needed.values()):
        return failures + [Failure("missing_landmarks", "The pose result did not contain the expected landmarks.")]

    low = [n for n, i in needed.items() if landmarks[i].get("visibility", 0.0) < th["min_visibility"]]
    if low:
        failures.append(Failure(
            "low_visibility",
            "These body points were not clearly visible: " + ", ".join(n.replace("_", " ") for n in low)
            + ". Try a photo with the full body in view and the arms and clothing away from the hips.",
        ))

    tol = th["frame_tolerance"]
    outside = [
        n for n, i in needed.items()
        if not (-tol <= landmarks[i]["x"] <= 1 + tol and -tol <= landmarks[i]["y"] <= 1 + tol)
    ]
    if outside:
        failures.append(Failure(
            "out_of_frame",
            "Part of the body appears to be outside the photo. Step back so the head to feet are in view.",
        ))

    if failures:
        return failures

    pts = {n: _pt(landmarks, i, width, height) for n, i in needed.items()}
    sh_mid = _mid(pts["left_shoulder"], pts["right_shoulder"])
    hip_mid = _mid(pts["left_hip"], pts["right_hip"])
    ank_mid = _mid(pts["left_ankle"], pts["right_ankle"])
    upper = _dist(sh_mid, hip_mid)
    leg = _dist(hip_mid, ank_mid)
    shoulder_w = _dist(pts["left_shoulder"], pts["right_shoulder"])
    hip_w = _dist(pts["left_hip"], pts["right_hip"])

    if upper <= 1e-6 or leg <= 1e-6 or hip_w <= 1e-6:
        return [Failure("degenerate_geometry", "The detected body points could not be used for the calculation.")]

    span = abs(ank_mid[1] - sh_mid[1]) / height
    if span < th["min_body_span_fraction"]:
        failures.append(Failure("body_too_small", "The body is too small in the photo. Move closer so the full body fills more of the frame."))

    if shoulder_w / upper < th["min_shoulder_to_upper_body_ratio"]:
        failures.append(Failure("not_frontal", "The body may not be facing the camera. Use a straight-on frontal photo."))
    return failures


def _band(value, low_cut, high_cut, low_label, mid_label, high_label, margin):
    if value < low_cut:
        label = low_label
    elif value > high_cut:
        label = high_label
    else:
        label = mid_label
    near = any(abs(value - cut) <= cut * margin for cut in (low_cut, high_cut))
    return label, near


def quality_label(min_visibility, th):
    bands = th["quality_bands"]
    if min_visibility >= bands["high"]:
        return "high"
    if min_visibility >= bands["medium"]:
        return "medium"
    return "low"


def compute_observations(landmarks, width, height, thresholds=None):
    """Compute the landmark-derived observations. Assumes validate_landmarks passed."""
    th = thresholds or load_thresholds()
    req = th["required_landmarks"]
    pts = {n: _pt(landmarks, i, width, height) for n, i in req.items()}
    sh_mid = _mid(pts["left_shoulder"], pts["right_shoulder"])
    hip_mid = _mid(pts["left_hip"], pts["right_hip"])
    ank_mid = _mid(pts["left_ankle"], pts["right_ankle"])

    upper = _dist(sh_mid, hip_mid)
    leg = _dist(hip_mid, ank_mid)
    shoulder_w = _dist(pts["left_shoulder"], pts["right_shoulder"])
    hip_w = _dist(pts["left_hip"], pts["right_hip"])
    tl_ratio = upper / leg
    sh_ratio = shoulder_w / hip_w

    margin = th["near_boundary_relative_margin"]
    tl_cfg, sh_cfg = th["torso_leg_ratio"], th["shoulder_hip_ratio"]
    tl_value, tl_near = _band(tl_ratio, tl_cfg["legs_longer_below"], tl_cfg["upper_longer_above"],
                              "legs_longer", "balanced", "upper_longer", margin)
    sh_value, sh_near = _band(sh_ratio, sh_cfg["hips_broader_below"], sh_cfg["shoulders_broader_above"],
                              "hips_broader", "similar", "shoulders_broader", margin)

    min_vis = min(landmarks[i]["visibility"] for i in req.values())
    return {
        "torso_leg": {"value": tl_value, "near_boundary": tl_near, "source": "estimated"},
        "shoulder_hip": {"value": sh_value, "near_boundary": sh_near, "source": "estimated"},
        "landmark_quality": quality_label(min_vis, th),
        "min_landmark_visibility": round(min_vis, 3),
        "technical_detail": {
            "torso_leg_ratio": round(tl_ratio, 3),
            "shoulder_hip_joint_ratio": round(sh_ratio, 3),
            "note": "Ratios use joint positions, not the body outline. Cut-offs are placeholders (config/observation-thresholds.json).",
        },
        "labels": {"estimate": ESTIMATE_NOTICE, "quality": QUALITY_NOTICE},
    }


def apply_corrections(estimated, corrections):
    """Merge landmark estimates with the user's choices.

    estimated:   {obs: value or None} from the analysis step (may be empty/None).
    corrections: {obs: value or None} the user chose on the confirmation form.
                 A key that is absent means "leave as estimated". None means "not sure".
    Returns {obs: {"value": ..., "source": ...}} using only the confirmed values.
    Raises ValueError for values outside the closed vocabulary.
    """
    estimated = estimated or {}
    corrections = corrections or {}
    confirmed = {}
    for key, spec in OBSERVATIONS.items():
        est = estimated.get(key)
        if key in corrections:
            value = corrections[key]
            if value is not None and value not in spec["values"]:
                raise ValueError(f"Invalid value {value!r} for {key}")
            if value is None:
                source = "not_provided"
            elif value == est:
                source = "estimated_confirmed"
            elif est is None:
                source = "user_entered"
            else:
                source = "user_corrected"
        else:
            if est is not None and est not in spec["values"]:
                raise ValueError(f"Invalid estimated value {est!r} for {key}")
            value = est
            source = "estimated_confirmed" if est is not None else "not_provided"
        confirmed[key] = {"value": value, "source": source}
    return confirmed
