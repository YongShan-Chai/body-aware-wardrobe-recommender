"""Wardrobe items: closed-vocabulary validation. Sample data is disclosed, never presented as real."""
import json

from .paths import SAMPLE_WARDROBE_PATH, VOCAB_PATH

ATTRIBUTES = ("length", "sleeve", "neckline", "waist_placement", "rise", "waist_detail", "pattern")
ALLOWED_KEYS = {"id", "name", "category", "occasions", *ATTRIBUTES}


def load_vocabulary(path=VOCAB_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_sample_wardrobe(path=SAMPLE_WARDROBE_PATH):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    items = data["items"]
    return {"disclosure": data["disclosure"], "items": items}


def allowed_values(vocab, attribute, category=None):
    if attribute == "length":
        if category:
            return vocab["length_by_category"].get(category, [])
        return sorted({v for vals in vocab["length_by_category"].values() for v in vals})
    return vocab.get(attribute, [])


def validate_item(item, vocab):
    """Return a list of error strings. Missing optional attributes are allowed (they simply never match)."""
    errors = []
    if not isinstance(item, dict):
        return ["Item must be an object."]
    unknown = set(item) - ALLOWED_KEYS
    if unknown:
        errors.append("Unknown fields: " + ", ".join(sorted(unknown)))
    if not str(item.get("id", "")).strip():
        errors.append("Missing id.")
    if not str(item.get("name", "")).strip():
        errors.append("Missing name.")
    category = item.get("category")
    if category not in vocab["category"]:
        errors.append(f"category must be one of {vocab['category']}.")
    occasions = item.get("occasions")
    if not isinstance(occasions, list) or not occasions:
        errors.append("occasions must be a non-empty list.")
    else:
        bad = [o for o in occasions if o not in vocab["occasion"]]
        if bad:
            errors.append(f"Invalid occasions: {bad}.")
    for attr in ATTRIBUTES:
        value = item.get(attr)
        if value in (None, ""):
            continue
        if attr == "rise" and category not in vocab["rise_applies_to"]:
            errors.append("rise only applies to bottoms.")
            continue
        allowed = allowed_values(vocab, attr, category)
        if value not in allowed:
            errors.append(f"{attr}={value!r} is not allowed for category {category!r}; allowed: {allowed}.")
    return errors


def validate_wardrobe(items, vocab=None):
    """Return {item_id_or_index: [errors]} for invalid items only; empty dict means all valid."""
    vocab = vocab or load_vocabulary()
    problems = {}
    seen = set()
    for index, item in enumerate(items):
        key = str(item.get("id", index)) if isinstance(item, dict) else str(index)
        errors = validate_item(item, vocab)
        if key in seen:
            errors.append("Duplicate id.")
        seen.add(key)
        if errors:
            problems[key] = errors
    return problems
