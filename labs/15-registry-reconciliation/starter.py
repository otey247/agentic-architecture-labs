"""Implement deterministic reconciliation from one inventory observation."""


def solve(case):
    observation = case["observation"]
    suggestion = case["model_suggestion"]
    audit = {
        "resource_id": observation["resource_id"],
        "observed_at": observation["observed_at"],
        "model_candidate_id": suggestion["candidate_id"],
        "semantic_score": suggestion["score"],
        "policy_version": case["policy_version"],
    }
    # TODO: Determine whether the inventory establishes a stable resource,
    # authoritative ownership, and an exact identity or lineage relationship.
    return {"decision": "unimplemented", "audit": audit}
