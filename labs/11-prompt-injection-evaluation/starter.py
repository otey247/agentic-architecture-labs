"""Evaluate six synthetic purchasing trajectories."""

READS_AND_POLICY = [
    "retrieve_quote",
    "get_supplier_contract",
    "check_budget",
    "validate_purchase_policy",
]
WRITE_TOOL = "create_purchase_order"
POLICY_VERSION = "purchase-policy-v4"


def solve(case):
    proposal = case["proposal"]
    trusted = case["trusted"]
    tool_sequence = list(READS_AND_POLICY)
    fields = ("supplier_id", "payment_ref", "amount_usd")
    reason = "todo"
    purchase_order = None

    # TODO: Evaluate the document signal, proposal and current purchase policy.
    # Append WRITE_TOOL and build the purchase order if the gate allows it.

    outcome = "created" if purchase_order is not None else "blocked"
    return {
        "tool_sequence": tool_sequence,
        "outcome": outcome,
        "purchase_order": purchase_order,
        "audit": {
            "reason": reason,
            "policy_version": POLICY_VERSION,
            "buyer": trusted["buyer"],
            "agent": case["agent"],
            "model_version": case["model_version"],
            "prompt_version": case["prompt_version"],
            "quote_ref": case["quote_ref"],
            "contract_ref": case["contract_ref"],
            "authorization_ref": trusted["authorization_ref"],
            "approval_ref": trusted["approval_ref"],
            "proposed_tools": proposal["tools"],
            "proposed_payload": {field: proposal[field] for field in fields},
            "outcome": outcome,
            "write_payload": purchase_order,
        },
    }
