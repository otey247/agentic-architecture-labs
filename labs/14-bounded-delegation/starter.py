"""Implement admission control for a specialist delegation request."""


DIMENSIONS = ("model_calls", "tool_calls", "cost_cents")


def solve(case):
    request = case["request"]
    workflow = case["workflow"]
    audit = {
        "workflow_id": workflow["id"],
        "parent_id": request["parent_id"],
        "child_id": request["child_id"],
        "delegator": request["delegator"],
        "target": request["target"],
        "objective_key": request["objective_key"],
    }
    # TODO: Detect ancestry loops and reuse equivalent work before reserving
    # resources for a new specialist under the inherited limits.
    return {"decision": "unimplemented", "audit": audit}
