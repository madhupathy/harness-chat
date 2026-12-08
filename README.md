# Harness Chat
Chat-first interface for Harness Lab. Local deterministic question routing, timing heatmaps and optimization hypotheses. No LLM or external data transfer in this release.

Clone harness-profiler alongside this repository, then `python -m pip install -e ../harness-profiler -e .`. Run `harness-chat runs.jsonl --ask "show timing heatmap"`. Use synthetic or approved content-free records only. Experimental; no production support.

## Typed analysis agent
```sh
harness-agent runs.jsonl --baseline structured --candidate batched --action heatmap
harness-agent runs.jsonl --baseline structured --candidate batched --action recommend
```
Returns chart-ready JSON and evidence run IDs, with missing-phase coverage. For model-routed questions configure HARNESS_MODEL_URL (OpenAI-compatible base URL), HARNESS_MODEL_NAME and optionally HARNESS_MODEL_API_KEY, then run with --llm --ask "where is the bottleneck?". The model selects an allowlisted analysis action; deterministic code computes results. No raw traces are sent, but questions and variant labels are sent to the configured provider. Opt in only with approved data. Provider integration is mocked, not live-validated. No arbitrary code execution or visualization UI.
