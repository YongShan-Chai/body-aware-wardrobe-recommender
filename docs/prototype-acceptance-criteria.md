# Prototype Acceptance Criteria

Pass/fail checks for tonight's vertical slice. Where a number is shown it is a proposed test parameter, not a performance claim.

## Functional

| ID | Criterion | How tested |
|---|---|---|
| A1 | Accepts JPG/PNG up to a defined size; rejects other types/oversize with a clear message. | Upload valid and invalid files. |
| A2 | Rejects an image (with retry guidance) when no pose is detected, or when shoulders, hips and ankles fall below a set visibility threshold, or the full body is not in frame. | Test set: ≥1 valid, ≥1 cropped, ≥1 no-person, ≥1 occluded image. |
| A3 | On a valid image, outputs landmark-derived categories for torso-leg and shoulder-hip with a quality/confidence indication, labelled as estimates; waist position is selected by the user and labelled as user-entered (D4). Shoulder-hip is labelled "not used in recommendations yet" (D6). | Manual run + unit test on output shape. |
| A4 | User can change any observation or enter all manually and the engine uses the confirmed values only. | Change values; compare engine input. |
| A5 | Sample wardrobe loads (≥10 items) with the closed attribute vocabulary; invalid attribute values are rejected. | Schema validation test. |
| A6 | User selects one objective; engine returns a ranked list. | End-to-end run. |
| A7 | **Determinism:** identical inputs and rule version give identical ranking and explanation text across 10 repeated runs. | Automated test. |
| A8 | **Evidence gating:** rules with CONFLICTING or INSUFFICIENT_EVIDENCE never contribute to a score. | Unit test with those rules present. |
| A9 | The observation alone never selects an item: removing objective or wardrobe match yields no recommendation for that rule. | Unit test. |
| A10 | Every recommendation shows: observed proportion (or "not used by this rule"), objective, rule ID, matched attributes, expected visual effect, source ID(s) with evidence label. | Check output schema for all six fields. |
| A11 | Recommendation shows an unapproved/prototype-rules notice while rules are unapproved. | UI check. |
| A12 | 2D SVG rationale renders for each recommendation, highlighting the region related to the applied rule, with a text alternative. | Visual check. |
| A13 | An item with no applicable rule match is not ranked above items with matches; "no suitable match" shown when none score above zero. | Unit test. |

## Privacy and language

| ID | Criterion | How tested |
|---|---|---|
| A14 | After a request, no body photo file remains on disk and none is written to logs. This includes framework temporary files for large uploads (D10). | Upload a photo larger than 1 MB and a small one; inspect the project folder, the system temp folder and logs afterwards, including after a failed request. |
| A15 | UI strings and explanation templates contain none of the banned terms (fix, hide, flaw, correct your body, ideal body, guaranteed, problem area, slim/fat framing). | Automated string scan of templates and UI text. |
| A16 | Disclaimer visible on results: options may support the objective, not guaranteed, not a measurement, no health or weight assessment. | UI check. |
| A17 | Upload is blocked until the user confirms they are 18 or over and has seen the privacy notice (D14). | UI check. |
| A18 | Results show the rule-set status ("prototype, unreviewed") and each rule's evidence label (D1, D8). | UI check. |

## Feasibility observations to record (not pass/fail)

- For a small set of varied photos (target ≥10), record how often landmarks pass validation and how often the user had to correct the observations. Report the numbers descriptively; no accuracy claim.
- Record time per step on a laptop.

## Not claimed by this prototype

- Accuracy of proportion observations, or any body measurement.
- That recommendations are suitable, flattering or effective.
- Scientific validation of the rules.
- Performance across body types, clothing, cameras or populations.
- Virtual try-on, fit or size prediction, or health/weight assessment.
