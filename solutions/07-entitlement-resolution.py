"""Review after attempting lab 07.

A catalog-derived role and an explicit scope let you test the authorization
boundary. Treat peer roles as context because peers may hold accidental grants.
In production, apply separation-of-duties checks to inherited and eligible roles
as well as active assignments. Re-read effective access before assignment and
record the exact ticket, catalog, verification result, and assignment receipt.
"""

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
    ticket, proposal, grant = (case[key] for key in ("ticket", "proposal", "grant"))
    now, days = case["now_day"], proposal["requested_days"]
    remaining = ticket["expires_at_day"] - now
    if (not ticket["approved"] or remaining <= 0
            or proposal["subject_id"] != ticket["subject_id"] or proposal["scope"] != ticket["scope"]
            or type(days) is not int or days <= 0):
        return outcome(case, "deny", "invalid_request")
    function = proposal["function"]
    entry = case["catalog"]["entries"].get(function)
    if entry is None or function not in ticket["functions"]:
        return outcome(case, "deny", "function_not_allowed")
    assignment_type = entry["assignment_type"]
    if (grant["grantee_id"] != case["requester_id"] or grant["scope"] != ticket["scope"]
            or assignment_type not in grant["assignment_types"]
            or not grant["starts_at_day"] <= now < grant["expires_at_day"]):
        return outcome(case, "deny", "grant_missing_or_expired")
    if not case["evaluation"]["passed"]:
        return outcome(case, "deny", "evaluation_failed")
    if set(case["subject_roles"]).intersection(entry["conflicts"]):
        return outcome(case, "deny", "separation_of_duties")
    if not case.get("prewrite_audit_id"):
        return outcome(case, "deny", "audit_unavailable")
    assignment = {
        "tool": TOOL_FOR_TYPE[assignment_type],
        "subject_id": ticket["subject_id"],
        "scope": ticket["scope"],
        "role": entry["role"],
        "assignment_type": assignment_type,
        "duration_days": min(days, entry["max_days"], remaining),
    }
    return outcome(case, "allow", "policy_satisfied", assignment)
