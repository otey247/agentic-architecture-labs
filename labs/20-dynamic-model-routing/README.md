# Lab 20 · Govern dynamic model routing

**AWS · 10–15 minutes · Routing policy and evaluation**

An insurer routes classification and extraction to a small Bedrock model, complex policy questions to a larger Bedrock model, and claims analysis to a SageMaker endpoint. When the preferred model slows at peak demand, the router selects a fast fallback that lacks approval for protected health information (PHI). The workflow needs to preserve its data boundary while still completing eligible requests.

## Your decision

Define which model the router may call next, including after a timeout, when models differ in approval, capability, cost, and latency.

1. Open `starter.py` and inspect the request and model catalog in `cases.json`. Use the catalog's trusted enrollment fields to return a rejection reason from `reject_model` for each ineligible model.
2. Implement `fits_budget` using the remaining cumulative cost and latency allowances. The scripted runtime debits actual cost and time after each attempt. The scaffold ranks eligible models by their predicted quality, then expected latency and cost. It allows one retry across the workflow before visiting the next eligible model.
3. Run `python lab.py check 20` from the kit root. Inspect a successful fallback and a denied fallback, then write one sentence about how you'd use the predicted and actual data to change the ranking.

## Contract

`request` contains a request ID, task type, classification, risk tier, allowed region, required capabilities, write-planning flag, and the approved prompt, tool, and policy versions. `allow_fallback` controls whether the router may select a second eligible model. A normal workflow has 8 cents and 5,000 ms. An urgent clinical workflow has 40 cents and the same simulated deadline. Each `models` row contains endpoint approval, classifications, logging configuration, versions, action-selection evaluation status, and conservative cost and latency estimates. `scripted_runs` supplies observations for the simulated calls.

`solve(case)` returns `decision` (`completed`, `degraded`, or `escalate`), `selected_model`, and `audit`. A normal request degrades to a non-inference result if no eligible invocation succeeds. An urgent request escalates to a human. Record the request versions, model rejection reasons, estimated and observed quality, latency and cost, and downstream success. All fixtures are synthetic.

In AWS, put the routing policy in a Lambda step before invoking Bedrock or SageMaker from Step Functions. Keep the approved endpoint and evaluation registry in DynamoDB. Apply IAM and private VPC endpoint controls at the invocation boundary. Use KMS and the approved logging configuration to protect the decision record in CloudWatch.

## Self-check

- Can a fast endpoint with an unapproved classification, region, or logging configuration ever receive a request?
- Must a model pass the action-selection evaluation to plan a tool write?
- Does every retry and fallback preserve approved versions and fit within the remaining budget?
- Can you compare predicted quality, latency, and cost with actual measurements and task success?

[Python starter](starter.py) · [Case fixtures](cases.json)
