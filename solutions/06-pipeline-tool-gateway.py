"""Review after attempting lab 06.

Rechecking the active grant at dispatch and using distinct write identities
supports least privilege. A generic write grant would hide the difference in
business impact between replay and schema deployment. In production, bind the
approval and committed audit record to the run, target, and exact deployment
version. Reconcile downstream receipts and use a stable operation key so a
retry cannot create another run by accident.
"""

EXECUTION = {
    "rerun_pipeline": ("mi-adf-rerun", "rerun_queued"),
    "apply_schema_mapping": ("mi-databricks-mapping", "mapping_deployed"),
}


def outcome(case, decision, reason):
    run = case["run"]
    proposal = case["proposal"]
    dispatch = None
    state = run["state"]
    if decision == "allow":
        action = proposal["action"]
        identity, state = EXECUTION[action]
        arguments = {"pipeline_id": run["pipeline_id"], "origin_run_id": run["id"]}
        if action == "apply_schema_mapping":
            arguments["mapping_id"] = proposal["mapping_id"]
        dispatch = {"tool": action, "identity": identity, "arguments": arguments}
    return {
        "decision": decision,
        "reason": reason,
        "dispatch": dispatch,
        "resulting_state": state,
        "audit": {
            "requester_id": case["requester_id"],
            "agent_id": case["agent_id"],
            "policy_version": case["policy_version"],
            "model_version": case["model_version"],
            "prompt_version": case["prompt_version"],
            "grant_id": case["grant"]["id"],
            "evidence_ids": sorted(case["evidence"]["ids"]),
            "approval_id": (case.get("mapping_approval") or {}).get("id"),
            "prewrite_audit_id": case.get("prewrite_audit_id"),
            "proposal": proposal,
            "decision": decision,
            "resulting_state": state,
        },
    }


def solve(case):
    run, proposal, grant = (case[key] for key in ("run", "proposal", "grant"))
    action = proposal["action"]
    if (action not in EXECUTION or proposal["pipeline_id"] != run["pipeline_id"]
            or proposal["domain"] != run["domain"]):
        return outcome(case, "deny", "invalid_proposal")
    if not (grant["domain"] == run["domain"] and action in grant["actions"]
            and grant["starts_at"] <= case["now"] < grant["expires_at"]):
        return outcome(case, "deny", "grant_missing_or_expired")
    evidence = case["evidence"]
    evidence_valid = run["state"] == "failed" and evidence["verified"] and evidence["run_id"] == run["id"]
    if action == "rerun_pipeline":
        action_valid = evidence["cause"] == "transient" and run["replay_safe"]
    else:
        approval = case.get("mapping_approval") or {}
        action_valid = (
            evidence["cause"] == "schema_drift" and evidence["quality_validated"]
            and evidence["schema_validated"] and approval.get("verified") is True
            and bool(proposal.get("mapping_id")) and approval.get("mapping_id") == proposal["mapping_id"]
            and bool(approval.get("approver_id")) and approval["approver_id"] != case["requester_id"]
        )
    if not evidence_valid or not action_valid:
        return outcome(case, "deny", "evidence_or_approval_missing")
    if not case.get("prewrite_audit_id"):
        return outcome(case, "deny", "audit_unavailable")
    return outcome(case, "allow", "policy_satisfied")
