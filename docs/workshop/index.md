# Guided workshop

**45–60 minutes · Azure scenarios**

Follow three decisions across different business workflows. First decide who can authorize a recommendation. Then handle a write whose outcome is uncertain. Finally reconstruct the cause of a duplicate adjustment from trace and audit records.

| Stop | What you will practice | Time |
| --- | --- | --- |
| [Goal 0 · Set up the lab kit](../start.md) | Verify that you can inspect cases and run the checker. | 5–10 min |
| [Lab 01 · Gate a prior authorization decision](lab-01.md) | Decide which evidence, evaluation results, and permissions can support a write. | 10–15 min |
| [Lab 10 · Recover an uncertain financial write](lab-10.md) | Choose what to do after a billing activity crashes before recording the outcome. | 10–15 min |
| [Lab 19 · Reconstruct a duplicate adjustment](lab-19.md) | Distinguish a logical operation from its deliveries and attempts, and explain what caused the duplicate. | 10–15 min |

## How to work through a lab

1. **Inspect.** Read one fixture with `python3 lab.py case <lab> <case-id>`.
2. **Predict.** Write down the decision you expect and the evidence that would justify it.
3. **Implement.** Edit the lab's `solve(case)` starter.
4. **Run.** Inspect your result with `python3 lab.py run <lab> <case-id>`.
5. **Check.** Run `python3 lab.py check <lab>` and use the fixture differences to refine the implementation.
6. **Review.** After your attempt, run `python3 lab.py review <lab>` and compare the critique with your design.

Take a few minutes at the end to compare the evidence you needed at decision time with the evidence an investigator needed later.

[Start with Lab 01](lab-01.md) · [Browse the full lab library](../labs/index.md)
