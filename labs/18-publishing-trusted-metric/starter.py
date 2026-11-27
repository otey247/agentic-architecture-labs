"""Complete the publication gate for Lab 18."""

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

    # TODO: Validate the registry slot and the evidence bindings.
    # TODO: Enforce strict source age and relative variance limits.
    # TODO: Require verified owner approval if the metric meaning changes.
    # TODO: Check for an audit receipt before publishing the new version.
    return result(case, "reject", "unimplemented")
