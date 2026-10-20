"""Deterministic, rule-based ranking. No randomness, no clock, no model, no network.

Scoring (docs/unresolved-decisions.md D8): +1 per preferred attribute matched, -1 per
score-reducing attribute matched, summed over every applicable rule. Equal weights.
Ties are broken by item id. A rule applies to an item only when ALL hold:
  1. the rule passes the evidence gate and is enabled;
  2. the rule's objective equals the selected objective;
  3. the item's category is listed by the rule;
  4. if the rule names an observation, the user-confirmed value equals the rule's value.
An observation alone therefore never selects an item: attribute matches are required.
"""
import json

from .observations import OBSERVATIONS
from .paths import RULES_PATH, SOURCES_PATH
from .wardrobe import allowed_values, load_vocabulary

ALLOWED_EVIDENCE = {"MULTIPLE_SOURCES", "SINGLE_SOURCE", "PROFESSIONAL_CONVENTION"}
BLOCKED_EVIDENCE = {"CONFLICTING", "INSUFFICIENT_EVIDENCE"}

OBJECTIVES = {
    "OBJ_BALANCE": "Support visual balance between upper and lower body",
    "OBJ_ELONGATE": "Create a more elongated overall line",
}
OBJECTIVE_NOTES = {
    "OBJ_ELONGATE": "Limited rule coverage: only one provisional rule is currently enabled for this objective.",
}
OCCASIONS = ["any", "casual", "work", "formal", "social"]

RULE_SET_STATUS = "PROTOTYPE - provisional, unreviewed candidate rules"
LIMITATION = (
    "Provisional rule from limited sources (evidence: {evidence}). Styling effects are subjective, "
    "may vary between people and are not guaranteed. This is not a measurement and not a size or fit assessment."
)
NOT_USED = "Not used by this rule"

ATTRIBUTE_REGION = {
    "neckline": "neckline",
    "sleeve": "sleeve",
    "waist_placement": "waist",
    "waist_detail": "waist",
    "rise": "waist",
    "length": "hem",
    "pattern": "pattern",
}


