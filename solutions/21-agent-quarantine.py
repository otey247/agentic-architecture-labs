"""Reference critique.

    Strong designs bind authority and evidence to each transition and keep an
    agent-specific deny in the gateway during credential revocation. A common
    gap is restoring a previous role or replaying held jobs wholesale. Bind
    release to the sealed incident, revalidate the reviewer-approved grant,
    and resume only the named workflows with current credentials.
"""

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
    state = case["state"]
    event = case["event"]
    source, kind = event["source"], event["type"]

    if source == "anomaly_model":
        return state, "advisory_only"
    if source == "tool_gateway" and state in {"active", "restricted", "released"}:
        if kind == "critical_violation" and event["evidence_ref"]:
            return "quarantined", "critical_policy_violation"
        if kind == "confirmed_violation" and state in {"active", "released"}:
            return "restricted", "scoped_restriction"
    if (
        kind == "begin_review"
        and source == "review_service"
        and state == "quarantined"
        and case["sealed_evidence_ref"]
        and event.get("bundle_ref") == case["sealed_evidence_ref"]
    ):
        return "under_review", "review_started"
    if state == "under_review" and valid_approval(case) and event.get("checks_passed"):
        if kind == "approve_release" and event["approval"].get("grant"):
            return "released", "release_approved"
        if kind == "approve_termination":
            return "terminated", "termination_approved"
    return state, "denied"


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
