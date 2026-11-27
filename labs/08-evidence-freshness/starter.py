"""Validate scoped evidence versions before using a renewal recommendation."""

TTL_MS = {"inspection": 600_000, "risk": 60_000, "guidelines": 3_600_000}
DEADLINE_MS = 15_000


def outcome(case, decision, reason, versions=None, refreshes=None):
    versions = {} if versions is None else versions
    refreshes = [] if refreshes is None else refreshes
    return {
        "decision": decision,
        "reason": reason,
        "versions": versions,
        "refreshes": refreshes,
        "audit": {
            "workflow_id": case["workflow_id"],
            "underwriter_id": case["underwriter_id"],
            "portfolio_id": case["portfolio_id"],
            "authorization_id": case["authorization_id"],
            "policy_version": case["policy_version"],
            "agent_ids": case["agent_ids"],
            "versions": versions,
            "decision": decision,
        },
    }


def solve(case):
    # TODO: Validate portfolio access, plan refreshes, and bind the final decision to exact versions.
    raise NotImplementedError("Implement the evidence validation gate")
