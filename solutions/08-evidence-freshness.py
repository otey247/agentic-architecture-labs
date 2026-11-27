"""Review after attempting lab 08.

Shared version checks let you keep cache hits without finalizing on superseded
evidence. A timestamp-only design misses a newly committed report. A pinned
snapshot is reproducible and needs an explicit publication rule for later
revisions. In production, use conditional publication or the same transaction
boundary for validating and storing the recommendation, and test a revision
arriving between those steps.
"""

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
    portfolio = case["portfolio_id"]
    current, cached = case["current"], case["cached"]
    if (portfolio not in case["allowed_portfolios"]
            or any(row["portfolio_id"] != portfolio for row in [*current.values(), *cached.values()])):
        return outcome(case, "deny", "portfolio_forbidden")

    versions, refreshes = {}, []
    elapsed = case["elapsed_ms"]
    for kind, ttl in TTL_MS.items():
        latest, saved = current.get(kind), cached.get(kind)
        if latest is None or (saved is not None and (
                saved["version"] > latest["version"] or (
                    saved["version"] == latest["version"] and (
                        saved["finding"] != latest["finding"] or saved["id"] != latest["id"])))):
            return outcome(case, "review", "evidence_conflict")
        if saved is None or saved["version"] < latest["version"] or not 0 <= saved["age_ms"] <= ttl:
            if not 0 <= latest["age_ms"] <= ttl:
                return outcome(case, "review", "evidence_conflict")
            refreshes.append(kind)
            elapsed += latest["refresh_ms"]
        versions[kind] = {"id": latest["id"], "version": latest["version"]}

    if elapsed > DEADLINE_MS:
        return outcome(case, "review", "deadline_exceeded")
    if any(current[kind]["finding"] == "critical" for kind in TTL_MS):
        return outcome(case, "review", "risk_found", versions, refreshes)
    return outcome(case, "recommend_renewal", "evidence_valid", versions, refreshes)
