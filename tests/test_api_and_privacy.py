import os
import tempfile

import pytest
from fastapi.testclient import TestClient

from app import main, pose
from app.paths import MODEL_PATH, ROOT
from app.wardrobe import load_sample_wardrobe

client = TestClient(main.app)
SAMPLE = load_sample_wardrobe()["items"]


def snapshot():
    """Every file in the project, excluding the virtualenv and caches."""
    files = set()
    for p in ROOT.rglob("*"):
        try:
            if p.is_file() and not {".venv", "__pycache__", ".pytest_cache", ".claude"} & set(p.parts):
                files.add((str(p), p.stat().st_size))
        except OSError:
            pass
    return files


def test_config_exposes_notices_and_known_gaps():
    cfg = client.get("/api/config").json()
    assert "unreviewed" in cfg["rule_set_status"]
    assert cfg["rule_vocabulary_gaps"]
    assert "SAMPLE DATA" in cfg["notices"]["sample"]


def test_recommend_end_to_end():
    body = {"estimated": {"torso_leg": {"value": "balanced"}, "shoulder_hip": {"value": "similar"}},
            "corrections": {"waist_pos": "lower", "torso_leg": "upper_longer"},
            "objective": "OBJ_BALANCE", "occasion": "work", "wardrobe": SAMPLE}
    res = client.post("/api/recommend", json=body)
    assert res.status_code == 200
    data = res.json()
    assert data["confirmed_observations"]["torso_leg"]["source"] == "user_corrected"
    assert data["recommended"] and all("work" in e["item"]["occasions"] for e in data["recommended"])
    assert res.json() == client.post("/api/recommend", json=body).json()  # deterministic over HTTP


def test_recommend_rejects_invalid_wardrobe_and_values():
    bad = [{"id": "x", "name": "x", "category": "hat", "occasions": ["casual"]}]
    res = client.post("/api/recommend", json={"objective": "OBJ_BALANCE", "occasion": "any", "wardrobe": bad})
    assert res.status_code == 422 and res.json()["problems"]
    res = client.post("/api/recommend", json={"corrections": {"torso_leg": "nope"}, "objective": "OBJ_BALANCE", "wardrobe": SAMPLE})
    assert res.status_code == 422


def test_upload_type_and_size_limits():
    assert client.post("/api/analyze", content=b"abc", headers={"content-type": "text/plain"}).status_code == 415
    assert client.post("/api/analyze", content=b"", headers={"content-type": "image/jpeg"}).status_code == 400
    big = b"\0" * (main.MAX_IMAGE_BYTES + 1)
    assert client.post("/api/analyze", content=big, headers={"content-type": "image/jpeg"}).status_code == 413


def test_large_upload_leaves_no_files_behind(monkeypatch, tmp_path):
    """Privacy check (acceptance A14): a >1 MB body must not be written to temp storage or the project.

    The default temp directory is redirected to an empty folder so any spill-to-disk is visible.
    """
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    monkeypatch.setattr(pose, "estimate_landmarks", lambda data: {"width": 10, "height": 10, "num_poses": 0, "landmarks": []})
    before = snapshot()
    payload = os.urandom(3 * 1024 * 1024)
    res = client.post("/api/analyze", content=payload, headers={"content-type": "image/jpeg"})
    assert res.status_code == 200 and res.json()["valid"] is False
    assert list(tmp_path.iterdir()) == []
    assert snapshot() == before


def test_analyze_endpoint_valid_and_rejected_paths(monkeypatch):
    from tests.helpers import make_landmarks
    result = {"width": 1000, "height": 1000, "num_poses": 1, "landmarks": make_landmarks()}
    monkeypatch.setattr(pose, "estimate_landmarks", lambda data: result)
    data = client.post("/api/analyze", content=b"x", headers={"content-type": "image/png"}).json()
    assert data["valid"] is True
    assert data["estimate"]["torso_leg"]["value"] == "balanced"
    assert "discarded" in data["photo_status"]
    assert "waist_pos" not in data["estimate"]  # no waist landmark: waist is always user-entered

    result = {**result, "num_poses": 2}
    data = client.post("/api/analyze", content=b"x", headers={"content-type": "image/png"}).json()
    assert data["valid"] is False and data["failures"][0]["code"] == "multiple_people"


def test_unreadable_image_is_reported_not_stored():
    pytest.importorskip("cv2")
    pytest.importorskip("mediapipe")
    before = snapshot()
    res = client.post("/api/analyze", content=b"not an image", headers={"content-type": "image/jpeg"})
    assert res.status_code in (200, 503)
    if res.status_code == 200:
        assert res.json()["failures"][0]["code"] == "unreadable_image"
    assert snapshot() == before


@pytest.mark.skipif(not MODEL_PATH.exists(), reason="pose model file not downloaded")
def test_real_pose_pipeline_rejects_blank_image():
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")
    pytest.importorskip("mediapipe")
    ok, buf = cv2.imencode(".jpg", np.full((480, 360, 3), 200, dtype=np.uint8))
    res = client.post("/api/analyze", content=buf.tobytes(), headers={"content-type": "image/jpeg"})
    assert res.status_code == 200
    data = res.json()
    assert data["valid"] is False and data["failures"][0]["code"] == "no_pose"