def load_rule_set(path=RULES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_sources(path=SOURCES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["sources"]


def gate(rule):
    """Return (allowed, reason). Fails closed: an unknown evidence label is blocked."""
    strength = rule.get("evidence_strength")
    if strength in BLOCKED_EVIDENCE:
        return False, f"Disabled: evidence strength is {strength}."
    if strength not in ALLOWED_EVIDENCE:
        return False, f"Disabled: unrecognised evidence strength {strength!r}."
    if not rule.get("enabled"):
        return False, f"Not enabled: {rule.get('implementation_status', 'no status')}."
    return True, ""


def rule_vocabulary_gaps(rule_set, vocab=None):
    """Values named by rules that the closed attribute vocabulary cannot represent (they can never match)."""
    vocab = vocab or load_vocabulary()
    gaps = []
    for rule in rule_set["rules"]:
        for group in ("preferred_attributes", "score_reducing_attributes"):
            for attr, values in rule[group].items():
                allowed = allowed_values(vocab, attr)
                for value in values:
                    if value not in allowed:
                        gaps.append({"rule_id": rule["rule_id"], "attribute": attr, "value": value,
                                     "enabled": gate(rule)[0]})
        for cat in rule["garment_categories"]:
            if cat not in vocab["category"]:
                gaps.append({"rule_id": rule["rule_id"], "attribute": "category", "value": cat,
                             "enabled": gate(rule)[0]})
    return gaps


def _observed_text(rule, confirmed):
    key = rule.get("observation")
    if not key:
        return NOT_USED
    spec = next((s for s in OBSERVATIONS.values() if s["rule_key"] == key), None)
    name = next(k for k, s in OBSERVATIONS.items() if s["rule_key"] == key)
    source = confirmed[name]["source"]
    who = {"estimated_confirmed": "confirmed by you", "user_corrected": "your correction",
           "user_entered": "your entry", "not_provided": "not provided"}.get(source, source)
    return f"{spec['label']}: {rule['observation_value'].replace('_', ' ')} ({who})"


def _observation_matches(rule, confirmed):
    key = rule.get("observation")
    if not key:
        return True
    name = next((k for k, s in OBSERVATIONS.items() if s["rule_key"] == key), None)
    if name is None:
        return False
    return confirmed.get(name, {}).get("value") == rule.get("observation_value")


def _trace(rule, matched, reducing, confirmed, sources):
    regions = sorted({ATTRIBUTE_REGION[m["attribute"]] for m in matched + reducing if m["attribute"] in ATTRIBUTE_REGION})
    return {
        "rule_id": rule["rule_id"],
        "rule_status": "provisional (unreviewed)",
        "evidence_strength": rule["evidence_strength"],
        "evidence_type": rule["evidence_type"],
        "observed_proportion": _observed_text(rule, confirmed),
        "objective": rule["objective"],
        "objective_label": OBJECTIVES[rule["objective"]],
        "matched_attributes": matched,
        "reducing_attributes": reducing,
        "delta": len(matched) - len(reducing),
        "expected_visual_effect": rule["expected_visual_effect"],
        "explanation": rule["explanation_template"],
        "source_ids": rule["source_ids"],
        "sources": [{"id": s, **sources.get(s, {"citation": "unknown source", "url": "", "type": ""})} for s in rule["source_ids"]],
        "exceptions": rule.get("exceptions", []),
        "limitation": LIMITATION.format(evidence=rule["evidence_strength"]),
        "regions": regions,
    }


def evaluate_item(item, rules, objective, confirmed, sources):
    traces = []
    for rule in rules:
        if rule["objective"] != objective:
            continue
        if item["category"] not in rule["garment_categories"]:
            continue
        if not _observation_matches(rule, confirmed):
            continue
        matched = [{"attribute": a, "value": item.get(a)} for a, vals in rule["preferred_attributes"].items()
                   if item.get(a) in vals]
        reducing = [{"attribute": a, "value": item.get(a)} for a, vals in rule["score_reducing_attributes"].items()
                    if item.get(a) in vals]
        if not matched and not reducing:
            continue
        traces.append(_trace(rule, matched, reducing, confirmed, sources))
    return {
        "item": item,
        "score": sum(t["delta"] for t in traces),
        "rule_traces": traces,
    }


def recommend(rule_set, confirmed, objective, occasion, wardrobe, sources=None):
    """Rank wardrobe items. `confirmed` is the output of observations.apply_corrections."""
    if objective not in OBJECTIVES:
        raise ValueError(f"Unknown objective {objective!r}")
    if occasion not in OCCASIONS:
        raise ValueError(f"Unknown occasion {occasion!r}")
    sources = sources if sources is not None else load_sources()

    active, inactive = [], []
    for rule in sorted(rule_set["rules"], key=lambda r: r["rule_id"]):
        ok, reason = gate(rule)
        (active if ok else inactive).append(rule if ok else {"rule_id": rule["rule_id"], "reason": reason,
                                                            "evidence_strength": rule["evidence_strength"],
                                                            "objective": rule["objective"]})

    recommended, not_recommended, excluded = [], [], []
    for item in sorted(wardrobe, key=lambda i: i["id"]):
        if occasion != "any" and occasion not in item["occasions"]:
            excluded.append({"item": item, "reason": f"Not tagged for the selected occasion ({occasion})."})
            continue
        ev = evaluate_item(item, active, objective, confirmed, sources)
        if ev["score"] > 0:
            recommended.append(ev)
        else:
            ev["why_not"] = ("No applicable enabled rule matched this item's attributes." if not ev["rule_traces"]
                             else "Matched attributes did not outweigh score-reducing attributes.")
            not_recommended.append(ev)

    recommended.sort(key=lambda e: (-e["score"], e["item"]["id"]))
    for rank, ev in enumerate(recommended, start=1):
        ev["rank"] = rank
    not_recommended.sort(key=lambda e: (-e["score"], e["item"]["id"]))

    return {
        "rule_set_status": RULE_SET_STATUS,
        "rule_set_version": rule_set.get("schema_version"),
        "objective": objective,
        "objective_label": OBJECTIVES[objective],
        "objective_note": OBJECTIVE_NOTES.get(objective),
        "occasion": occasion,
        "confirmed_observations": confirmed,
        "recommended": recommended,
        "not_recommended": not_recommended,
        "excluded_by_occasion": excluded,
        "rules_not_applied": inactive,
        "scoring": "+1 per matched preferred attribute, -1 per score-reducing attribute, equal rule weights; ties broken by item id.",
        "message": None if recommended else "No suitable match was found among the wardrobe items for these choices.",
    }
