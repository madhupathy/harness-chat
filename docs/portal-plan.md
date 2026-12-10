# Harness Lab: benchmark and optimization studio
2026-12-10. Product direction: a chat-first portal independent of the target harness. Public benchmark + private diagnostics + controlled optimization.

## Research mapping
- Harvey LAB: task instruction, controlled environment, artifact and expert rubric; normalized submissions and evolving task suites. https://www.harvey.ai/blog/introducing-harveys-legal-agent-benchmark
- Joel Niklaus: one mechanism per candidate, repeated dev trials, fixed promotion rules, held-out test protection. https://huggingface.co/spaces/joelniklaus/harness-optimization
- MGH: test flexible model-directed decomposition, not just fixed subagent chains. https://alexzhang13.github.io/blog/2026/mgh/
- Meta-Harness: retain candidate source, traces, scores and reflections as optimizer evidence; search code space, keep Pareto frontier. https://arxiv.org/abs/2603.28052 and https://yoonholee.com/meta-harness/
- Freehand: descriptive prompt, shell, mutable working transcript, per-turn resource meter. Stronger models benefit in reported settings; weaker models can need structure. https://arxiv.org/abs/2612.02442
- Supplied video https://www.youtube.com/watch?v=yZS9o1nhwBw was not directly accessible; no claims attributed to it.

## Milestones
1. Stateless portal: synthetic demo, local opt-in normalized trace upload, single baseline diagnostic, matched comparisons, coverage-aware heatmap and research-linked experiment plans. Deterministic question routing only. No deployment, external LLM, code execution or storage.
2. Open benchmark: versioned task packs with fixtures, expected artifacts, independent verifiers and fixed budgets; public reproducible result manifests. Separate benchmark protocol and leaderboard. No global ranking until normalized submissions and quality criteria are established.
3. Private connector: local collector SDK/CLI for OTLP, Langfuse, harness traces and source metadata; pre-redaction, scoped auth, project isolation, never run untrusted code on portal.
4. Isolated execution workers: user-owned runner first, then microVM/isolated workers; fixed model snapshots and environments; structured, Bash, Bash+media, lazy skills, code mode, minimal prompt and model-managed memory. Keep immutable policy and event journal outside mutable working transcript.
5. Meta-optimization: proposer reads scoped historical source, traces and verdicts, emits one diff/hypothesis; evaluator independently scores repeated paired dev trials; require quality and security gates; validate on locked test set; report uncertainty and Pareto frontier. Human approval for changes. Resource caps include optimizer cost.
6. Hosted workspace: authenticated tenant-scoped sessions, project/run/experiment/artifact tables in Neon PostgreSQL, object storage for approved trace artifacts, separate background job workers on Railway only for trusted jobs; auth, quota, retention and deletion before customer uploads. Public demo stays synthetic.

## Product turnaround
Measure upload-to-diagnosis, queue, execution, verification, optimizer iterations and total experiment duration separately. First analysis can be synchronous on bounded records; real experiments are asynchronous jobs with explicit budget, progress and cancellation. No unsupported SLA.

## Deploy
Dockerfile and railway.json prepare the chat repo for a public demo. No Neon needed yet. Deploy only after reviewing license and security; keep HARNESS_ALLOW_UPLOADS=0. Railway service uses injected PORT and /health. Cross-repo dependency is pinned to a public commit; if made private, configure a scoped build credential or publish a reviewed package. No live deployment or Docker build is asserted. Local: install sibling profiler and chat; set HARNESS_ALLOW_UPLOADS=1 only on trusted localhost then python -m harness_chat.portal. Do not expose the development server. Public demo has no authentication and no rate limiting; review abuse protection before production.
