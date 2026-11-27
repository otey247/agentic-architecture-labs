"""Reference critique for Lab 18.

The gate separates source freshness and numerical reconciliation from owner
approval. Approval on the same proposal hash binds the semantics and the
SQL. In production, derive calculation evidence from a controlled execution
over immutable source snapshots and include its job ID and schema hashes.
Make registry insertion and publication visibility conditional on an
immutable audit receipt. A unique version and a write precondition prevent
concurrent publishers from overwriting the same record. Consumer pins
remain independently versioned.
"""

from decimal import Decimal

VARIANCE_LIMIT = Decimal("0.0025")
FRESHNESS_LIMIT_HOURS = 24


def variance_ratio(reconciliation):
    control = Decimal(reconciliation["control"])
    proposed = Decimal(reconciliation["proposed"])
    return abs(proposed - control) / abs(control) if control else None


def result(case, decision, reason, variance=None, approved_by=None):
    proposal = case["proposal"]
    return {
        "decision": decision,
        "reason": reason,
        "published_version": proposal["version"] if decision == "publish" else None,
        "dashboard_pins": dict(case["registry"]["dashboard_pins"]),
        "audit": {
            "metric_id": proposal["metric_id"],
            "proposal_hash": case["proposal_hash"],
            "proposed_version": proposal["version"],
            "source_versions": proposal["source_versions"],
            "lineage_refs": proposal["lineage_refs"],
            "exclusions": proposal["exclusions"],
            "model_version": proposal["model_version"],
            "prompt_version": proposal["prompt_version"],
            "control_ref": case["reconciliation"]["control_ref"],
            "compatibility_ref": case["compatibility"]["ref"],
            "variance_pct": f"{variance * 100:.4f}" if variance is not None else None,
            "approved_by": approved_by,
            "approval_ref": case["approval"]["ref"] if case["approval"] else None,
            "audit_committed": case["audit_committed"],
        },
    }


def solve(case):
    proposal, registry = case["proposal"], case["registry"]
    reconciliation = case["reconciliation"]
    proposal_hash = case["proposal_hash"]
    if proposal["metric_id"] != registry["metric_id"] or proposal["version"] in registry["versions"]:
        return result(case, "reject", "registry_conflict")
    if not reconciliation["signature_valid"] or reconciliation["proposal_hash"] != proposal_hash:
        return result(case, "reject", "untrusted_control")

    compatibility = case["compatibility"]
    if compatibility["proposal_hash"] != proposal_hash:
        return result(case, "reject", "untrusted_compatibility")

    sources = case["sources"]
    if not proposal["source_versions"] or not all(
        version in sources and 0 <= sources[version]["age_hours"] < FRESHNESS_LIMIT_HOURS
        for version in proposal["source_versions"]
    ):
        return result(case, "return_for_rework", "source_freshness")
    variance = variance_ratio(reconciliation)
    if variance is None or variance >= VARIANCE_LIMIT:
        return result(case, "return_for_rework", "variance", variance)

    owner = None
    if proposal["definition"] != registry["definition"] or compatibility["meaning_changed"]:
        approval = case["approval"]
        if approval is None:
            return result(case, "request_owner_review", "owner_required", variance)
        if (not approval["signature_valid"] or approval["principal"] != registry["owner"]
                or approval["proposal_hash"] != proposal_hash):
            return result(case, "reject", "invalid_owner_approval", variance)
        if approval["decision"] != "approve":
            return result(case, "reject", "owner_declined", variance, approval["principal"])
        owner = approval["principal"]

    if not case["audit_committed"]:
        return result(case, "return_for_rework", "audit_receipt_missing", variance, owner)
    return result(case, "publish", "controls_passed", variance, owner)
