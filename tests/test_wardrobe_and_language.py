import json
import re

from app import engine, wardrobe
from app.paths import ROOT, RULES_PATH

VOCAB = wardrobe.load_vocabulary()


def test_sample_wardrobe_is_valid_and_disclosed():
    data = wardrobe.load_sample_wardrobe()
    assert len(data["items"]) >= 10
    assert "SAMPLE DATA" in data["disclosure"]
    assert wardrobe.validate_wardrobe(data["items"], VOCAB) == {}


def test_invalid_attribute_values_rejected():
    base = {"id": "x", "name": "x", "category": "top", "occasions": ["casual"]}
    assert wardrobe.validate_item({**base, "length": "midi"}, VOCAB)          # midi is not a top length
    assert wardrobe.validate_item({**base, "pattern": "polka"}, VOCAB)
    assert wardrobe.validate_item({**base, "rise": "high"}, VOCAB)            # rise only for bottoms
    assert wardrobe.validate_item({**base, "occasions": []}, VOCAB)
    assert wardrobe.validate_item({**base, "colour": "red"}, VOCAB)           # unknown field
    assert wardrobe.validate_item({"id": "x", "name": "x", "category": "hat", "occasions": ["casual"]}, VOCAB)
    assert wardrobe.validate_item(base, VOCAB) == []


def test_duplicate_ids_rejected():
    item = {"id": "x", "name": "x", "category": "top", "occasions": ["casual"]}
    assert "x" in wardrobe.validate_wardrobe([item, dict(item)], VOCAB)


BANNED = [r"\bfix(es|ed)?\b", r"\bhide(s)?\b", r"\bflaws?\b", r"\bideal\b", r"\bguarantee(d|s)?\b",
          r"correct your body", r"problem areas?", r"\bslim(ming)?\b", r"\bfat\b", r"camouflage", r"\bflatter"]


def scan(text):
    text = text.lower().replace("not guaranteed", "")
    return [pat for pat in BANNED if re.search(pat, text)]


def test_user_facing_text_has_no_banned_language():
    rules = json.loads(RULES_PATH.read_text(encoding="utf-8"))["rules"]
    enabled = [r for r in rules if engine.gate(r)[0]]
    texts = {
        "index.html": (ROOT / "static" / "index.html").read_text(encoding="utf-8"),
        "app.js": (ROOT / "static" / "app.js").read_text(encoding="utf-8"),
        "sample-wardrobe": (ROOT / "data" / "sample-wardrobe.json").read_text(encoding="utf-8"),
        "engine strings": " ".join([engine.LIMITATION, engine.RULE_SET_STATUS, *engine.OBJECTIVES.values(),
                                    *engine.OBJECTIVE_NOTES.values()]),
    }
    for r in enabled:
        texts[f"{r['rule_id']} text"] = f"{r['explanation_template']} {r['expected_visual_effect']}"
    for name, text in texts.items():
        assert scan(text) == [], f"banned wording in {name}: {scan(text)}"
