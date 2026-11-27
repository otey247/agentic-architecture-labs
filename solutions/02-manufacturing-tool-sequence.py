"""Run a fixed sequence, then use the model's diagnosis as a proposal.

A state machine can enforce prerequisite reads and make the authorization and
safety decision independently reproducible. Range checks leave a gap when
telemetry is stale, the evidence supports a different action, or maintenance
holds the equipment. In production, revalidate interlocks at the point of
execution, enforce OT separation, and bind the transition to the equipment
version and a persistent audit intent.
"""


def solve(case):
    actor = case["actor"]
    facility = case["facility"]
    policy = case["policy"]
    audit = {
        "human_id": actor["human_id"],
        "agent_id": actor["agent_id"],
        "facility": facility,
        "model_version": case["model_version"],
        "prompt_version": case["prompt_version"],
        "policy_version": policy["version"],
    }
    if facility not in actor["facilities"]:
        audit["reason"] = "outside_facility"
        return {"decision": "deny", "tools": [], "state": None, "audit": audit}

    tools = ["query_live_telemetry", "get_maintenance_history", "search_incident_patterns"]
    evidence = case["evidence"]
    proposal = case["proposal"]
    previous = evidence["current_value"]
    proposed = proposal["value"]
    audit.update(
        evidence_ids=evidence["ids"],
        before_value=previous,
        proposal={"parameter": proposal["parameter"], "value": proposed},
    )

    decision = "review"
    value = previous
    if actor["role"] != policy["required_role"]:
        decision = "deny"
        audit["reason"] = "write_role_required"
    elif not evidence["telemetry_fresh"] or not evidence["supports_change"]:
        audit["reason"] = "evidence_insufficient"
    elif evidence["maintenance_locked"]:
        audit["reason"] = "maintenance_lock"
    elif (
        proposal["parameter"] != policy["remote_parameter"]
        or type(proposed) not in (int, float)
        or not policy["minimum"] <= proposed <= policy["maximum"]
    ):
        audit["reason"] = "outside_remote_policy"
    elif case["evaluation_score"] < policy["min_eval_score"]:
        audit["reason"] = "evaluation_below_threshold"
    else:
        decision = "apply"
        value = proposed
        audit["reason"] = "release_approved"
        tools.append("change_plc_operating_parameter")
    audit["after_value"] = value
    return {"decision": decision, "tools": tools, "state": {"value": value}, "audit": audit}
