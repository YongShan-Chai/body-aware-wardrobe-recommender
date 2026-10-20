"""FastAPI app. Local use only. Nothing is persisted: the server is stateless.

Privacy: /api/analyze reads the raw request body (no multipart upload helper, which may
spool large files to a temporary directory), decodes it in memory and discards it.
Image bytes are never logged.
"""
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import engine, observations, pose, wardrobe
from .paths import STATIC_DIR

MAX_IMAGE_BYTES = 4 * 1024 * 1024
ALLOWED_TYPES = {"image/jpeg", "image/png"}

app = FastAPI(title="Proportion-guided wardrobe recommender (prototype)", docs_url=None, redoc_url=None)

_RULE_SET = engine.load_rule_set()
_SOURCES = engine.load_sources()
_VOCAB = wardrobe.load_vocabulary()


class RecommendRequest(BaseModel):
    estimated: Optional[dict] = None
    corrections: Optional[dict] = None
    objective: str
    occasion: str = "any"
    wardrobe: list


@app.get("/api/config")
def get_config():
    return {
        "notices": {
            "prototype": "Prototype. Recommendations use provisional, unreviewed candidate rules from a small evidence review.",
            "sample": wardrobe.load_sample_wardrobe()["disclosure"],
            "estimate": observations.ESTIMATE_NOTICE,
            "disclaimer": "Results are options that may support the selected objective. They are not guaranteed, not a measurement, "
                          "not a size or fit assessment, and not a health or weight assessment.",
        },
        "rule_set_status": engine.RULE_SET_STATUS,
        "objectives": engine.OBJECTIVES,
        "objective_notes": engine.OBJECTIVE_NOTES,
        "occasions": engine.OCCASIONS,
        "observations": observations.OBSERVATIONS,
        "estimated_observations": list(observations.ESTIMATED),
        "vocabulary": _VOCAB,
        "rule_vocabulary_gaps": engine.rule_vocabulary_gaps(_RULE_SET, _VOCAB),
    }


@app.get("/api/wardrobe/sample")
def get_sample_wardrobe():
    return wardrobe.load_sample_wardrobe()


@app.post("/api/analyze")
async def analyze(request: Request):
    content_type = (request.headers.get("content-type") or "").split(";")[0].strip().lower()
    if content_type not in ALLOWED_TYPES:
        raise HTTPException(415, "Please upload a JPG or PNG image.")
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "The image is too large. Please use a smaller image.")
    data = await request.body()
    if not data:
        raise HTTPException(400, "No image was supplied.")
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(413, "The image is too large. Please use a smaller image.")

    try:
        result = pose.estimate_landmarks(data)
    except pose.ImageDecodeError as exc:
        return {"valid": False, "failures": [observations.Failure("unreadable_image", str(exc))]}
    except pose.PoseUnavailable as exc:
        raise HTTPException(503, str(exc))
    finally:
        del data  # drop the reference; the photo is not kept anywhere

    failures = observations.validate_landmarks(
        result["landmarks"], result["width"], result["height"], num_poses=result["num_poses"]
    )
    if failures:
        return {"valid": False, "failures": failures}
    return {"valid": True, "failures": [], "estimate": observations.compute_observations(
        result["landmarks"], result["width"], result["height"]), "photo_status": "Photo analysed in memory and discarded."}


@app.post("/api/wardrobe/validate")
def validate_wardrobe(items: list[dict]):
    return {"problems": wardrobe.validate_wardrobe(items, _VOCAB)}


@app.post("/api/recommend")
def recommend(req: RecommendRequest):
    problems = wardrobe.validate_wardrobe(req.wardrobe, _VOCAB)
    if problems:
        return JSONResponse(status_code=422, content={"detail": "Some wardrobe items are invalid.", "problems": problems})
    estimated = None
    if req.estimated:
        estimated = {k: (v.get("value") if isinstance(v, dict) else v) for k, v in req.estimated.items()
                     if k in observations.OBSERVATIONS}
    try:
        confirmed = observations.apply_corrections(estimated, req.corrections)
        return engine.recommend(_RULE_SET, confirmed, req.objective, req.occasion, req.wardrobe, _SOURCES)
    except ValueError as exc:
        raise HTTPException(422, str(exc))


app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
