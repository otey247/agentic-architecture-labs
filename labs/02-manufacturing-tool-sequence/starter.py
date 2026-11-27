"""Control the order of tools and the simulator state transition."""


def solve(case):
    actor = case["actor"]
    audit = {
        "human_id": actor["human_id"],
        "agent_id": actor["agent_id"],
        "facility": case["facility"],
        "model_version": case["model_version"],
        "prompt_version": case["prompt_version"],
        "policy_version": case["policy"]["version"],
    }
    # TODO: Authorize reads and define the evidence sequence.
    # TODO: Validate the recommendation and handle the simulated write.
    return {"decision": "review", "tools": [], "state": None, "audit": audit}
