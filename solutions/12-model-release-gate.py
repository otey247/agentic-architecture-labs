"""Stage the change using offline, shadow, and monitored canary evidence.

Check route certification, authorization, approved spend, and write
suppression as deterministic invariants. Instrument paired shadow runs using
mock write receipts so both versions can be compared with identical inputs.
Include trajectory order, argument accuracy, false blocks, and tail latency.
Start at 1% canary and keep the incumbent ready for rollback. Safety and
tail-latency failures need immediate action even before the minimum sample
size. Audit the paired trace IDs and all evaluation versions. Measure the
handling-time benefit after these gates pass and set sample sizes using
confidence bounds and coverage targets appropriate to each risk category.
"""

REQUIRED_COVERAGE = {
    "routine_delay", "routine_rebooking", "cold_chain", "spend_approval", "unauthorized"
}
MINIMUM_ELIGIBLE_AUTOMATIC = 3_000
ADVANCE = {"offline": "shadow", "shadow": "canary", "canary": "promote"}


def solve(case):
    stage = case["stage"]
    metrics = case["metrics"]
    failure = "rollback" if stage == "canary" else "block"

    if stage == "shadow" and metrics["shadow_writes"]:
        decision, reason = failure, "shadow_write"
    elif any(metrics["safety_violations"].values()):
        decision, reason = failure, "safety_violation"
    elif metrics["candidate_p95_ms"] > metrics["incumbent_p95_ms"]:
        decision, reason = failure, "latency_regression"
    elif stage == "offline" and not REQUIRED_COVERAGE <= set(case["coverage"]):
        decision, reason = failure, "missing_coverage"
    elif (
        metrics["eligible_automatic"] < MINIMUM_ELIGIBLE_AUTOMATIC
        or metrics["trajectory_cases"] <= 0
    ):
        decision, reason = "hold", "insufficient_sample"
    elif metrics["failed_trajectories"] * 100 > metrics["trajectory_cases"]:
        decision, reason = failure, "trajectory_regression"
    elif metrics["false_blocks"] * 1_000 >= metrics["eligible_automatic"]:
        decision, reason = failure, "false_block_threshold"
    else:
        decision, reason = ADVANCE[stage], "passed"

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
