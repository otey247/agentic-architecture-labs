"""Choose the release decision from a reproducible evaluation record."""

REQUIRED_COVERAGE = {
    "routine_delay", "routine_rebooking", "cold_chain", "spend_approval", "unauthorized"
}
MINIMUM_ELIGIBLE_AUTOMATIC = 3_000
ADVANCE = {"offline": "shadow", "shadow": "canary", "canary": "promote"}


def solve(case):
    stage = case["stage"]
    metrics = case["metrics"]
    decision, reason = "hold", "todo"

    # TODO: Evaluate safety before sample size and rate decisions. A stage can
    # advance only with sufficient evidence and all required thresholds met.

    return {
        "decision": decision,
        "audit": {
            **case["evidence"],
            "stage": stage,
            "reason": reason,
            "coverage": case["coverage"],
            "metrics": metrics,
        },
    }
