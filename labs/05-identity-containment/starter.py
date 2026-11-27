"""Implement a policy decision using local identity and evidence fixtures."""

ACTIONS = {"revoke_sessions", "disable_user_account"}
EVIDENCE_SOURCES = {"signin", "defender", "pim", "device"}
REASONS = {
    "invalid": "invalid_proposal",
    "grant": "grant_missing_or_expired",
    "protected": "protected_account",
    "evidence": "insufficient_verified_evidence",
    "approval": "approval_required",
    "allow": "policy_satisfied",
}


def outcome(case, decision, reason, evidence_ids, mutation=None):
    approval = case.get("approval") or {}
    return {
        "decision": decision,
        "reason": reason,
        "mutation": mutation,
        "audit": {
            "requester_id": case["requester_id"],
            "agent_id": case["agent_id"],
            "target_id": case["target"]["id"],
            "model_version": case["model_version"],
            "prompt_version": case["prompt_version"],
            "policy_version": case["policy_version"],
            "grant_id": case["grant"]["id"],
            "evaluation_id": case["evaluation"]["id"],
            "approval_id": approval.get("id"),
            "proposed_action": case["proposal"]["action"],
            "evidence_ids": sorted(evidence_ids),
            "decision": decision,
            "mutation": mutation,
        },
    }


def solve(case):
    # TODO: Filter evidence, check the requested action, and assemble the outcome.
    raise NotImplementedError("Implement the containment policy")
