# Technical Feasibility

## Proposed stack (recommendation, not yet decided)

| Layer | Choice | Reason |
|---|---|---|
| Pose landmarks | MediaPipe Pose Landmarker (Python API), run locally behind one swappable function such as `estimate_landmarks(image_bytes)` | Existing open-source solution, no training, no paid API; 33 landmarks; Lite/Full/Heavy model variants (T01). Recommended in D2, awaiting confirmation. |
| Backend | Python + FastAPI on localhost; image decoded in memory | Quick to build; same language as MediaPipe Python; photo does not leave the machine in a local demo. |
| Rule engine | Plain Python module reading `data/*.json` | Deterministic, testable, no framework. |
| Frontend | Plain HTML/JS (or small React) + inline SVG | Fastest route to upload form and 2D rationale. |
| Storage | JSON files / browser localStorage | No accounts or DB tonight. |
| Tests | pytest | For determinism, gating and language checks. |

Alternative: run MediaPipe in the browser (Web/WASM), so the photo never leaves the device even if the app is hosted. Stronger for privacy but more JavaScript work; recommended as future work behind the same interface (D2).

## Privacy handling (D10, recommended)

- Decode the uploaded image in memory; never write the body photo to disk; do not log image data; keep only the user-confirmed categories in the session.
- **Check, do not assume:** web frameworks can spill large uploads to a temporary file. I believe FastAPI/Starlette does this above roughly 1 MB, which phone photos often exceed; this is unverified. Mitigations: downscale in the browser before upload, or read the raw request body. Test the temp folder after runs (acceptance criterion A14).
- To verify at install time (nothing installed yet): MediaPipe Python version compatibility with your Python version, and the one-time download of the `.task` model file.

## Observations (D3, D4, D6, recommended)

- Torso-leg: upper-body length (shoulder midpoint 11/12 to hip midpoint 23/24) against leg length (hip midpoint to ankle midpoint 27/28), reduced to three categories with a wide "balanced" band. Cut-offs are adjustable placeholders in a config file, not evidence.
- Shoulder-hip: shoulder width against hip width, same treatment, shown as information only until a source supports a rule.
- Waist position: user-selected (higher / mid / lower), because there is no waist landmark. An automatic estimate (for example from the optional segmentation mask) is an experiment for later.

## What the MediaPipe documentation says (T01, page read)

- 33 landmarks per pose; image-normalized coordinates, world coordinates and an optional segmentation mask.
- Shoulders 11/12, hips 23/24, knees 25/26, ankles 27/28, nose 0, heels 29/30.
- **No waist landmark exists.** A waist estimate would be derived or user-marked.
- Configurable minimum pose detection and presence confidence (defaults 0.5).
- Described as optimised for on-device, real-time fitness applications; the page states no limitations. The fetched page did not define a per-landmark visibility value; verify in the Web/Python output reference.

## Risk ranking

| Rank | Component | Risk | Mitigation |
|---|---|---|---|
| 1 (highest) | Waist and torso-to-leg proportions from 2D landmarks | No waist landmark; loose clothing, posture, camera angle/height, perspective and cropping distort ratios; landmarks sit on joints, not body outline. Reliability unknown. | Coarse categories with wide neutral band, mandatory user confirmation, waist position entered by the user (D4), show quality not accuracy, test on a handful of varied photos before building more. |
| 2 | Evidence base for rules | Most enabled rules rest on one educational or one commercial source; stripe evidence conflicts; no enabled shoulder-hip rule. | Keep status "candidate", expert/supervisor review, disclose limitations. |
| 3 | Image-validity checks | Hard to detect poor framing, occlusion, heavy outerwear reliably. | Simple checks (pose detected, key landmark visibility, full body in frame, aspect ratio); manual override path. |
| 4 | Explanation UX and neutral language | Fine line between informative and judgemental. | Template-only wording, string checks, disclaimer. |
| 5 | Attribute vocabulary and manual labelling effort | Overlapping terms; labelling burden. | Closed vocabulary; small sample wardrobe. |
| 6 | Privacy | Body photos are sensitive. | Process in memory, delete immediately, no logging of images. |

## Feasibility of each prototype step (qualitative)

| Step | Assessment |
|---|---|
| Upload + landmarks | Feasible in under an hour (standard library usage). |
| Coarse observation categories | Feasible; reliability is the unknown and should be examined on a few test images. |
| User confirm/correct | Feasible; simple form. |
| Rule matching, ranking, explanations | Feasible; mostly data work. |
| 2D SVG rationale | Feasible; static generic silhouette with highlighted band. |

## Proof-of-concept findings (2026-10-21)

Measured on one Windows laptop; descriptive only.

- MediaPipe 1.1.1 installs from a prebuilt wheel on Python 3.14.2 and runs. The install is large and was slow (several minutes). Model load plus first detection took about 6 s; later detections on small images about 0.03 s.
- Seven public-domain or Creative Commons images of mannequins, statues and a painting were run through the real pipeline. **None passed validation:** three returned no pose, three had ankles below the visibility threshold (beach ball, robes, partial view), and one group shot also failed the frame check. These are sensible rejections but are **not** a test of the positive path; no real full-body frontal photo of a person has been tried, and the categories are tested only on synthetic landmarks. Test this with a consenting person before drawing any conclusion about the approach.
- The raw-body upload path (no multipart helper) leaves no files in a redirected temp folder or the project for a 3 MB upload. Whether the multipart helper would spill to disk was not tested.
- The full browser flow (consent, photo rejection, manual entry, wardrobe add, ranking, source links, SVG rationale) ran in headless Edge with no console errors.
- The rule file and attribute vocabulary disagree in six places (listed in the README); candidate rules were not edited.

Risk ranking is unchanged: waist and torso-to-leg proportions from 2D landmarks remain the highest risk, now with the added observation that the validity checks are strict enough to reject many partly occluded photos.

## What the prototype can show

- Landmarks can be extracted from a guided photo and turned into a small number of categorical observations that a user can confirm.
- A deterministic, rule-driven pipeline can produce repeatable rankings with a traceable rule and source for each recommendation.
- Evidence gating (disabled conflicting/insufficient rules) can be enforced in code.

## What it cannot show

- That the observations are accurate measurements. It has no ground truth and no validated accuracy claim.
- That recommendations improve how people look or feel, or are "suitable". That needs user evaluation.
- That the rules are scientifically established. They are candidates, mostly from educational guidance and professional convention.
- Performance across body types, clothing, cameras and lighting without testing on a diverse, consented sample.
- Any virtual try-on or fit/size outcome (out of scope).
