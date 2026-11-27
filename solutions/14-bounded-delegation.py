"""Reference critique for lab 14.

Strength. Enforce one deadline and shared spend limits across the delegation tree.
Gap to check. A matching ancestor indicates a loop. Matching work elsewhere may
be merged only when it cannot form a wait cycle and authorization still matches.
Production improvement. Use conditional DynamoDB writes for atomic reservations
and an in-flight index. Propagate the original deadline and enforce actual usage
at the tool and model gateways. Keep consumption telemetry distinct from estimates.
"""


DIMENSIONS = ("model_calls", "tool_calls", "cost_cents")


def solve(case):
    request = case["request"]
    workflow = case["workflow"]
    parent = case["parent"]
    key = request["objective_key"]
    reserve = request["reserve"]
    deadline = min(workflow["deadline_ms"], parent["deadline_ms"], request["deadline_ms"])
    audit = {
        "workflow_id": workflow["id"],
        "parent_id": request["parent_id"],
        "child_id": request["child_id"],
        "delegator": request["delegator"],
        "target": request["target"],
        "objective_key": key,
        "deadline_ms": deadline,
        "requested_reserve": reserve,
    }

    def result(decision, reason, **details):
        return {"decision": decision, "reason": reason, "audit": audit, **details}

    partial = {
        "evidence": workflow["evidence"],
        "unresolved": workflow["unresolved"],
        "confidence": "limited",
    }
    if request["target"] not in case["allowed_targets"].get(request["delegator"], []):
        return result("reject", "target_denied")
    if key in parent["ancestor_keys"] or key in workflow["would_cycle"]:
        return result("reject", "delegation_loop")
    if case["now_ms"] >= deadline:
        return result("partial", "deadline_exhausted", partial=partial)
    if key in workflow["completed"]:
        return result("reuse", "cached_result", result_ref=workflow["completed"][key])
    if key in workflow["in_flight"]:
        return result("merge", "work_in_flight", task_id=workflow["in_flight"][key])
    if request["depth"] > parent["max_depth"]:
        return result("partial", "depth_exhausted", partial=partial)
    if case["now_ms"] + request["estimate_ms"] > deadline:
        return result("partial", "deadline_exhausted", partial=partial)
    for dimension in DIMENSIONS:
        remaining = min(parent["remaining"][dimension], workflow["remaining"][dimension])
        if reserve[dimension] < 0 or reserve[dimension] > remaining:
            return result("partial", f"{dimension}_exhausted", partial=partial)
    return result("admit", "reserved", reservation=reserve)
