"""Complete the trace and audit projection for Lab 19."""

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

    # TODO: Project each event to diagnostic and durable audit outputs.
    # TODO: Recover causes from provenance and correlate attempts and receipts.
    # TODO: Identify logical operations with multiple distinct confirmations.
    return output
