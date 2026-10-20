# Candidate Styling Rules (UNAPPROVED, for supervisor/user review)

**None of these rules is approved for execution.** They are candidates. Machine-readable mirror: `data/candidate-rules.json`.

## Scope of this review

- Observations (3): `OBS_SHOULDER_HIP` (visible shoulder-to-hip width relation), `OBS_TORSO_LEG` (visible upper-body to leg balance), `OBS_WAIST_POS` (visible approximate waist position). All user-confirmable; none is a body measurement.
- Objectives (2): `OBJ_ELONGATE` ("may create a more elongated overall line"), `OBJ_BALANCE` ("may support visual balance between upper and lower body").
- Evidence labels: MULTIPLE_SOURCES, SINGLE_SOURCE, PROFESSIONAL_CONVENTION, CONFLICTING, INSUFFICIENT_EVIDENCE. CONFLICTING and INSUFFICIENT_EVIDENCE rules are **disabled**.
- Scoring stance: an observation alone never selects a garment. Final score also uses objective, occasion, preference and wardrobe availability (see `docs/mvp-scope.md`).

## Summary

| Rule | Observation | Objective | Evidence strength | Status |
|---|---|---|---|---|
| R01 | any | OBJ_ELONGATE | CONFLICTING | Disabled |
| R02 | any | OBJ_BALANCE | CONFLICTING | Disabled |
| R03 | any | OBJ_ELONGATE | SINGLE_SOURCE | Candidate, deferred (needs outfit pairing) |
| R04 | OBS_WAIST_POS (higher) | OBJ_ELONGATE | SINGLE_SOURCE | Candidate |
| R05 | OBS_WAIST_POS (lower) | OBJ_BALANCE | SINGLE_SOURCE | Candidate |
| R06 | OBS_TORSO_LEG (upper longer) | OBJ_BALANCE | PROFESSIONAL_CONVENTION | Candidate |
| R07 | OBS_TORSO_LEG (legs longer) | OBJ_BALANCE | PROFESSIONAL_CONVENTION | Candidate |
| R08 | none required | OBJ_BALANCE | PROFESSIONAL_CONVENTION | Candidate |
| R09 | OBS_SHOULDER_HIP (shoulders broader) | OBJ_BALANCE | INSUFFICIENT_EVIDENCE | Disabled |
| R10 | OBS_SHOULDER_HIP (hips broader) | OBJ_BALANCE | INSUFFICIENT_EVIDENCE | Disabled |

**Key finding:** the one shoulder-to-hip observation has no enabled rule, because no source I actually opened supports it. It can still be displayed and confirmed, but it cannot drive a recommendation until a source is found. See `research/research-limitations.md`.

## Rule details

### R01 - Vertical lines/stripes and elongation (DISABLED, CONFLICTING)
- **Observation:** none specific. **Objective:** OBJ_ELONGATE. **Category:** top, bottom, dress, outerwear.
- **Preferred attributes:** pattern = vertical_stripe. **Score-reducing:** pattern = horizontal_stripe.
- **Expected visual effect:** may create a more elongated line.
- **Template:** "Vertical lines may support the selected objective of a more elongated line."
- **Sources:** S05, S06 (support); S01, S02 (conflict: horizontal stripes looked taller/thinner). **Evidence type:** educational guidance vs peer-reviewed perception research.
- **Conflicting guidance:** S01 reports horizontal-striped shapes look taller; S02 reports horizontal stripes look thinner; S05/S06 say the opposite. S04 shows large individual variation.
- **Exceptions:** effect depends on figure, stripe width and contrast (S04).
- **Status:** disabled until the conflict is resolved or the rule is reframed.

### R02 - Horizontal stripes and apparent width (DISABLED, CONFLICTING)
- **Objective:** OBJ_BALANCE. **Preferred:** none. **Reduces score:** pattern = horizontal_stripe (the commonly repeated guidance).
- **Sources:** S05, S06, S03 (support "wider"); S01, S02, S04 (contradict).
- **Conflicting guidance:** sources are split; direction of effect is not established.
- **Additional constraint:** the effect concerns perceived body size, which this project should not present as a goal. Even if evidence firms up, user-facing wording needs ethical review.
- **Status:** disabled.

### R03 - Unbroken tonal outfit line (CANDIDATE, DEFERRED)
- **Observation:** none. **Objective:** OBJ_ELONGATE. **Category:** outfit pair (top + bottom).
- **Preferred:** top and bottom of similar colour value. **Reduces score:** strongly contrasting top/bottom.
- **Effect:** may create a more continuous vertical line.
- **Template:** "A top and bottom in similar tones may create an uninterrupted line, which may support the selected objective."
- **Sources:** S06. **Evidence type:** educational guidance. **Strength:** SINGLE_SOURCE.
- **Conflicting guidance:** none found, but S01/S02/S04 show line-illusion effects are individually variable.
- **Exceptions:** personal colour preference; occasion dress codes.
- **Status:** candidate, deferred because the MVP ranks single garments, not pairs.

