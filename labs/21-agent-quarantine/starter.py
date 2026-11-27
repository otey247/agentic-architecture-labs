"""Complete the containment transition table."""

ISOLATED = {"quarantined", "under_review", "terminated"}


def valid_approval(case):
    """Check the reviewer grant belongs to the affected agent and incident."""
    event = case["event"]
    approval = event.get("approval") or {}
    return (
        event["source"] == "human_reviewer"
        and bool(approval.get("id"))
        and approval.get("agent_id") == case["agent_id"]
        and approval.get("bundle_ref") == case["sealed_evidence_ref"]
        and bool(case["sealed_evidence_ref"])
    )


def transition(case):
    """Return (state, reason).

    Use advisory_only, scoped_restriction, critical_policy_violation,
    review_started, release_approved, termination_approved, or denied.
    """
    # TODO: Apply authority and precondition checks for each transition.
    return case["state"], "denied"


def solve(case):
    event = case["event"]
    state, reason = transition(case)
    isolated = state in ISOLATED
    controls = {
        "agent_id": case["agent_id"],
        "gateway": "deny" if isolated else {
            "active": "normal", "restricted": "read_only", "released": "approved_grant"
        }[state],
        "revoke_grants": isolated,
        "hold_queue": isolated,
        "pause_workflows": isolated,
        "seal_evidence": reason == "critical_policy_violation",
        "read_only_evidence": isolated,
    }
    if reason == "release_approved":
        controls["grant"] = event["approval"]["grant"]
    elif state == "released":
        controls["grant"] = case["current_grant"]

    audit = {
        "previous": case["state"],
        "current": state,
        "agent_id": case["agent_id"],
        "issuer": event["source"],
        "issuer_id": event["issuer_id"],
        "evidence_ref": event["evidence_ref"],
        "bundle_ref": case["sealed_evidence_ref"],
        "event_time_ms": event["processed_ms"],
        "approval_id": (event.get("approval") or {}).get("id"),
    }
    if reason == "critical_policy_violation":
        deadline_ms = event["observed_ms"] + 10_000
        audit["bundle_ref"] = event["target_bundle_ref"]
        audit["deny_deadline_ms"] = deadline_ms
        audit["deadline_met"] = event["processed_ms"] <= deadline_ms
    return {"state": state, "reason": reason, "controls": controls, "audit": audit}
