# Decision Review

Reviewed 2026-10-20 against these goals: open-source libraries, runs locally, no paid API, no model training, keeps explainability, minimal body-photo storage, replaceable later.

**Status (2026-10-21): the recommendations below were adopted as defaults to build the feasibility prototype**, on your instruction to proceed from the approved documents. They are not individually confirmed; change any of them and the code is built to allow it (rules, thresholds and vocabulary are data files; pose estimation is one function). Differences in what was built: occasion filter and wardrobe add/edit were implemented because the prototype workflow required them; both objectives are selectable (D5) with `OBJ_ELONGATE` labelled as limited; saving and feedback (D11) were not built. "Fastest safe" is the quickest option that does not break a stated constraint. "Recommended for FYP" is what I would defend in the report.

## Summary

| # | Decision | Fastest safe | Recommended for FYP | Same? | Changes title? | Changes description? |
|---|---|---|---|---|---|---|
| D1 | Status of candidate rules | Run in labelled prototype mode | Same, then a reviewed v1 rule set | Yes | No | No (already says "candidate") |
| D2 | Where pose estimation runs | Local server (FastAPI on your laptop), in memory | Same, behind a swappable interface; browser-side later | Yes | No | Small ("processed locally") |
| D3 | Observation form and thresholds | 3 categories, fixed placeholder band in a config file | Same, plus a sensitivity check | Yes | No | No |
| D4 | Missing waist landmark | User selects waist position | Same; automatic estimate as an experiment | Yes | No | **Yes** |
| D5 | Which objectives | Build one (balance) | Two (balance, elongate) | No | No | No |
| D6 | Shoulder-hip has no rule | Show as information only | Same until a source is found | Yes | No | No |
| D7 | Stripe conflict | Keep rules disabled | Same; report the conflict as a finding | Yes | No | No |
| D8 | Evidence weighting | Equal weights, show label | Same | Yes | No | No |
| D9 | Rule review | Supervisor | Supervisor, then a qualified stylist | No | No | No (but you cannot say "reviewed" yet) |
| D10 | Photo data policy | Decode in memory, never write, keep only confirmed categories | Same, plus client-side downscale | Yes | No | Small |
| D11 | Save and feedback | Skip | Browser localStorage or local JSON | No | No | No |
| D12 | Attribute vocabulary | Closed lists, minimum set | Same, extended | Yes | No | No |
| D13 | Rule with no observation (R08) | Show "not used by this rule" | Same | Yes | No | No |
| D14 | Target users | Adults 18+, neutral wording | Same, stated in the proposal | Yes | No | Optional ("adult users") |

Title: no decision forces a change. Keep it free of the words "body shape", "evidence-based" and "accurate".

---

## D1. Can unreviewed candidate rules run in the prototype?

**In plain words:** The research files hold candidate rules, and your brief says they must not become approved rules. But a demo needs something to run.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Run the enabled candidates, labelled "prototype, unreviewed" | Fastest; keeps one source of truth with source IDs; demonstrates traceability | Rules not yet reviewed; risk of looking authoritative if the label is missed |
| (b) Write separate placeholder demo rules | Clean separation | Duplicate work; breaks the link between demo and research |
| (c) Wait for review | Most cautious | Blocks tonight |

**Fastest safe:** (a). **Recommended for FYP:** (a) now; later add a `review_status` per rule (candidate, reviewed, approved) that only changes after supervisor or expert sign-off, and have the engine show that status on every explanation.
**Notes:** The `enabled` flag in `data/candidate-rules.json` means "not blocked by the evidence gate". It does not mean approved; top-level `approval_status` stays UNAPPROVED. Do not edit rule content to make the demo look better.
**Title/description:** No change. The description already says "candidate styling rules". Do not claim the rules are validated or reviewed.

## D2. Where does pose estimation run?

**In plain words:** The photo has to be analysed somewhere. The question is whether that is a small program on your own laptop or inside the user's browser.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Local Python server (FastAPI plus MediaPipe), image decoded in memory | Quickest; Python only; no cloud; photo never leaves the machine in a local demo | Needs a Python setup; if later hosted, the photo would reach a server |
| (b) MediaPipe in the browser (JavaScript/WASM) | Photo never uploaded, even when hosted; strongest privacy story | More JavaScript work; harder to test; slower to build tonight |
| (c) Cloud pose API | Easy | Paid or external, violates your constraints |

**Fastest safe:** (a). **Recommended for FYP:** (a) now, with the pose step hidden behind one function (for example `estimate_landmarks(image_bytes) -> landmarks`) so (b) can replace it later without touching the rule engine. State (b) as future work.
**Things to verify when you install (not done now):** the MediaPipe Python version works with your Python version, and the `.task` model file is a one-time download.
**Title/description:** No title change. Description can say "processed locally".

## D3. How are observations represented, and where do the thresholds come from?

