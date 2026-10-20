# Proportion-guided wardrobe recommender (feasibility prototype)

## Purpose

A risk-first proof of concept for a final-year project: can a transparent, rule-based system suggest items from a user's existing wardrobe, guided by a few coarse, user-confirmed proportion observations from one photo?

It is **not** a virtual try-on, does not measure the body, does not predict size or fit, does not give health or weight advice, and does not train or use any machine-learning model for the recommendation. Styling suitability is subjective and never guaranteed.

**Status: prototype. The rules are provisional candidates from a small evidence review (see `research/`). None has been reviewed or approved.** The UI says so on every results page.

## Workflow supported

1. Confirm 18+ and read the privacy notice.
2. (Optional) upload one frontal full-body JPG/PNG. The browser downsizes it, the local server decodes it in memory, finds pose landmarks (MediaPipe), runs validity checks, and returns two estimated categories (upper-body to leg balance, shoulder to hip width relation) plus a landmark-quality label. Or skip the photo.
3. Confirm or change each observation. Waist position is always selected by you (the pose model has no waist landmark).
4. Review, add, edit or delete wardrobe items (sample items are provided).
5. Choose one objective and one occasion.
6. A deterministic engine scores and ranks items. Each result shows the observation, objective, matched attributes, rule ID, expected visual effect, source IDs, evidence label and a limitation statement, a simple 2D silhouette rationale, and a "Why this score?" breakdown.

## Technology stack

Python 3.14, FastAPI + Uvicorn (local server), MediaPipe Pose Landmarker (Lite model), OpenCV (image decoding), plain HTML/CSS/JavaScript with inline SVG, pytest. Rules, vocabulary, thresholds and sample data are JSON files.

## Installation

Windows PowerShell, from the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
mkdir models
curl.exe -L -o models\pose_landmarker_lite.task https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task
```

The MediaPipe install is large and was slow on the test machine (several minutes). The model file (about 5.5 MB) is a one-time download from Google's MediaPipe model storage; the app does not download anything at run time.

## Running

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Keep the host as `127.0.0.1`; the app has no authentication and is for local use only.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Last run: 51 passed. They cover proportion calculations (including pixel-aspect handling), invalid or missing landmarks, user correction, deterministic evaluation, score arithmetic, disabled-rule exclusion (including rules wrongly flagged enabled), explanation fields, wardrobe validation, banned-wording scan, API behaviour, upload limits, and a check that a 3 MB upload leaves no files in the (redirected) temp folder or the project. One test runs the real pose model on a blank image (skipped if the model file is absent).

## Sample-data disclosure

`data/sample-wardrobe.json` contains 15 invented garments. They are not photographs, real products or evidence. The UI labels them "SAMPLE DATA". Test images used during development were public-domain or Creative Commons images of mannequins, statues and a painting; none is stored in the project.

## Implemented

- Photo validity checks: type and size, no pose, multiple people, low landmark visibility, out of frame, body too small, not facing the camera.
- Landmark extraction (MediaPipe) behind one swappable function, `app.pose.estimate_landmarks`.
- Two categorical estimates with near-boundary flag and landmark-quality label; user confirmation or correction of all three observations, with provenance tracked.
- Closed attribute vocabulary, validated wardrobe items, add/edit/delete in the page.
- Rule engine: evidence gate (CONFLICTING, INSUFFICIENT_EVIDENCE and unknown labels blocked even if flagged enabled), +1/-1 scoring with equal weights, ties by item id, occasion filter, score breakdown, "rules not applied" list.
- Both objectives are selectable; `OBJ_ELONGATE` has only one enabled rule and is labelled as limited.
- SVG rationale with text alternative; sources linked by ID.

## Not implemented

- Saving recommendations and feedback; user preferences.
- Wardrobe photo upload and automatic attribute recognition.
- Outfit-pair rules (R03), and any rule for shoulder-to-hip width (no supporting source was read).
- Wardrobe changes are kept in the page only and are lost on reload.
- Authentication, dashboard, payments, social features, 3D, try-on (out of scope).
- Expert review of the rules; user testing.

## Known limitations (please read)

- **The positive path has not been tried on a real person's photo.** Development used seven mannequin, statue and painting images (CC0/CC BY-SA/public domain). All seven were rejected by validation for sensible reasons (no pose found, ankles not visible, out of frame). So there is no evidence yet about how often real guided photos pass or how the categories behave. The category calculation is tested only on synthetic landmarks.
- **Thresholds are placeholders** (`config/observation-thresholds.json`), not derived from evidence. Ratios use joint positions, not the body outline, and are affected by clothing, posture and camera angle. Landmark quality is not accuracy.
- **The rule file and the attribute vocabulary do not fully agree** (candidate rules were not edited). The app lists these gaps at `/api/config` (`rule_vocabulary_gaps`). Effects: R04's `wide_contrast_belt` penalty and R08's `mid_calf` preference can never match; R06/R07 cover tops, outerwear and dresses but not bottoms, so skirts never receive length rules from them; R03 is deferred. Resolve when the rules are reviewed.
- **Evidence is thin.** Enabled rules rest on one extension guide (R04, R05) or one commercial blog (R06-R08). Peer-reviewed stripe studies conflict, so R01/R02 are disabled. See `research/research-limitations.md`.
- The first photo analysis takes about 6 seconds (model load); later ones were about 0.03 s on the test machine for small images.
- Tested only in Edge/Chrome (headless) on Windows. The UI has no mobile polish.
- The MediaPipe library prints several informational/warning lines to the console on start.

## Privacy limitations

- The photo is resized in your browser, sent only to the local server on `127.0.0.1`, decoded in memory and not written by the application. The server reads the raw request body instead of using a file-upload helper, and a test confirms a 3 MB upload creates no files in a redirected temp folder or the project. I did not verify whether the upload helper would spill to disk.
- The app does not log image data. Python and the operating system may still hold the image in memory, swap or crash dumps for a short time; this is not securely wiped.
- Only confirmed categorical observations are used. Landmarks are not saved. Wardrobe entries are not saved by the server.
- If the app is ever hosted rather than run locally, photos would travel to that server. Browser-side pose estimation would then be needed.
- Upload photos only of yourself, or of someone who has given consent. The page asks for 18+ confirmation but cannot verify it.
- Development-time test images were downloaded to a temporary scratch folder outside the project.

## Repository layout

`app/` backend modules (`pose`, `observations`, `wardrobe`, `engine`, `main`) · `static/` page · `data/` rules, vocabulary, sources, sample wardrobe · `config/` thresholds · `research/` and `docs/` analysis · `tests/`.
