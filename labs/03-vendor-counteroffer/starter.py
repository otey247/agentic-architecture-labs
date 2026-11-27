"""Release or hold a synthetic external offer."""


def solve(case):
    actor = case["actor"]
    audit = {
        "human_id": actor["human_id"],
        "agent_id": actor["agent_id"],
        "vendor_id": case["vendor"]["id"],
        "model_version": case["model_version"],
        "prompt_version": case["prompt_version"],
    }
    # TODO: Verify identity scope, evidence and permitted terms.
    # Build the sent payload only from authorized, typed fields.
    return {"decision": "review", "external_payload": None, "audit": audit}
