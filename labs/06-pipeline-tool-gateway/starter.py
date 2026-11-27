"""Implement the gate before dispatching a synthetic claims pipeline write."""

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
    # TODO: Check shape, live grant, action policy and durable audit receipt.
    raise NotImplementedError("Implement the pipeline write policy")