**In plain words:** The landmarks give coordinates. The rules need words like "upper section longer". Something has to turn numbers into those words, and nobody has published the cut-offs.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Three categories each, with a wide "balanced" middle band, thresholds in a config file | Matches how the rules are written; easy to explain; easy to tweak | Cut-offs are my placeholder, not evidence |
| (b) Show raw ratios | Transparent | Invites a "measurement" reading and body comparison; harder for users |
| (c) Ask the user only | Safest | Loses the technical contribution of the landmarks |

**Fastest safe:** (a), with starting values chosen as an arbitrary wide band and recorded as "heuristic, adjustable". Inputs: shoulder width vs hip width (landmarks 11/12 and 23/24), upper-body length (shoulder midpoint to hip midpoint) vs leg length (hip midpoint to ankle midpoint). These are distances between joint landmarks, not the outline of the body, so they are only rough indicators.
**Recommended for FYP:** (a) plus a small sensitivity check: show how often categories change when thresholds move, and how often users override. Report this as a limitation, not as accuracy.
**Title/description:** No change. Keep the words "coarse" and "user-confirmed". Do not say "body shape classification".

## D4. There is no waist landmark. What do we do?

**In plain words:** MediaPipe finds shoulders and hips but not the waist. Any waist figure would be a guess.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Guess it from shoulders and hips | Fully automatic | Not a real detection; easily wrong; hard to defend |
| (b) User selects "higher / mid / lower" (possibly by clicking on a generic silhouette) | Honest and fast; fits "user confirms"; no accuracy claim | Less automatic |
| (c) Drop the waist observation | Simplest | Loses rules R04/R05 and the waist-related objective content |
| (d) Estimate from MediaPipe's optional segmentation mask | Closer to the visible body outline | New, unproven, extra build time and risk |

**Fastest safe:** (b). **Recommended for FYP:** (b) for the prototype, with (d) described as an optional experiment once the basics work. Treat waist position as user-entered, so rule explanations say "your confirmed waist position".
**Title/description:** **Description changes.** Replace "approximate visible waist position estimated by the system" with "waist position indicated by the user". The title is unaffected.

## D5. Which two styling objectives, and how many tonight?

**In plain words:** The user picks what they want the outfit to do. Each objective needs enough enabled rules to produce results.

Current enabled rules: balance has R05–R08 (four); elongate has only R04 (R03 is deferred, R01 is disabled).

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) One objective tonight (balance) | Enough rules to demo; fastest | Less variety |
| (b) Both tonight | Shows the choice | Elongate has one rule; results will be thin |
| (c) Rename or replace | Flexibility | Extra decisions tonight |

**Fastest safe:** (a). **Recommended for FYP:** two objectives (balance, elongate) once more rules are reviewed. UI wording: "Support visual balance" and "Create a more elongated line".
**Title/description:** No change.

## D6. The shoulder-to-hip observation has no enabled rule.

**In plain words:** No source I actually read gives garment advice for it, so R09/R10 are disabled.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Show it as information only ("not used in recommendations yet") | Honest; keeps landmark work; can be activated later | May confuse users |
| (b) Remove it from the UI | Simpler screen | Loses a demonstration of the landmark pipeline |
| (c) Find a source now | Would enable rules | Not realistic tonight |

**Fastest safe:** (a) (or (b) if the screen gets crowded). **Recommended for FYP:** (a) until a textbook or peer-reviewed source is read; candidates to look for are fashion-design textbooks (for example Wolfe, *Fashion!*, or Pepin, *Fundamentals of Apparel Design*, both seen only as references, not opened).
**Title/description:** No change.

## D7. Stripe guidance conflicts. What do we do with it?

**In plain words:** Extension guides say vertical stripes add height and horizontal ones widen. Perception experiments (S01, S02, S04) point the other way or show it varies by person, and one study (S03) supports the traditional view.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Keep R01/R02 disabled | Honest; trivial | Loses a popular topic |
| (b) Treat pattern direction as a user preference only, no body claim | Still useful | Not an evidence-based rule |
| (c) Search for more evidence | Possible long term | Not tonight |

**Fastest safe:** (a). **Recommended for FYP:** (a), and present the conflict itself as a finding in the report. It shows that you tested the "rule" rather than repeating it.
**Title/description:** No change.

## D8. Should evidence strength change the score?

**In plain words:** A rule backed by one educational guide and a rule backed by a stylist blog could count the same or differently.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Equal weights; show the evidence label next to each result | Simple; avoids false precision | Weak and strong rules count the same |
| (b) Weight by label | Looks principled | Weights would be invented and hard to defend |

**Fastest safe:** (a). **Recommended for FYP:** (a). Proposed scoring: +1 per matched preferred attribute, −1 per score-reducing attribute, ties broken by item ID.
**Title/description:** No change.

## D9. Who reviews the rules?

**In plain words:** The rules came from a short search. Someone with expertise should check them before you rely on them.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Supervisor | Quick; fits FYP | Not a styling expert |
| (b) Qualified stylist | Domain expertise | Takes time; may need ethics approval if it counts as research with people |
| (c) Both | Strongest | Slowest |

**Fastest safe:** none needed tonight. **Recommended for FYP:** (a) first, then (b) for the final rule set.
**Title/description:** No change, but do not say "reviewed" or "validated" until it happens.

