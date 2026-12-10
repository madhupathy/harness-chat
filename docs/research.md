# Research and experiment protocol
Use these primary references as inspiration, not proof that an optimization transfers to our workload:
- Harvey LAB: https://www.harvey.ai/blog/introducing-harveys-legal-agent-benchmark — realistic tasks, environments, artifacts, rubrics.
- Harness evolution: https://huggingface.co/spaces/joelniklaus/harness-optimization — iterative bounded experiments and promotion criteria.
- Mismanaged Geniuses: https://alexzhang13.github.io/blog/2026/mgh/ — test model-directed decomposition versus fixed scaffolds.
- Meta-Harness: https://arxiv.org/abs/2603.28052 ; https://yoonholee.com/meta-harness/ — retain history, search code variants and evaluate independently.
- Freehand: https://huggingface.co/papers/2612.02442 — minimal prompts, shell, mutable working context and resource feedback; compare rather than assume universal gains.
- Philipp Schmid talk: https://www.youtube.com/watch?v=AnUH-wLTizU — retest tool design when models change.
- Additional user-supplied video: https://www.youtube.com/watch?v=yZS9o1nhwBw — full recording not verified in prior review.
No new literature review performed for migration. Future daily updates must verify exact publication dates, methods, findings and limitations, and include links.
## Experiment template
Question; source; one proposed mechanism; pinned model/task/environment/verifier/configuration; randomized paired trials; hard budgets; independently verified quality and policy; full costs including failures/optimizer; uncertainty; held-out validation; decision and evidence. Report measured, hypothetical and unknown separately. No paid execution by default.
