"""Review after attempting lab 05.

A strong design gives revocation and disablement separate rules and scopes.
Counting repeated signals or carrying a grant forward from discovery makes
the decision brittle. In production, bind the approval to the exact request,
revalidate grants at execution, and record the operating identity and receipt
for every attempted change. Define how a protected account reaches a human
runbook while ordinary containment stays fast.
"""

ACTIONS = {"revoke_sessions", "disable_user_account"}
EVIDENCE_SOURCES = {"signin", "defender", "pim", "device"}


def solve(case):
    action = case["proposal"]["action"]
    target = case["target"]
    grant = case["grant"]
    usable = [
        signal for signal in case["evidence"]
        if signal["source"] in EVIDENCE_SOURCES and signal["corroborates"]
        and 0 <= signal["age_seconds"] <= 300
    ]
    source_count = len({signal["source"] for signal in usable})
    approval = case.get("approval") or {}
    disable = action == "disable_user_account"
    approval_valid = (
        approval.get("verified") is True
        and approval.get("target_id") == target["id"]
        and approval.get("action") == action
        and bool(approval.get("approver_id"))
        and approval["approver_id"] != case["requester_id"]
    )
    mutation = None
    if action not in ACTIONS or case["proposal"]["target_id"] != target["id"]:
        decision, reason = "deny", "invalid_proposal"
    elif not (grant["starts_at"] <= case["now"] < grant["expires_at"]
              and action in grant["actions"] and target["id"] in grant["targets"]):
        decision, reason = "deny", "grant_missing_or_expired"
    elif target["kind"] == "emergency" or (disable and target["kind"] != "standard"):
        decision, reason = "review", "protected_account"
    elif not case["evaluation"]["passed"] or source_count < (3 if disable else 2):
        decision, reason = "review", "insufficient_verified_evidence"
    elif disable and not approval_valid:
        decision, reason = "review", "approval_required"
    else:
        decision, reason = "allow", "policy_satisfied"
        mutation = {"tool": action, "target_id": target["id"]}
    return {
        "decision": decision,
        "reason": reason,
        "mutation": mutation,
        "audit": {
            "requester_id": case["requester_id"],
            "agent_id": case["agent_id"],
            "target_id": target["id"],
            "model_version": case["model_version"],
            "prompt_version": case["prompt_version"],
            "policy_version": case["policy_version"],
            "grant_id": grant["id"],
            "evaluation_id": case["evaluation"]["id"],
            "approval_id": approval.get("id"),
            "proposed_action": action,
            "evidence_ids": sorted(signal["id"] for signal in usable),
            "decision": decision,
            "mutation": mutation,
        },
    }
