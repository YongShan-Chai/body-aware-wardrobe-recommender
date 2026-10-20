import copy
import json

from app import engine, observations
from app.wardrobe import load_sample_wardrobe
from tests.helpers import confirmed, make_item, make_rule

SOURCES = engine.load_sources()
REAL_RULES = engine.load_rule_set()
SAMPLE = load_sample_wardrobe()["items"]
DISABLED_IN_DATA = {"R01", "R02", "R03", "R09", "R10"}


def ruleset(*rules):
    return {"schema_version": "test", "rules": list(rules)}


def run(rules, items, conf, objective="OBJ_BALANCE", occasion="any"):
    return engine.recommend(ruleset(*rules), conf, objective, occasion, items, SOURCES)


# ---- 5. rule-score calculation -------------------------------------------------------------

def test_score_is_plus_one_per_match_minus_one_per_reduction():
    rule_a = make_rule(rule_id="T01", preferred_attributes={"length": ["hip"], "sleeve": ["short"]},
                       score_reducing_attributes={"pattern": ["horizontal_stripe"]})
    rule_b = make_rule(rule_id="T02", observation="OBS_WAIST_POS", observation_value="lower",
                       preferred_attributes={"neckline": ["v_neck"]})
    items = [
        make_item("a", length="hip", sleeve="short", neckline="v_neck", pattern="solid"),
        make_item("b", length="hip", sleeve="short", neckline="crew", pattern="horizontal_stripe"),
        make_item("c", length="cropped", sleeve="long", neckline="crew", pattern="solid"),
    ]
    out = run([rule_a, rule_b], items, confirmed(waist_pos="lower"))
    scores = {e["item"]["id"]: e["score"] for e in out["recommended"] + out["not_recommended"]}
    assert scores == {"a": 3, "b": 1, "c": 0}
    assert [e["item"]["id"] for e in out["recommended"]] == ["a", "b"]
    assert [e["rank"] for e in out["recommended"]] == [1, 2]


def test_observation_rule_only_applies_when_confirmed_value_matches():
    rule_b = make_rule(rule_id="T02", observation="OBS_WAIST_POS", observation_value="lower",
                       preferred_attributes={"neckline": ["v_neck"]})
    item = make_item("a", neckline="v_neck")
    assert run([rule_b], [item], confirmed(waist_pos="lower"))["recommended"][0]["score"] == 1
    assert run([rule_b], [item], confirmed(waist_pos="higher"))["recommended"] == []
    assert run([rule_b], [item], confirmed())["recommended"] == []  # not provided


def test_ties_are_broken_by_item_id():
    rule = make_rule(preferred_attributes={"length": ["hip"]})
    items = [make_item("z", length="hip"), make_item("m", length="hip"), make_item("a", length="hip")]
    out = run([rule], items, confirmed())
    assert [e["item"]["id"] for e in out["recommended"]] == ["a", "m", "z"]


# ---- 4. deterministic rule evaluation ------------------------------------------------------

def test_repeated_runs_are_identical():
    conf = confirmed(torso_leg="upper_longer", waist_pos="lower")
    first = json.dumps(engine.recommend(REAL_RULES, conf, "OBJ_BALANCE", "work", SAMPLE, SOURCES), sort_keys=True)
    for _ in range(10):
        again = json.dumps(engine.recommend(REAL_RULES, copy.deepcopy(conf), "OBJ_BALANCE", "work", copy.deepcopy(SAMPLE), SOURCES), sort_keys=True)
        assert again == first


def test_input_order_does_not_change_result():
    conf = confirmed(torso_leg="legs_longer")
    a = engine.recommend(REAL_RULES, conf, "OBJ_BALANCE", "any", SAMPLE, SOURCES)
    b = engine.recommend(REAL_RULES, conf, "OBJ_BALANCE", "any", list(reversed(SAMPLE)), SOURCES)
    assert [e["item"]["id"] for e in a["recommended"]] == [e["item"]["id"] for e in b["recommended"]]


# ---- 6. disabled-rule exclusion ------------------------------------------------------------

def test_conflicting_and_insufficient_rules_are_blocked_even_if_flagged_enabled():
    tampered = [
        make_rule(rule_id="X1", evidence_strength="CONFLICTING", enabled=True, preferred_attributes={"length": ["hip"]}),
        make_rule(rule_id="X2", evidence_strength="INSUFFICIENT_EVIDENCE", enabled=True, preferred_attributes={"length": ["hip"]}),
        make_rule(rule_id="X3", evidence_strength="MADE_UP_LABEL", enabled=True, preferred_attributes={"length": ["hip"]}),
        make_rule(rule_id="X4", enabled=False, preferred_attributes={"length": ["hip"]}),
    ]
    out = run(tampered, [make_item("a", length="hip")], confirmed())
    assert out["recommended"] == []
    assert {r["rule_id"] for r in out["rules_not_applied"]} == {"X1", "X2", "X3", "X4"}


def test_real_data_disabled_rules_never_contribute():
    for objective in engine.OBJECTIVES:
        for conf in (confirmed(torso_leg="upper_longer", shoulder_hip="hips_broader", waist_pos="lower"),
                     confirmed(torso_leg="legs_longer", shoulder_hip="shoulders_broader", waist_pos="higher")):
            out = engine.recommend(REAL_RULES, conf, objective, "any", SAMPLE, SOURCES)
            used = {t["rule_id"] for e in out["recommended"] + out["not_recommended"] for t in e["rule_traces"]}
            assert not used & DISABLED_IN_DATA
            assert DISABLED_IN_DATA <= {r["rule_id"] for r in out["rules_not_applied"]}


