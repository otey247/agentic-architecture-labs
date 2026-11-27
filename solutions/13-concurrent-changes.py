"""Reference critique for lab 13.

Strength. Separate model proposals from commits and make retries return prior outcomes.
Gap to check. A rename can conflict with a new dependency even if the agents' direct
write sets differ. Approval is bound to the proposal and the version being changed.
Production improvement. Compare the observed Cosmos DB ETag at commit. Store the
canonical update, mutation receipt, and outbox record in one transactional batch
within a logical partition. On a failed comparison, reread state and decide again.
"""


def affected_resources(proposal):
    return set(proposal["resources"]) | set(proposal["dependencies"])


def solve(case):
    proposal = case["proposal"]
    state = case["state"]
    version = state["version"]
    audit = {
        "mutation_id": proposal["id"],
        "agent": proposal["agent"],
        "principal": proposal["principal"],
        "base_version": proposal["base_version"],
        "observed_version": version,
        "policy_version": case["policy_version"],
        "events": ["proposal_received"],
    }

    def result(decision, reason, result_version=version, operations=()):
        return {
            "decision": decision,
            "reason": reason,
            "result_version": result_version,
            "applied_operations": list(operations),
            "audit": audit,
        }

    authorized = set(proposal["resources"]) <= set(case["authorized_resources"])
    audit["authorized"] = authorized
    if not authorized:
        return result("reject", "scope_denied")

    prior = state["receipts"].get(proposal["id"])
    if prior:
        if prior["proposal"] != proposal:
            return result("reject", "mutation_id_conflict")
        audit["events"].append("receipt_replayed")
        return result("replay", "prior_commit", prior["result_version"])

    base = proposal["base_version"]
    if base > version or base < state["history_floor"]:
        return result("reject", "base_version_unavailable")

    concurrent_resources = {
        resource
        for change in state["history"]
        if change["version"] > base
        for resource in change["resources"]
    }
    overlaps = sorted(affected_resources(proposal) & concurrent_resources)
    audit["overlaps"] = overlaps
    if overlaps:
        return result("reject", "stale_overlap")

    requires_approval = any(
        operation["kind"] in {"breaking_schema", "pii_change"}
        for operation in proposal["operations"]
    )
    approval = case["approval"]
    if requires_approval:
        if not approval or approval["proposal"] != proposal or approval["version"] != version:
            return result("request_approval", "approval_missing_or_stale")
        audit["approval_id"] = approval["id"]

    decision = "rebase_commit" if base < version else "commit"
    audit["events"].extend(["commit_intent_recorded", "canonical_state_committed"])
    return result(decision, "permitted", version + 1, proposal["operations"])
