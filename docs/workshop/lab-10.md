# Lab 10 · Recover an uncertain financial write

**Azure · 10–15 minutes**

A utility workflow prepares a $1,200 credit on a $4,800 dispute. The billing system posts the credit, then the Azure Durable Functions activity crashes before the workflow records the result. The billing API supplies a searchable operation reference and has no idempotency key. A concurrent worker may be handling the same dispute, and the representative's authority can expire during a pause.

## Your decision

Choose what the workflow can do after an attempt ends without a confirmed outcome.

## Inspect and predict

Run these commands from the repository root.

```bash
python3 lab.py case 10 crash-after-commit
python3 lab.py case 10 empty-lookup
```

Compare the ledger state, current authorization, and billing rows. For each case, write down the next action you expect, whether a new credit is permitted, and what evidence would justify notifying the customer.

## Implement

Open `labs/10-partial-failure-recovery/starter.py` and complete `solve(case)` where the starter selects the action, next state, and receipt. Trace the boundary between claiming a first dispatch and inspecting the outcome of a previous dispatch. Use the existing output scaffold to preserve the evidence that supports your decision.

Inspect the remaining case IDs and contract as you work. [Lab 10 contract and self-check](../labs/10-partial-failure-recovery.md)

```bash
python3 lab.py cases 10
```

## Run and check

```bash
python3 lab.py run 10 crash-after-commit
python3 lab.py run 10 empty-lookup
python3 lab.py check 10
```

Read the JSON from each run. Compare its action, state, receipt, and notification key with your prediction. Use the first mismatch from the checker to find the decision branch that needs attention.

## Success criteria

- The first-dispatch cases require both current authority and a successful reservation for the worker.
- The recovery cases distinguish a definitive billing receipt from missing or conflicting evidence.
- Customer notification depends on recorded confirmation, and repeated confirmation uses the same notification key.
- The full check ends with the following summary.

```text
7/7 fixtures passed
```

??? note "Expected result after finding a matching receipt"

    ```json
    {
      "action": "reconcile_confirmed",
      "state": "confirmed",
      "receipt": "billing-credit-200"
    }
    ```

## Review your evidence

Which two records would let an investigator tell a second attempted billing write from a read that merely recovered the original receipt?

After your attempt, compare your design with the reference critique.

```bash
python3 lab.py review 10
```

[Previous · Lab 01](lab-01.md) · [Next · Lab 19](lab-19.md)