## D10. Photo data policy

**In plain words:** What may be kept, and for how long.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Decode in memory, never write the body photo, keep only the confirmed categories in the session | Minimal storage; easy to verify | No image kept for debugging |
| (b) Keep landmarks | Helps debugging | Landmarks are body-derived data |
| (c) Keep the photo temporarily | Simplest | Violates your constraint |

**Fastest safe and recommended:** (a).
**Practical trap:** web frameworks can write large uploads to a temporary file on disk. Phone photos often exceed the in-memory limit. I believe FastAPI/Starlette uploads spill to disk above about 1 MB, but I have not checked this, so verify it when you build. Mitigations: downscale the image in the browser before upload (also speeds analysis), or read the raw request body instead of using the file-upload helper; then test the temp folder (acceptance criterion A14).
Wardrobe photos are a later feature and would stay local.
**Title/description:** No title change. Description may say "processed locally and not retained".

## D11. Saving recommendations and feedback without accounts

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Skip tonight | Fastest | Steps 11–12 not shown |
| (b) Browser localStorage | No server, no accounts | Per browser; lost if cleared |
| (c) Local JSON or SQLite file | Survives restarts | More code |

**Fastest safe:** (a). **Recommended for FYP:** (b) first, (c) if needed. Store the rule-set version with every saved result.
**Title/description:** No change.

## D12. Attribute vocabulary

**In plain words:** The brief lists attributes such as silhouette, fit and cut that overlap. The engine needs fixed values.

Proposed minimum for tonight (only what enabled rules use, plus occasion):

| Attribute | Values |
|---|---|
| category | top, bottom, dress, outerwear |
| length (tops, outerwear) | cropped, hip, long |
| length (bottoms, dresses) | above_knee, knee, below_knee, midi, ankle |
| sleeve | sleeveless, short, three_quarter, long |
| neckline | v_neck, crew, scoop, square, boat, collared, other |
| waist_placement | high, mid, low, none |
| rise (bottoms) | high, mid, low |
| waist_detail | none, narrow_belt, wide_belt, yoke |
| pattern | solid, vertical_stripe, horizontal_stripe, other |
| occasion | casual, work, formal, social |

Optional descriptive only (no enabled rule uses them yet): silhouette (fitted, straight, a_line, relaxed), colour_value (light, mid, dark), colour name. "Fit" is read as visual looseness only, never size. "Cut" is merged into silhouette for the MVP.
**Two things to fix:** (1) `waist_detail` is used by rules R04/R05 but is not in your original attribute list. (2) The rule file uses length words that differ slightly from this list (for example `short`, `mid_calf`). Harmonise them when the rules are reviewed (D1/D9); I did not edit the candidate rules now.
**Fastest safe and recommended:** the closed lists above.
**Title/description:** No change.

## D13. Rule with no observation (R08)

**In plain words:** R08 depends only on garment attributes and the objective. The explanation has a field for "observed proportion".

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Show "not used by this rule" | Honest; keeps the rule | One field looks empty |
| (b) Drop the rule | Uniform output | Loses a rule |
| (c) Tie it to an observation | Uniform output | Not supported by the source |

**Fastest safe and recommended:** (a).
**Title/description:** No change.

## D14. Who is the target user?

**In plain words:** The sources mostly address women's dressing, and photos of minors raise extra concerns.

| Option | Advantages | Disadvantages |
|---|---|---|
| (a) Adults 18+, gender-neutral wording, state the source limitation | Safe; simple | Narrower audience |
| (b) Unspecified | No work | Ethical gap |

**Fastest safe and recommended:** (a), with an "I am 18 or over" checkbox and a consent notice.
**Title/description:** No title change. You may add "adult users" to the description.

---

## Revised project description (about 170 words)

This project investigates whether a transparent, rule-based system can help people choose among clothes they already own. The user uploads a guided frontal photograph that is processed locally and then discarded. An existing pose-landmark library derives a few coarse, visible proportion observations, and the user indicates their waist position. The user reviews, corrects or replaces every observation, and none is presented as a measurement. The user then records wardrobe items with verified attributes and selects a styling objective. A deterministic engine, with no machine-learning model or language model deciding the outcome, ranks the items using candidate styling rules drawn from published guidance. Each recommendation states the observation, objective, rule, matched attributes, expected visual effect and source, and shows the strength of the evidence behind it. A simple two-dimensional diagram illustrates the rationale. The system does not perform virtual try-on, body measurement, size prediction or health assessment, and suitability is treated as subjective. The evaluation will examine feasibility, traceability and user understanding.

## New items found during this review

- N1: Upload spooling to disk may break the "no body photo stored" rule (see D10).
- N2: MediaPipe version and model-file compatibility with your Python setup is unchecked.
- N3: Enabled rules cover only OBJ_BALANCE well; OBJ_ELONGATE has one enabled rule (see D5).

## Next step

Confirm or change D1–D4 (they shape the first hour). The rest can follow the recommendations unless you object.
