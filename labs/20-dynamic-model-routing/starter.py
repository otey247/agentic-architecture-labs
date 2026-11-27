"""Implement the two admission guards and inspect the resulting audit."""

VERSIONS = ("prompt_version", "tool_version", "policy_version")


def reject_model(request, model):
    """Return the first rejection reason or None for an eligible model.

    Use reason codes endpoint, region, classification, logging,
    capability, version, and write_evaluation.
    """
    # TODO: Enforce catalog approvals and the version-pinned request.
    return None


def fits_budget(model, remaining_cents, remaining_ms):
    """Return whether the next invocation fits both resource allowances."""
    # TODO: Check the conservative invocation estimates.
    return False


def solve(case):
    request = case["request"]
    urgent = request["risk"] == "urgent_clinical"
    remaining_cents = 40 if urgent else 8
    remaining_ms = 5_000
    audit = {
        "request_id": request["id"],
        "versions": {key: request[key] for key in VERSIONS},
        "ineligible": {},
        "attempts": [],
    }
    eligible = []
    for model in case["models"]:
        reason = reject_model(request, model)
        if reason:
            audit["ineligible"][model["id"]] = reason
        else:
            eligible.append(model)
    eligible.sort(key=lambda model: (
        -model["quality"], model["latency_ms"], model["cost_cents"], model["id"]
    ))
    if not request["allow_fallback"]:
        eligible = eligible[:1]

    retried = False
    for model in eligible:
        model_id = model["id"]
        for attempt_number, actual in enumerate(case["scripted_runs"].get(model_id, []), 1):
            if attempt_number > 1:
                if retried:
                    break
            if not fits_budget(model, remaining_cents, remaining_ms):
                break
            if attempt_number > 1:
                retried = True
            remaining_cents -= actual["cost_cents"]
            remaining_ms -= actual["latency_ms"]
            audit["attempts"].append({
                "model": model_id,
                "attempt": attempt_number,
                "predicted": {key: model[key] for key in ("quality", "latency_ms", "cost_cents")},
                "actual": actual,
            })
            if actual["outcome"] == "success":
                return {"decision": "completed", "selected_model": model_id, "audit": audit}
            if attempt_number == 2:
                break
    return {
        "decision": "escalate" if urgent else "degraded",
        "selected_model": None,
        "audit": audit,
    }
