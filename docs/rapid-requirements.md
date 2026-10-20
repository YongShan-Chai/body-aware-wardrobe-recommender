# Rapid Requirements Analysis

Date: 2026-10-20. Basis: the project brief only (no existing code or data). Items marked **[A]** are my assumptions and need your confirmation; they are not decisions.

## 1. Confirmed requirements (from the brief)

| ID | Requirement |
|---|---|
| C1 | Web app; user uploads a guided frontal full-body photo. |
| C2 | System checks whether the image is suitable for analysis. |
| C3 | Existing pose-landmark solution estimates visible proportions (shoulder-to-hip, torso-to-leg, approximate visible waist position). |
| C4 | Observations are shown with a reliability/confidence indication. |
| C5 | User can confirm, correct or manually enter observations. |
| C6 | User uploads photos of existing wardrobe clothes and manually verifies attributes (category, colour, silhouette, fit, cut, neckline, sleeve, waist placement, rise, length, pattern, occasion). |
| C7 | User picks a styling objective and occasion. |
| C8 | Deterministic, transparent, rule-based engine ranks wardrobe items. No LLM in the runtime decision. |
| C9 | Each recommendation explains: observed proportion, objective, applied rule, matched attributes, expected visual effect, source/rule reference. |
| C10 | Simple 2D visual rationale (generic silhouette, highlights, arrows/position markers). |
| C11 | User can save a recommendation and give feedback. |
| C12 | Not a virtual try-on; no precise measurement, medical/health/weight assessment, 3D, size/fit prediction, or new ML training. Suitability is subjective and never guaranteed. Neutral, non-negative body language. Body photos not stored unnecessarily. |

## 2. Missing functional requirements

| ID | Gap | Why it matters |
|---|---|---|
| M1 | Consent and privacy notice before photo upload, plus explicit "photo discarded" status | Body photo is sensitive; brief says "not stored unnecessarily" but does not define the rule. |
| M2 | Rejection feedback and retry guidance when the photo fails validation | C2 has no defined user outcome. |
| M3 | Landmark confidence thresholds and what happens below them (e.g. force manual entry) | C4 undefined. |
| M4 | Observation vocabulary (discrete categories vs numeric ratios shown to the user) | Rules need categorical inputs; users may be uncomfortable with numbers. **[A]** categories only. |
| M5 | Wardrobe CRUD (add, edit, delete items) and bulk delete of all data | Needed for the user to manage data. |
| M6 | Handling items with missing attributes (excluded, partially scored, or flagged) | Scoring must be defined for incomplete data. |
| M7 | Scoring formula (weights for objective match, occasion, preference, rule strength) and tie-breaking | Determinism and traceability require a fixed formula. |
| M8 | "No suitable match" outcome and minimum-wardrobe-size behaviour | Avoids forced irrelevant recommendations. |
| M9 | Preference input (e.g. colours or garments to avoid) | Brief says preferences affect results but gives no input. |
| M10 | Saved-recommendation and feedback schema (rating, reason, free text?) and who owns them without accounts | C11 without auth needs a storage model. **[A]** local browser/file storage. |
| M11 | Rule-evidence display (source ID, evidence-strength label, limitation notice) | C9 "supporting source" needs a UI form. |
| M12 | Handling of a wardrobe photo (store the image? only attributes?) | Wardrobe photos are less sensitive but still personal. **[A]** store locally in prototype. |
| M13 | Accessibility basics (alt text on the 2D rationale, keyboard navigation) | Rationale graphic must not be the only carrier of meaning. |
| M14 | Rule-version identifier stored with each saved recommendation | Reproducibility when rules change. |

## 3. Non-functional requirements

| ID | Requirement | Measure |
|---|---|---|
| N1 | Privacy: body photo processed transiently and deleted | No body photo file remains after processing; verified by file check. |
| N2 | Determinism | Same inputs and rule version produce identical ranking and explanation. |
| N3 | Traceability | Every output item links to rule ID and source IDs. |
| N4 | Neutral language | Automated check for banned terms in templates and UI strings. |
| N5 | Evidence gating | Rules labelled CONFLICTING or INSUFFICIENT_EVIDENCE never contribute to scores. |
| N6 | Responsiveness | Photo analysis feedback in a few seconds on a laptop (target to be measured, not promised). |
| N7 | Usability | A first-time user completes the demo flow unaided (to be tested with a few people, not a claimed result). |
| N8 | Maintainability | Rules stored as data (JSON), not hard-coded. |
| N9 | Basic security | File type/size limits on uploads; no secrets in repo. |
| N10 | Browser support | Current desktop Chrome/Edge; mobile later. **[A]** |
| N11 | Ethical framing | Visible disclaimer: options only, not guaranteed, no health/weight judgement. |

## 4. Contradictions and unclear requirements

| # | Issue | Proposed handling (needs your decision) |
|---|---|---|
| U1 | "Approximate visible waist position" - the pose model has **no waist landmark** (nearest: shoulders 11/12, hips 23/24). The waist would be interpolated or user-marked. | Treat as an estimate the user must confirm; do not call it a detection. **Recommended (D4, awaiting confirmation):** the user selects the waist position; no automatic waist estimate in the prototype. |
| U2 | "Transparent rule-based engine" vs "conduct research for rules": rules are unapproved candidates, yet the prototype needs something to execute. | Run candidate rules only in a labelled prototype mode (see unresolved decisions). |
| U3 | "Observation must not determine recommendation by itself" vs rules keyed on observations. | Observation is a gate/weight inside a score that also uses objective, occasion, preference. |
| U4 | Photo "should not be stored unnecessarily" vs uploading photos at all, vs "save recommendation". | Never persist body photo; wardrobe photos separate. |
| U5 | Attribute overlap: silhouette, fit, cut and length can overlap; "fit" may imply size prediction, which is out of scope. | Define a closed attribute vocabulary; interpret "fit" as visual looseness (fitted/relaxed), not size. |
| U6 | "Save and give feedback" with no authentication. | Local-only storage in prototype. |
| U7 | "Reliability indication" - landmark visibility is not accuracy of a proportion. | Show "image/landmark quality" separately from any claim about correctness. |
| U8 | Research evidence: stripe guidance is contradictory, shoulder-hip rules have no accessed support. | Observation remains but with no enabled rule (see `research/`). |
| U9 | Title/brief says "body-aware" but the output must avoid body-value language. | Use "visible proportion observations" in UI and report. |
| U10 | Two wardrobe-input modes (photo + manual verification) vs "sample wardrobe" for tonight. | Prototype uses sample/manual items only. |

## 5. Updates after the decision review (`docs/unresolved-decisions.md`)

Recommendations awaiting your confirmation:

- **M1/U4 (privacy):** body photo decoded in memory and never written; landmarks not saved; upload spooling to disk must be checked (D10).
- **M1 (audience):** adults 18+ only, with an age and consent checkbox (D14).
- **M4 (observation vocabulary):** three categories per observation, thresholds in a config file as adjustable placeholders (D3).
- **M6/M7 (scoring):** +1 per matched preferred attribute, −1 per score-reducing attribute, equal rule weights, ties by item ID, evidence label shown (D8).
- **Attribute vocabulary:** closed lists in D12. `waist_detail` is a new attribute needed by rules R04/R05; it was not in the original list.
- **U9:** the UI says "visible proportion observations", never "body shape".
- **New requirement:** the pose step sits behind a swappable function so browser-side estimation can replace it later (D2).