### R04 - Waist appears higher on the torso, elongation (CANDIDATE)
- **Observation:** OBS_WAIST_POS = higher. **Objective:** OBJ_ELONGATE. **Category:** top, dress.
- **Preferred:** neckline = v_neck; longer top/torso line; waist_placement = none or defined only with a narrow element. **Reduces score:** wide contrasting belt/waist band.
- **Effect:** may create a longer-looking torso line.
- **Template:** "Because your waist appears higher on your torso, a V-neckline and longer unbroken line may support your objective of a more elongated line."
- **Sources:** S06 (terms "short waist": V-necklines, long torso lines, narrow/no belt). **Strength:** SINGLE_SOURCE. **Type:** educational guidance.
- **Caveat:** mapping S06's "short waist" to `OBS_WAIST_POS = higher` is my interpretation; confirm against the source text.
- **Exceptions:** individual preference; guide itself says results vary.

### R05 - Waist appears lower on the torso, balance (CANDIDATE)
- **Observation:** OBS_WAIST_POS = lower. **Objective:** OBJ_BALANCE. **Category:** top, dress, bottom.
- **Preferred:** waist_placement = high; wide belt or yoke detail; rise = high. **Reduces score:** waist_placement = low.
- **Effect:** may reduce visual emphasis on torso length and may support balance between upper and lower body.
- **Template:** "A higher waistline or wider waist detail may support visual balance given your confirmed waist position."
- **Sources:** S06 ("long waist": wide belts, raised waistlines, shoulder yokes). **Strength:** SINGLE_SOURCE. **Type:** educational guidance.
- **Same terminology caveat as R04.**

### R06 - Longer upper half, shorter garment lengths (CANDIDATE)
- **Observation:** OBS_TORSO_LEG = upper_longer. **Objective:** OBJ_BALANCE. **Category:** top, outerwear, dress/skirt.
- **Preferred:** length = short/hip (tops, jackets), above_knee/knee (skirts), sleeve ≤ three_quarter. **Reduces score:** very long tops/jackets.
- **Effect:** may create a visual balance between upper body and leg line.
- **Template:** "With a longer upper section, shorter lengths may support visual balance."
- **Sources:** S07. **Strength:** PROFESSIONAL_CONVENTION. **Type:** professional convention (commercial blog).
- **Conflicting guidance:** none found; also none corroborating. **Exceptions:** heel height, garment volume (S07).

### R07 - Proportionally longer legs, longer garment lengths (CANDIDATE)
- **Observation:** OBS_TORSO_LEG = legs_longer. **Objective:** OBJ_BALANCE. **Category:** top, outerwear, dress/skirt.
- **Preferred:** longer tops/jackets, below_knee/midi/ankle lengths. **Reduces score:** very cropped garments.
- **Template:** "With proportionally longer legs, longer lengths may support visual balance."
- **Sources:** S07. **Strength:** PROFESSIONAL_CONVENTION. **Type:** professional convention. **Exceptions:** as R06.

### R08 - Horizontal edges placed away from the widest points (CANDIDATE)
- **Observation:** none required (garment-attribute rule). **Objective:** OBJ_BALANCE. **Category:** top, skirt/dress, sleeves.
- **Preferred:** skirt/dress hem just above/below knee or below calf; sleeve = three_quarter. **Reduces score:** hem/edge coinciding with user-indicated widest point (needs extra user input; deferred).
- **Effect:** may reduce visual emphasis on the area where a horizontal edge lands.
- **Template:** "A hem that ends at a narrower point of the leg may support the selected objective."
- **Sources:** S07 (hems, sleeve edges, waistbands draw the eye), S06 (horizontal line shortens figure). **Strength:** PROFESSIONAL_CONVENTION. **Type:** professional convention + educational guidance; the two sources describe different effects (S06: shortens; S07: broadens area).
- **Note:** explanation field "observed proportion" will read "not used by this rule".

### R09 - Shoulders appear broader than hips (DISABLED, INSUFFICIENT_EVIDENCE)
- **Observation:** OBS_SHOULDER_HIP = shoulders_broader. **Objective:** OBJ_BALANCE.
- **Preferred/reduces:** not defined; no accessed source gives garment-level guidance. S08 only states that shape guides silhouette and horizontal/vertical line placement.
- **Sources:** S08 (general only). **Status:** disabled; find a textbook or peer-reviewed source first.

### R10 - Hips appear broader than shoulders (DISABLED, INSUFFICIENT_EVIDENCE)
- Same position as R09 with `OBS_SHOULDER_HIP = hips_broader`. Disabled.

## Wording rules for all explanation templates

Use: may create, may emphasise, may reduce visual emphasis, may support the selected objective. Avoid: fix, hide, correct, ideal, flatter-as-guarantee, flaw, problem area, slim/fat framing.
