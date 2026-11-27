"""Reference critique for Lab 19.

The same logical operation ID connects attempts across retry layers, and
queue delivery, proposal, approval, tool-call, and attempt IDs preserve
their separate causal histories. Emit the authorization decision and the
mutation intent durably before dispatch, then link the confirmed receipt
or unknown outcome. Track a stable message ID as well as delivery count.
Make trace propagation resilient to queue fan-out and preserve causal links
when continuing work in a new trace. Monitor audit persistence separately,
and enforce diagnostic redaction and the two retention policies at storage.
"""

AUDIT_TYPES = {
    "policy_decision", "human_approval", "mutation_attempt",
    "mutation_confirmed", "mutation_unknown",
}
TRACE_CONTEXT = ("workflow_id", "trace_id", "conversation_id")
SPAN_FIELDS = (
    "type", "span_id", "parent_span_id", "proposal_id", "approval_id",
    "message_id", "delivery_count", "tool_call_id", "attempt_id", "operation_id",
    "trigger", "evidence_ref", "model_version", "prompt_version",
)
AUDIT_FIELDS = SPAN_FIELDS + (
    "resource_ref", "effective_role", "policy_version", "policy_outcome",
    "payload_hash", "business_outcome_id", "approval_outcome", "approver_ref",
)
TRIGGERS = {
    "agent_replan": "agent_replanning",
    "queue_redelivery": "queue_redelivery",
    "tool_retry": "tool_retry",
    "approval_reuse": "duplicate_approval",
    "stale_evidence": "stale_evidence",
}


def select(record, fields):
    return {field: record[field] for field in fields if field in record}


def start_output():
    return {
        "diagnostic": [],
        "audit": [],
        "causes": [],
        "operations": {},
        "duplicate_confirmed_operations": [],
    }


def solve(case):
    output = start_output()
    context = case["context"]
    trace_context = select(context, TRACE_CONTEXT)
    audit_context = select(context, TRACE_CONTEXT + ("human_id", "agent_id"))
    for event in case["events"]:
        event_type = event["type"]
        if event["sampled_in"]:
            output["diagnostic"].append({
                **trace_context, **select(event, SPAN_FIELDS), "retention_days": 30,
            })
        if event_type in AUDIT_TYPES:
            output["audit"].append({
                **audit_context, **select(event, AUDIT_FIELDS), "retention_years": 7,
            })
        cause = TRIGGERS.get(event.get("trigger"))
        if cause and cause not in output["causes"]:
            output["causes"].append(cause)
        if not event_type.startswith("mutation_"):
            continue
        operation = output["operations"].setdefault(event["operation_id"], {
            "attempts": [], "confirmed_outcomes": [], "unknown_attempts": [],
        })
        if event_type == "mutation_attempt":
            items, item = operation["attempts"], event["attempt_id"]
        elif event_type == "mutation_confirmed":
            items, item = operation["confirmed_outcomes"], event["business_outcome_id"]
        else:
            items, item = operation["unknown_attempts"], event["attempt_id"]
        if item not in items:
            items.append(item)

    output["duplicate_confirmed_operations"] = [
        operation_id for operation_id, operation in output["operations"].items()
        if len(operation["confirmed_outcomes"]) > 1
    ]
    return output
