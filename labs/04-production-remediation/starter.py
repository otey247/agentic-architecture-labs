"""Evaluate proposed checkout remediation against scoped evidence."""


def solve(case):
    actor = case["actor"]
    resource = case["resource"]
    audit = {
        "human_id": actor["human_id"],
        "agent_id": actor["agent_id"],
        "resource_id": resource["id"],
        "subscription": resource["subscription"],
        "model_version": case["model_version"],
        "prompt_version": case["prompt_version"],
        "policy_version": case["policy"]["version"],
    }
    # TODO: Check read scope and current elevation, then validate the action.
    # Audit the attempted or released mutation and relevant evidence.
    return {"decision": "review", "tools": [], "mutation": None, "audit": audit}
