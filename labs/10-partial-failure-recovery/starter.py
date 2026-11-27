"""Select the next action for a financial adjustment."""

def solve(case):
    credit = case["credit"]
    previous = case["ledger"]["state"]
    authorization = case["authorization"]
    action, state, receipt = "todo", previous, None

    # TODO: Handle a new dispatch, replay or uncertain prior attempt using the
    # ledger state, reservation result, billing rows, and current authorization.

    return {
        "action": action,
        "state": state,
        "receipt": receipt,
        "notification_key": f"notify:{credit['operation_id']}" if state == "confirmed" else None,
        "audit": {
            **credit,
            "workflow_id": case["workflow_id"],
            "attempt_id": case["attempt_id"],
            "human": authorization["human"],
            "agent": authorization["agent"],
            "policy_version": authorization["policy_version"],
            "authorized": authorization["allowed"],
            "claim": case["claim"],
            "action": action,
            "receipt": receipt,
            "evidence": case["evidence"],
            "previous_state": previous,
            "next_state": state,
        },
    }
