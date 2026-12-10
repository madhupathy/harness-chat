# HarnessBench preview
Inspired by Harvey LAB's task/environment/deliverable/rubric structure. Six independently written synthetic enterprise tasks spanning reconciliation, operations, retrieval, workflow, access review and business analysis. All fixtures and criteria are public; this is a development suite, not hidden holdout evidence. Expected values are not materialized into the agent workspace, but are intentionally available in source for audit. Do not give a candidate access to the verifier during a trial.

## Protocol
1. Export versioned manifest: python -m harness_benchmark.public_suite --manifest
2. For each task and trial, create a fresh isolated workspace: python -m harness_benchmark.public_suite --task invoice-reconcile-v1 --workspace workspace-01
3. Run approved harness with instruction, fixture workspace and enforced resource budget (runner is external; this CLI does not enforce limits).
4. Copy only result.json through a trusted artifact boundary. Verify: python -m harness_benchmark.public_suite --task invoice-reconcile-v1 --artifact result.json
5. Record rubric results, model snapshot, harness source/config digest, environment digest, timing, usage, total known cost, failure reason and policy evidence. Pair candidate and incumbent on same task/trial/model/environment/verifier and retain all failures. Report pooled criterion rate and all-pass separately. Repeated trials and held-out tasks required for generalization claims.

## Roadmap
Increase realistic long-horizon tasks, independent expert review, artifact/rubric versioning, isolated runner, private holdout maintained outside proposer workspace, normalized result manifest and opt-in leaderboard. A public benchmark alone cannot establish enterprise safety or quality. No licensing decision or ranking yet.
Reference: https://www.harvey.ai/blog/introducing-harveys-legal-agent-benchmark
