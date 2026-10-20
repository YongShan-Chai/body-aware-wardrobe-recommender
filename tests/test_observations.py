import pytest

from app import observations as obs
from tests.helpers import make_landmarks

W = H = 1000


def codes(failures):
    return {f["code"] for f in failures}


# ---- 1. supported proportion calculations -------------------------------------------------

def test_balanced_torso_leg_and_similar_shoulder_hip():
    lm = make_landmarks()
    assert obs.validate_landmarks(lm, W, H) == []
    result = obs.compute_observations(lm, W, H)
    assert result["torso_leg"]["value"] == "balanced"
    assert result["shoulder_hip"]["value"] == "similar"
    assert result["torso_leg"]["source"] == "estimated"
    assert result["landmark_quality"] == "high"


@pytest.mark.parametrize("hip_y, ankle_y, expected", [
    (0.60, 0.90, "upper_longer"),   # upper 0.40 vs leg 0.30
    (0.40, 0.92, "legs_longer"),    # upper 0.20 vs leg 0.52
])
def test_torso_leg_categories(hip_y, ankle_y, expected):
    result = obs.compute_observations(make_landmarks(hip_y=hip_y, ankle_y=ankle_y), W, H)
    assert result["torso_leg"]["value"] == expected


@pytest.mark.parametrize("hip_half, expected", [(0.04, "shoulders_broader"), (0.08, "hips_broader")])
def test_shoulder_hip_categories(hip_half, expected):
    result = obs.compute_observations(make_landmarks(hip_half=hip_half), W, H)
    assert result["shoulder_hip"]["value"] == expected


def test_ratio_uses_pixel_distances_not_normalised_coordinates():
    # Leaning body in a tall image: pixel maths gives 'balanced'; naive normalised maths would not.
    lm = make_landmarks(hip_cx=0.7)
    result = obs.compute_observations(lm, 400, 1000)
    assert result["torso_leg"]["value"] == "balanced"
    assert result["technical_detail"]["torso_leg_ratio"] == pytest.approx(0.651, abs=0.01)


def test_near_boundary_flag():
    # ratio close to the 0.70 cut-off is flagged
    lm = make_landmarks(hip_y=0.55, ankle_y=0.95)  # upper 0.35, leg 0.40 -> 0.875 (clearly above)
    assert obs.compute_observations(lm, W, H)["torso_leg"]["near_boundary"] is False
    lm = make_landmarks(shoulder_y=0.20, hip_y=0.48, ankle_y=0.88)  # upper 0.28 / leg 0.40 = 0.70
    assert obs.compute_observations(lm, W, H)["torso_leg"]["near_boundary"] is True


def test_result_is_labelled_as_estimate():
    result = obs.compute_observations(make_landmarks(), W, H)
    assert "not body measurements" in result["labels"]["estimate"]
    assert "does not describe how accurate" in result["labels"]["quality"]


# ---- 2. invalid or missing landmark handling -----------------------------------------------

def test_no_pose():
    assert codes(obs.validate_landmarks([], W, H, num_poses=0)) == {"no_pose"}


def test_multiple_people():
    assert "multiple_people" in codes(obs.validate_landmarks(make_landmarks(), W, H, num_poses=2))


def test_too_few_landmarks():
    assert codes(obs.validate_landmarks(make_landmarks()[:20], W, H)) == {"missing_landmarks"}


def test_low_visibility_landmarks():
    lm = make_landmarks()
    lm[27]["visibility"] = 0.2
    failures = obs.validate_landmarks(lm, W, H)
    assert "low_visibility" in codes(failures)
    assert "left ankle" in failures[0]["message"]


def test_body_out_of_frame():
    lm = make_landmarks(ankle_y=1.2)
    assert "out_of_frame" in codes(obs.validate_landmarks(lm, W, H))


def test_body_too_small():
    lm = make_landmarks(shoulder_y=0.40, hip_y=0.50, ankle_y=0.60, shoulder_half=0.05, hip_half=0.02)
    assert "body_too_small" in codes(obs.validate_landmarks(lm, W, H))


def test_not_facing_camera():
    lm = make_landmarks(shoulder_half=0.02, hip_half=0.02)
    assert "not_frontal" in codes(obs.validate_landmarks(lm, W, H))


def test_degenerate_geometry():
    lm = make_landmarks(hip_half=0.0)
    assert codes(obs.validate_landmarks(lm, W, H)) == {"degenerate_geometry"}


# ---- 3. user correction of observations ----------------------------------------------------

def test_confirm_estimate_unchanged():
    out = obs.apply_corrections({"torso_leg": "balanced"}, {"torso_leg": "balanced"})
    assert out["torso_leg"] == {"value": "balanced", "source": "estimated_confirmed"}


def test_user_correction_replaces_estimate():
    out = obs.apply_corrections({"torso_leg": "balanced"}, {"torso_leg": "legs_longer"})
    assert out["torso_leg"] == {"value": "legs_longer", "source": "user_corrected"}


def test_manual_entry_without_estimate():
    out = obs.apply_corrections(None, {"waist_pos": "lower"})
    assert out["waist_pos"] == {"value": "lower", "source": "user_entered"}
    assert out["torso_leg"] == {"value": None, "source": "not_provided"}


def test_user_can_mark_not_sure():
    out = obs.apply_corrections({"torso_leg": "balanced"}, {"torso_leg": None})
    assert out["torso_leg"] == {"value": None, "source": "not_provided"}


def test_absent_correction_keeps_estimate():
    out = obs.apply_corrections({"shoulder_hip": "similar"}, {})
    assert out["shoulder_hip"] == {"value": "similar", "source": "estimated_confirmed"}


def test_invalid_correction_rejected():
    with pytest.raises(ValueError):
        obs.apply_corrections(None, {"torso_leg": "very_long"})
