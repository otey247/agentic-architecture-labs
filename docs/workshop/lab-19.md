# Lab 19 · Reconstruct a duplicate adjustment

**10–15 minutes · Azure · Trace and audit evidence**

Three customer-service agents handle a billing adjustment. A customer receives two adjustments. Your decision is which identifiers and events to carry across the workflow so an investigator can establish where the second effect came from.

Run the commands from the kit root. [Setup](../start.md)

## 1. Inspect and predict

```bash
python lab.py case 19 retry_duplicate
```

Find the two mutation attempts and their receipts. Predict the cause of the duplicate adjustment. Sketch how both attempts connect to one operation and mark which IDs change.

## 2. Build the reconstruction

Open `labs/19-reconstructing-agent-failure/starter.py` and complete `solve(case)`. Use the [lab brief](../labs/19-reconstructing-agent-failure.md) for the fixture contract. Apply the starter's field allowlists when building diagnostic spans and durable audit events. Then create a per-operation summary that keeps attempt IDs, confirmed receipts, and unknown attempts separate.

## 3. Verify the result

```bash
python lab.py run 19 retry_duplicate
python lab.py check 19
```

The named fixture should include this result.

```json
{
  "causes": ["tool_retry"],
  "duplicate_confirmed_operations": ["op-19"]
}
```

- Two distinct receipts flag `op-19` as a duplicate. Repeated delivery of the same receipt counts as one confirmed effect.
- Diagnostic spans contain only the permitted fields. Synthetic customer text is excluded, and critical audit events survive diagnostic sampling.
- The check reports `6/6 fixtures passed`.

## 4. Reflect and review

If the retry spans were sampled out, which retained audit events would let you establish whether both attempts changed the billing system?

```bash
python lab.py review 19
```

[Previous lab](lab-10.md) · [Workshop index](index.md)
