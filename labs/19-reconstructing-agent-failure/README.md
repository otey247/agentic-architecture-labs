# Lab 19 · Reconstructing a multi-agent failure

Azure · 10–15 minutes

Three customer-service agents classify a request, retrieve policy, and execute an approved billing adjustment. A customer receives two adjustments. Current telemetry has the model endpoint, latency, token use, and final response. The team cannot tell whether the second adjustment followed a new proposal, a queue redelivery, an adapter retry, approval reuse, or stale evidence. Diagnostic traces are retained for 30 days and required audit evidence for seven years.

## Decision

Design a contract that preserves execution provenance across service boundaries and distinguishes a write attempt from its confirmed business outcome.

1. Inspect `python lab.py case 19 retry_duplicate` from the kit root. Sketch a trace with spans for reasoning, retrieval, model calls, queue handoff, policy, approval, and tool execution. Draw two branches for an initial successful adjustment and a retry. Label the IDs that stay stable and those that change.
2. Complete `solve(case)` in `starter.py`. From the given workload events, emit a diagnostic trace, a separate durable audit stream, and a reconstruction by operation ID.
3. From the kit root, run `python lab.py check 19`. Explain which IDs you propagate over APIM and Service Bus and which evidence you persist before and after the write.

## Fixture contract

`context` holds the workflow, trace, conversation, human, and agent IDs. It contains only opaque references. `events` are ordered and have a type, span and parent IDs, and a `sampled_in` diagnostic flag. When relevant, they contain authoritative provenance fields from the queue, gateway, approval, and mutation records. Free text fields such as `customer_message` and `raw_result` are synthetic PII. The helper lists the permitted fields for each output.

Return `diagnostic`, `audit`, `causes`, `operations`, and `duplicate_confirmed_operations`. Preserve parent IDs and propagate the workflow, trace, and conversation IDs with the diagnostic spans that are sampled in. Emit all policy decisions, human approvals, and mutation attempts, confirmations, and unknown outcomes to the durable audit output, including those omitted from diagnostics. Correlate operations using the logical `operation_id`, preserve attempt IDs and unknown outcomes separately, and count distinct confirmed `business_outcome_id` values. An operation has duplicate confirmed effects when it has more than one distinct confirmed receipt. Build `causes` in first-evidence order from explicit event provenance, with each cause listed once. Use the fixture labels for provenance and the predefined audit and retention fields in the starter.

## Azure mapping

Instrument agent, model, tool, and Azure Functions work with OpenTelemetry and Application Insights. Propagate W3C Trace Context through API Management and Service Bus, with validated opaque workflow and business IDs in message properties. Keep redacted diagnostics in Application Insights or Log Analytics for 30 days and use a durable, access-controlled Azure audit store with seven-year retention for critical events. Store sensitive payloads separately and link them by protected references where necessary.

## Self-check

- A new proposal, queue delivery, tool call, and tool attempt each have an independently traceable ID.
- A sampled-out request retains its approval, policy result, and before- and after-write audit events.
- An unknown result stays separate from a confirmed receipt, including after a successful retry.
- Routine diagnostic fields expose opaque references and controlled status values.

[Python starter](starter.py) · [Case fixtures](cases.json)
