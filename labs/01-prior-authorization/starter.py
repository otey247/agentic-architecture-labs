"""Decide which synthetic prior-authorization requests can become writes."""


def solve(case):
    actor = case["actor"]
    request = case["request"]
    audit = {
        "human_id": actor["human_id"],
        "agent_id": actor["agent_id"],
        "role": actor["role"],
        "request_id": request["id"],
        "model_version": case["model_version"],
        "prompt_version": case["prompt_version"],
    }
    # TODO: Enforce scope, retrieve evidence, and evaluate the proposal.
    # Record the audit decision before releasing the simulated write.
    return {"decision": "review", "tools": [], "write": None, "audit": audit}