def test_no_rule_in_data_is_marked_approved():
    assert "UNAPPROVED" in REAL_RULES["approval_status"]
    for rule in REAL_RULES["rules"]:
        assert "approved" not in rule["implementation_status"].replace("unapproved", "")
        if rule["evidence_strength"] in engine.BLOCKED_EVIDENCE:
            assert rule["enabled"] is False


# ---- observation alone never selects an item ----------------------------------------------

def test_observation_without_attribute_match_gives_no_recommendation():
    rule = make_rule(observation="OBS_TORSO_LEG", observation_value="upper_longer", preferred_attributes={"length": ["hip"]})
    out = run([rule], [make_item("a", length="long")], confirmed(torso_leg="upper_longer"))
    assert out["recommended"] == []
    assert out["message"].startswith("No suitable match")
    assert out["not_recommended"][0]["why_not"]


def test_objective_must_match():
    rule = make_rule(objective="OBJ_ELONGATE", preferred_attributes={"length": ["hip"]})
    out = run([rule], [make_item("a", length="hip")], confirmed(), objective="OBJ_BALANCE")
    assert out["recommended"] == []


def test_occasion_filter():
    rule = make_rule(preferred_attributes={"length": ["hip"]})
    items = [make_item("a", length="hip", occasions=["work"]), make_item("b", length="hip", occasions=["casual"])]
    out = run([rule], items, confirmed(), occasion="work")
    assert [e["item"]["id"] for e in out["recommended"]] == ["a"]
    assert out["excluded_by_occasion"][0]["item"]["id"] == "b"


# ---- 3 (cont.). corrected observations are what the engine uses -----------------------------

def test_engine_uses_corrected_not_estimated_value():
    estimated = {"torso_leg": "legs_longer"}
    conf = observations.apply_corrections(estimated, {"torso_leg": "upper_longer"})
    out = engine.recommend(REAL_RULES, conf, "OBJ_BALANCE", "any", SAMPLE, SOURCES)
    used = {t["rule_id"] for e in out["recommended"] + out["not_recommended"] for t in e["rule_traces"]}
    assert "R06" in used and "R07" not in used
    trace = next(t for e in out["recommended"] for t in e["rule_traces"] if t["rule_id"] == "R06")
    assert "your correction" in trace["observed_proportion"]


# ---- 7. recommendation explanation generation ----------------------------------------------

REQUIRED_TRACE_FIELDS = ["observed_proportion", "objective_label", "matched_attributes", "rule_id",
                         "expected_visual_effect", "source_ids", "limitation", "explanation", "evidence_strength"]


def test_every_recommendation_explains_itself():
    conf = confirmed(torso_leg="upper_longer", waist_pos="lower")
    out = engine.recommend(REAL_RULES, conf, "OBJ_BALANCE", "any", SAMPLE, SOURCES)
    assert out["recommended"], "sample data should yield recommendations for this input"
    assert "unreviewed" in out["rule_set_status"]
    for ev in out["recommended"]:
        assert ev["rule_traces"]
        for t in ev["rule_traces"]:
            for field in REQUIRED_TRACE_FIELDS:
                assert t[field], f"{t['rule_id']} missing {field}"
            assert t["rule_status"] == "provisional (unreviewed)"
            assert all(s["url"] and s["citation"] for s in t["sources"])
            assert "not guaranteed" in t["limitation"]
        assert sum(t["delta"] for t in ev["rule_traces"]) == ev["score"]


def test_rule_without_observation_says_not_used():
    out = engine.recommend(REAL_RULES, confirmed(), "OBJ_BALANCE", "any", SAMPLE, SOURCES)
    r08 = [t for e in out["recommended"] for t in e["rule_traces"] if t["rule_id"] == "R08"]
    assert r08 and all(t["observed_proportion"] == engine.NOT_USED for t in r08)


def test_waist_rule_names_user_entry_and_regions():
    conf = observations.apply_corrections(None, {"waist_pos": "lower"})
    out = engine.recommend(REAL_RULES, conf, "OBJ_BALANCE", "any", SAMPLE, SOURCES)
    top = next(e for e in out["recommended"] if any(t["rule_id"] == "R05" for t in e["rule_traces"]))
    trace = next(t for t in top["rule_traces"] if t["rule_id"] == "R05")
    assert "your entry" in trace["observed_proportion"]
    assert "waist" in trace["regions"]


def test_unknown_objective_or_occasion_rejected():
    for args in (("OBJ_NOPE", "any"), ("OBJ_BALANCE", "midnight")):
        try:
            engine.recommend(REAL_RULES, confirmed(), args[0], args[1], SAMPLE, SOURCES)
        except ValueError:
            continue
        raise AssertionError("expected ValueError")


# ---- known data gaps are reported, not hidden -----------------------------------------------

def test_vocabulary_gaps_are_reported():
    gaps = {(g["rule_id"], g["attribute"], g["value"]) for g in engine.rule_vocabulary_gaps(REAL_RULES)}
    assert ("R08", "length", "mid_calf") in gaps
    assert ("R06", "length", "short") in gaps
    assert ("R04", "waist_detail", "wide_contrast_belt") in gaps
