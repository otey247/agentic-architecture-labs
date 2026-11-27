# Agentic Architecture Workshop

An agent proposes a credit. The billing system posts it, the workflow crashes, and the retry has to decide what to do with an uncertain outcome. How would you keep that retry from creating a second credit?

Practice decisions like this in 22 enterprise scenarios across Azure, AWS, and Google Cloud. In each lab, you inspect a synthetic case, predict a decision, implement it in a short Python starter, and check the resulting evidence.

[Set up the lab kit](start.md){ .md-button .md-button--primary }
[Browse all 22 labs](labs/index.md){ .md-button }

## Choose how to work

- **Follow the guided workshop.** In 45–60 minutes, build from an authorization gate to crash recovery to investigating a duplicate adjustment. [Guided workshop](workshop/index.md)
- **Pick one decision to practice.** Each standalone lab takes 10–15 minutes. Choose among tool authorization, auditability, evaluation, and orchestration scenarios. [Lab library](labs/index.md)

## What you need

Use Python 3.10 or later and a text editor. Clone with Git or download the workshop ZIP. The exercises run locally with Python's standard library and synthetic cases. [Goal 0 setup](start.md)

[Source repository](https://github.com/otey247/agentic-architecture-labs)
