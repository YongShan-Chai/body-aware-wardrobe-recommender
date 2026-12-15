# Review instructions for this repository

These instructions tell GitHub Copilot (chat and code review) what to check in this project.
Project: a local FastAPI prototype that recommends items from a user's own wardrobe using
rule-based scoring and user-confirmed proportion observations from one photo.

## Repository hygiene
- Flag any change that adds generated or personal files: `__pycache__/`, `*.pyc`,
  `.pytest_cache/`, `.venv/`, `.claude/settings.local.json`, `.env` files.
- Flag any API key, token or password in code, JSON or docs.
- Prefer small, single-purpose changes. If a change mixes unrelated work
  (for example rule data + UI + engine logic), suggest splitting it.

## Tests
- Any new or changed function in `app/` needs a matching test in `tests/`.
- Changes to `data/candidate-rules.json`, `data/attribute-vocabulary.json` or
  `config/observation-thresholds.json` must be covered by `tests/test_engine.py`
  or `tests/test_observations.py`.
- The test suite must still pass: `python -m pytest -q`.

## Privacy and safety (project rules)
- Uploaded photos must be processed in memory only. Flag any code that writes an
  uploaded image to disk, logs it, or sends it over the network.
- The server must stay bound to `127.0.0.1`; flag changes to `0.0.0.0` (no authentication).
- The app must not measure the body, predict size or weight, or give health advice.

## User-facing wording
- Do not add wording that judges bodies, such as "fix", "hide", "flaw", "ideal" or
  "guarantee" (see `tests/test_wardrobe_and_language.py`).
- Every recommendation must keep its rule ID, source IDs, evidence label and limitation text.
