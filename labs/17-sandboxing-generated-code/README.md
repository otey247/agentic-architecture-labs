# Lab 17 · Sandboxing agent-generated code

AWS · 10–15 minutes

An analyst asks an Amazon Bedrock agent to compare churn segments for North America and produce a reusable notebook. The analyst has access to North American data. The generated notebook is untrusted. An ephemeral worker needs Athena, selected S3 prefixes, and one output location. It has no public egress and has a per-run ceiling of 15 minutes, 4 vCPUs, 8 GiB of memory, and an estimated USD 2. The fixtures represent proposed actions as inert descriptors.

## Decision

Design the `ExecutionGrant` that a trusted execution service issues after checking the analyst's current entitlements. Decide which controls bind the grant at issuance, at each access, and before releasing the notebook.

1. Sketch the grant issuer, worker, data plane, and audit sink. Identify which identity checks each boundary makes.
2. Inspect the baseline with `python lab.py case 17 authorized_run` from the kit root. Complete `solve(case)` in `starter.py` to gate issuance, evaluate the requested actions, and gate release.
3. From the kit root, run `python lab.py check 17`. Explain what would prevent a previously issued grant from authorizing a different worker or a later run.

## Fixture contract

`request` contains the human, agent, run ID, data scopes, allowed actions, network endpoints, artifact scope, resource limits, and requested expiry. `policy` is trusted current policy with the same control fields, a version hash, and a maximum grant lease. Times are integer seconds on a simulated clock. The path-like values are exact fixture scope IDs for approved prefixes. The requested output scope is distinct from data scopes. The `worker_run_id` represents a trusted run binding. Each action has an `action`, `scope`, `endpoint`, and trusted observed time `at_s` in seconds. `evidence` carries hashes and input versions, and `audit_committed` is the durable sink's receipt.

Return `decision`, `reason`, `grant`, and `audit`. Decisions are `reject_grant`, `deny_action`, `hold_output`, and `release`. Use null when no grant was issued. The audit records the run and actor identities, policy hash, evidence, and `actions` checked so far. Grant fields mirror the authorized request plus the policy hash. Action outcomes include the action, scope, endpoint, and `decision`. Use the fixture reason codes as the public interface. Treat a lease ending at second N as already expired at second N. A synthetic denial stops the run. Release requires an authorized artifact write, complete evidence, and a durable receipt.

## AWS mapping

Use Step Functions to start an ephemeral ECS Fargate worker with a narrowly scoped task role and to control its lifetime. A trusted execution service can broker resource calls under the grant, avoiding reliance on generated code to mediate permissions. Combine IAM, Lake Formation, Athena workgroup controls, and S3 and KMS policies for data access. Use private VPC endpoints and network policy for egress. Send AWS activity, trace IDs, and a protected grant and artifact manifest to durable audit storage. The code here models the authorization decisions in that design.

## Self-check

- Grant issuance rechecks current entitlements and resource ceilings before work starts.
- Each request is constrained by the run binding, lease, purpose, data scope, and private network policy.
- The audit receipt references exact code, dependency, input, and output versions before the analyst receives the artifact.

[Python starter](starter.py) · [Case fixtures](cases.json)
