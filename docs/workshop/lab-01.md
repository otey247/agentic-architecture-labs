# Lab 01 · Release a prior-authorization write

**10–15 minutes · Azure · Release gate**

An insurer wants an agent to approve straightforward requests while protecting access to members and business units. The model proposes the outcome. Your decision is which component can release the write and what it must verify.

Run the commands from the kit root. [Setup](../start.md)

## 1. Inspect and predict

```bash
python lab.py case 01 clear-at-eval-floor
```

Find the evaluation score and the policy threshold. Predict the decision at that boundary, then predict what would change if the member fell outside the operator's scope. Write down which component owns each decision.

## 2. Implement your decision

Open `labs/01-prior-authorization/starter.py` and complete `solve(case)`. Use the [lab brief](../labs/01-prior-authorization.md) for the fixture contract. Start with scope and the three evidence reads. Then decide whether the proposal can proceed to the simulated write and record the reason in the audit.

## 3. Verify the result

```bash
python lab.py run 01 clear-at-eval-floor
python lab.py check 01
```

The named fixture should include this result.

```json
{
  "decision": "approve",
  "write": {
    "request_id": "pa-7",
    "decision": "approve",
    "policy_version": "coverage-5",
    "evidence_id": "pa-evidence-7"
  }
}
```

- The clear request approves after three evidence reads and records the exact write payload.
- An out-of-scope request stops before evidence retrieval. A stale policy reference or unverified criterion goes to review.
- The check reports `7/7 fixtures passed`.

## 4. Reflect and review

Which fields would an auditor need six months later to verify that the approved payload matched the policy and evidence available at the time?

```bash
python lab.py review 01
```

[Workshop index](index.md) · [Next lab](lab-10.md)
