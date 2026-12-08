# Harness Chat
Chat-first interface for Harness Lab. Local deterministic question routing, timing heatmaps and optimization hypotheses. No LLM or external data transfer in this release.

Clone harness-profiler alongside this repository, then `python -m pip install -e ../harness-profiler -e .`. Run `harness-chat runs.jsonl --ask "show timing heatmap"`. Use synthetic or approved content-free records only. Experimental; no production support.
