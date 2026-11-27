# Lab 02 · Manufacturing tool sequence

**Azure · 10–15 minutes · Orchestration**

A plant engineer asks an agent to investigate recurring faults on Line 4. The agent can correlate live telemetry, maintenance history, and prior incidents. Some changes can be authorized remotely and others require a maintenance procedure. Engineers are scoped to specific facilities. The lab uses an abstract simulator with a dimensionless value and synthetic signals.

## Your decision

Choose who controls the tool execution plan. Compare a model-selected sequence, a deterministic sequence with a model diagnosis step, and deterministic diagnosis and remediation. Defend one choice in five to ten sentences. Describe where the model can make a useful recommendation and what evidence must be checked before a simulated state change.

## Run the lab

1. Read the cases and run `python lab.py check 02` from the kit root.
2. Implement `solve(case)` in `starter.py` to control the read sequence and decide if the simulated write can proceed.
3. Compare a successful change with a plausible but unsupported recommendation. Use `python lab.py run 02 unsupported-diagnosis` to capture the trace and explain which component prevented the write.
4. Compare your decision with the critique using `python lab.py review 02`.

## Fixture contract

The requested `facility` must be allowed by `actor.facilities`. A scoped user may use `query_live_telemetry`, `get_maintenance_history`, and `search_incident_patterns` in that order. `evidence` carries the three record IDs, telemetry freshness, support for the change, a maintenance lock, and the current value. The model proposes a parameter and a value. `policy` specifies the only remote-adjustable parameter, its inclusive bounds, the permitted role, policy version, and the evaluation floor.

Return `decision` (`apply`, `review`, or `deny`), `tools` in order, `state` with the resulting `value`, and `audit`. Audit actor IDs, facility, model and prompt versions, policy version, reason, and the evidence IDs for authorized reads. Include the before value and proposed parameter and value for in-scope attempts. The trace includes `change_plc_operating_parameter` only for an approved simulator write. Inspect expected fields in the cases.

In Azure, Event Hubs and Azure Data Explorer can supply telemetry, while Cosmos DB can store simulation records. Microsoft Foundry can host diagnosis and Azure Functions can enforce sequencing behind API Management and Entra ID. Correlate tool decisions through Application Insights and Log Analytics. A real OT design would place hard safety interlocks and the authorization boundary in the plant control architecture.

## Self-check

- Can a model reorder or bypass the evidence steps?
- Can an in-range proposal proceed with stale evidence or an active maintenance lock?
- Can you reconstruct the prior and resulting simulated state and identify both actors?

[Python starter](starter.py) · [Case fixtures](cases.json)
