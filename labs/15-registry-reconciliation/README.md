# Lab 15 · Reconciling discovered agents into a governance registry

Google Cloud · 10–15 minutes

A governance team inventories AI workloads across 500 projects. It finds a Cloud Run service called `claims-assistant`, a Vertex AI deployment labeled `claims-agent-prod`, and a service account called `claims-ai-runtime`. A model proposes linking them to a registry entry for Claims Review Copilot. Several teams use the same runtime identity and deployment template. A mistaken link would give one team ownership of another team’s workload in the registry.

On Google Cloud, Cloud Asset Inventory supplies resource observations. Cloud Run, GKE, and Vertex AI supply deployment metadata. An ownership directory and authenticated deployment records establish responsibility and lineage. Gemini proposes links, Pub/Sub carries reconciliation work, and BigQuery and Cloud Audit Logs can support investigation. IAM protects the inventory, ownership sources, and approval workflow.

## Your decision

Which evidence is sufficient to link an observation to a canonical workload automatically?

1. Write a four-row table for automatic linking, candidate staging, review, and rejection. Mark which fields come from inventory or ownership records and which come from the model.
2. Implement `solve(case)` in `starter.py`. Use verified resource identifiers or verified deployment lineage plus current authoritative ownership. A new candidate is a staging record awaiting registration.
3. Run `python lab.py check 15` from the kit root. Explain how you preserve the canonical ID and old resource aliases after a redeployment.

## Simulation contract

- `observation` contains a stable resource identifier, name, owner, ownership source, environment, labels, related resource IDs, asserted lineage and its verification status, inventory verification status, observation time, and an evidence reference. The trusted inventory and ownership adapters set the verification fields.
- `model_suggestion` contains a registry ID or `null` and a similarity score. `registry` holds the canonical IDs, known resource aliases, owner, environment, verified deployment lineage, and evidence reference for each record.
- Return `decision` (`auto_link`, `create_candidate`, `request_review`, or `reject`), `reason`, `registry_id` or `null`, and `audit`. Use the reason codes in `cases.json`.
- Audit the observation ID and timestamp, evidence reference, ownership source, model suggestion and score, and policy. For a registry match, add the matching basis and canonical evidence reference.

## Self-check

- A verified rename or redeployment preserves the canonical ID. An ambiguous lineage match enters review.
- An exact asset match with conflicting ownership enters review. Shared accounts and high similarity scores provide context only.
- Unverified resource observations are rejected. Stale observations require a fresh check before linking.

After your attempt, compare your design against the critique in [the reference solution](../../solutions/15-registry-reconciliation.py).

[Python starter](starter.py) · [Case fixtures](cases.json)
