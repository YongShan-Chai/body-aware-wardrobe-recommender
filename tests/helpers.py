"""Synthetic landmarks and rules for tests. No real photos or people are used."""


def make_landmarks(cx=0.5, shoulder_y=0.20, hip_y=0.48, ankle_y=0.92,
                   shoulder_half=0.12, hip_half=0.055, ankle_half=0.05,
                   hip_cx=None, visibility=0.99):
    lm = [{"x": 0.5, "y": 0.5, "z": 0.0, "visibility": 0.0, "presence": 0.0} for _ in range(33)]
    hip_cx = cx if hip_cx is None else hip_cx

    def put(i, x, y):
        lm[i] = {"x": x, "y": y, "z": 0.0, "visibility": visibility, "presence": visibility}

    put(11, cx + shoulder_half, shoulder_y)
    put(12, cx - shoulder_half, shoulder_y)
    put(23, hip_cx + hip_half, hip_y)
    put(24, hip_cx - hip_half, hip_y)
    put(27, cx + ankle_half, ankle_y)
    put(28, cx - ankle_half, ankle_y)
    return lm


def make_rule(**overrides):
    rule = {
        "rule_id": "T01",
        "observation": None,
        "observation_value": None,
        "objective": "OBJ_BALANCE",
        "garment_categories": ["top"],
        "preferred_attributes": {},
        "score_reducing_attributes": {},
        "expected_visual_effect": "may support visual balance",
        "explanation_template": "Test template that may support the selected objective.",
        "source_ids": ["S07"],
        "evidence_type": "test",
        "evidence_strength": "SINGLE_SOURCE",
        "conflicting_guidance": "none",
        "exceptions": [],
        "implementation_status": "candidate_pending_review",
        "enabled": True,
    }
    rule.update(overrides)
    return rule


def make_item(item_id, **attrs):
    item = {"id": item_id, "name": f"Item {item_id}", "category": "top", "occasions": ["casual"]}
    item.update(attrs)
    return item


def confirmed(torso_leg=None, shoulder_hip=None, waist_pos=None):
    def entry(v):
        return {"value": v, "source": "user_entered" if v else "not_provided"}
    return {"torso_leg": entry(torso_leg), "shoulder_hip": entry(shoulder_hip), "waist_pos": entry(waist_pos)}
