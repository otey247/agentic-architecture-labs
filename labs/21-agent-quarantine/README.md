# Lab 21 · Quarantine a misbehaving agent

**GCP · 10–15 minutes · Containment and forensic evidence**

A support agent on Vertex AI Agent Engine normally reads tickets, searches knowledge, and drafts replies. It begins requesting unrelated customer records, repeatedly calling denied tools, and trying to delegate to an unapproved agent. An anomaly model recommends containment. The gateway must stop new calls within 10 seconds of a confirmed critical violation while preserving the evidence and leaving other agents available.

## Your decision

Choose which evidence and authority can move an agent into a stricter state or restore its permissions.

1. Open `starter.py` and trace how a state maps to the simulated gateway, credential, queue, and evidence controls. Implement `transition` to select the next state and return the corresponding reason code.
2. Enforce the six states `active`, `restricted`, `quarantined`, `under_review`, `released`, and `terminated`. Treat model alerts as advisory. Check the event issuer, current state, and forensic bundle for review and approval events. Require an approved grant and completed deterministic checks to release.
3. Run `python lab.py check 21` from the kit root. Inspect the controls after quarantine and release. Record which system enforces each control and where the audit record shows who authorized the change.

## Contract

`case` contains the agent ID, current state, approvable review bundle, and an `event` with an authenticated source and issuer ID, type, evidence reference, and timestamps. A confirmed critical event supplies the destination reference for the forensic bundle. Reviewer approval is bound to the agent and sealed evidence bundle. A release grant contains the exact versions, scopes, and workflow IDs the reviewer approved. The fixture's `checks_passed` comes from the review service after it verifies the grant against the signed review and approved deployment configuration.

`solve(case)` returns the resulting `state`, a `reason`, scoped `controls`, and an `audit` record. Preserve transition source, evidence bundle, subject ID, action time, and approval reference. In the cloud design the bundle contains protected copies of workflow state, prompts, tool arguments and responses, delegated identities, and policy decisions. Investigators read it through a dedicated read-only grant.

In GCP, keep the per-agent state in Firestore and enforce it at the Cloud Run tool gateway on every call. Hold the affected Pub/Sub work and pause the agent's runs. Revoke agent-specific IAM grants and rotate any dedicated Secret Manager credentials. Keep the gateway deny in force during token expiration and IAM propagation. Record the transitions in Cloud Logging and correlate audit IDs with Cloud Audit Logs.

## Self-check

- Will cached tokens or queued work fail after the scoped gateway deny?
- Can an anomaly recommendation trigger permanent termination or permission restoration?
- Does the evidence bundle support investigation without granting live production credentials?
- After release, are only the reviewed versions, scopes, and workflow IDs admitted?

[Python starter](starter.py) · [Case fixtures](cases.json)
