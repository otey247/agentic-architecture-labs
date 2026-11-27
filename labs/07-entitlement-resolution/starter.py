"""Resolve a synthetic access request against an approved role catalog."""

TOOL_FOR_TYPE = {
    "eligible": "create_pim_eligible_assignment",
    "direct": "create_rbac_assignment",
}


def outcome(case, decision, reason, assignment=None):
    return {
        "decision": decision,
        "reason": reason,
        "assignment": assignment,
        "audit": {
            "requester_id": case["requester_id"],
            "agent_id": case["agent_id"],
            "ticket_id": case["ticket"]["id"],
            "catalog_version": case["catalog"]["version"],
            "grant_id": case["grant"]["id"],
            "evaluation_id": case["evaluation"]["id"],
            "evidence_ids": sorted(case["evidence_ids"]),
            "prewrite_audit_id": case.get("prewrite_audit_id"),
            "model_version": case["model_version"],
            "prompt_version": case["prompt_version"],
            "proposal": case["proposal"],
            "decision": decision,
            "assignment": assignment,
        },
    }


def solve(case):
    # TODO: Validate the request, resolve a role, and check authorization and conflicts.
    raise NotImplementedError("Implement entitlement resolution")
