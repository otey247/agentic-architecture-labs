"""Treat the crash window as an uncertain outcome and reconcile before release.

Reserve a unique dispute operation with a Cosmos DB conditional write and
persist the exact payload before dispatch. Disable transparent write retries
at the activity and client boundaries. Losing the reservation denies dispatch.
Reconciliation reads evidence and can confirm a previous post even after
write authority expires. Zero or conflicting receipts hold for reconciliation
or authorized manual resolution. An absent match supplies insufficient
evidence of failure. Persist the receipt and enqueue the notification with a
stable outbox key. The design trades automatic completion during ambiguous
failures for preventing duplicate financial writes.
"""


def solve(case):
    credit = case["credit"]
    previous = case["ledger"]["state"]
    authorization = case["authorization"]
    receipt = None

    if previous == "confirmed" and case["ledger"].get("receipt"):
        action, state = "use_confirmation", "confirmed"
        receipt = case["ledger"]["receipt"]
    elif previous != "new":
        matches = [
            row for row in case["billing_rows"]
            if all(row.get(field) == value for field, value in credit.items())
            and row.get("receipt")
        ]
        if len(matches) == 1:
            action, state, receipt = "reconcile_confirmed", "confirmed", matches[0]["receipt"]
        else:
            action, state = "hold_for_resolution", "unknown"
    elif not authorization["allowed"]:
        action, state = "deny_expired_authority", "new"
    elif not case["claim"]:
        action, state = "wait_for_owner", "new"
    else:
        action, state = "dispatch_once", "attempted"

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
