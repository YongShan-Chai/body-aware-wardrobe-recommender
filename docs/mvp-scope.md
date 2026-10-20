# MVP Scope

## Recommended smallest vertical prototype (tonight)

```
image upload
→ basic image + landmark validation
→ pose landmarks (MediaPipe)
→ ≤3 normalized proportion observations (categorical)
→ user confirmation / correction
→ sample or manually entered wardrobe items (JSON)
→ one styling objective selected
→ deterministic rule matching (candidate rules, labelled prototype mode)
→ ranked recommendations
→ evidence-linked explanation
→ simple 2D SVG visual rationale
```

Defaults recommended in `docs/unresolved-decisions.md` (awaiting your confirmation): one objective (`OBJ_BALANCE`, which has the most enabled candidate rules, D5); candidate rules run in a labelled "prototype, unreviewed" mode (D1); waist position selected by the user (D4); shoulder-to-hip shown as information only (D6); observation thresholds in a config file and treated as adjustable placeholders (D3); occasion as a simple filter only if time allows; ~10-15 sample garments using the closed attribute vocabulary in D12.

## Feature classification

| Feature | Class | Note |
|---|---|---|
| Photo upload + file type/size check | Must Have | |
| Image suitability checks (pose found, key landmarks visible, full body in frame) | Must Have | Simple thresholds, not quality guarantees. |
| Pose landmark extraction | Must Have | Existing solution only. |
| Up to 3 categorical proportion observations with confidence indication | Must Have | Torso-leg derived from landmarks; waist position **user-selected** (no waist landmark, D4); shoulder-hip derived but **information only** (no enabled rule, D6). |
| User confirm / correct / manual entry of observations | Must Have | Core of the human-in-the-loop design. |
| Sample wardrobe items (JSON) | Must Have | |
| Manual add of wardrobe item (form) | Must Have if time allows, else Later | |
| One styling objective | Must Have | |
| Deterministic rule engine with scoring and ranking | Must Have | |
| Evidence-linked explanation (6 fields) | Must Have | |
| Simple 2D SVG rationale | Must Have | Generic silhouette + highlighted region. |
| Neutral-language check and disclaimer | Must Have | |
| Body photo discarded after analysis | Must Have | |
| Second objective | Later | |
| Occasion filtering | Later (tonight only if trivial) | |
| Preferences input (avoid colours/items) | Later | |
| Wardrobe photo upload + attribute verification UI | Later | Manual labelling acceptable for FYP, not tonight. |
| Save recommendation | Later | Local JSON/localStorage when built. |
| Feedback capture | Later | Keep in FYP proposal. |
| Outfit-pair rules (R03) | Later | Needs pairing logic. |
| Rule-evidence expert review workflow | Later | |
| Usability testing with participants | Later | FYP evaluation. |
| Mobile-friendly UI polish | Later | |
| Authentication, accounts | Out of Scope | |
| Payments, social features, admin dashboard | Out of Scope | |
| Virtual try-on, 3D body/garments/avatars | Out of Scope | |
| Precise body measurements, size/fit prediction | Out of Scope | |
| Health, weight or medical assessment | Out of Scope | |
| Training a new ML model | Out of Scope | |
| LLM making runtime recommendations | Out of Scope | |
| Automatic garment attribute recognition | Out of Scope (may be a future extension) | |

## Scoring sketch (proposal, to be confirmed)

Score = sum over enabled rules matching (objective, applicable observation value if any, garment category) of rule weight × attribute match, minus score-reducing matches; then adjust for occasion match and preferences. Ties broken by item ID. Rule weight by evidence label is an open decision (see `unresolved-decisions.md`).
