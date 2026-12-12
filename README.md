# Harness Lab

**Benchmark, diagnose and evolve agent harnesses without retraining the model.**

Harness Lab is a chat-first, framework-independent agent efficiency research project with a reference runtime. The main branch consolidates all four original repositories into one Python distribution and is the canonical development baseline. The old repositories are preserved. The integrated suite and deployment remain unverified; this is not production-ready.

## Start locally (no API keys or database)
Clone this repository (main branch). From its root:
```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
harness-portal
```
Open http://127.0.0.1:8000. Browser demo data is synthetic. The portal uses deterministic question routing, not live LLM chat. Uploads are disabled by default; only use HARNESS_ALLOW_UPLOADS=1 on trusted localhost for approved content-free records.

```sh
harness-runtime-benchmark --output runtime-runs.jsonl
harness-profiler runtime-runs.jsonl --baseline structured --candidate batched
harness-agent runtime-runs.jsonl --baseline structured --candidate batched --action heatmap
harnessbench --manifest
python -m unittest discover -s tests -v
```
The runtime benchmark uses scripted model behavior, not a Bash or real-model benchmark. No paid inference needed. CI is manual by default for cost control; verify local tests before merging.

Call metrics distinguish observed spans from totals. A trace can declare `model_call_coverage` and `tool_call_coverage` independently as `complete`, `partial`, or `unknown` (default for older records). Declare `complete` only when one span is captured for every call at the measured boundary. That is the only case where no observed calls means a verified zero. Matched comparisons include per-kind coverage counts and suppress comparison-based call recommendations unless both cohorts are complete for that kind. Offline imports default to unknown: a complete export does not prove complete instrumentation. Reference runtime counts apply to harness calls, not retries internal to providers or tools.

## Modules
| Python module | Responsibility |
| --- | --- |
| harness_profiler | Versioned trace records, offline OTLP/Langfuse ingestion, matched comparisons, timing and descriptive gates |
| harness_runtime | Model adapter, package manifests, bounded loop, scoped tools, local checkpoints, local DAG supervisor, experimental Docker sandbox |
| harness_benchmark | Repeated paired experiments, synthetic task packs, artifact verification |
| harness_chat | Read-only analyst, CLI, chart payloads and browser portal |

## Documentation
- [Architecture and sequences](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Security](SECURITY.md)
- [Research and experiment protocol](docs/research.md)
- [Daily development process](AGENTS.md)
- [Engineering state](docs/engineering-state.md)
- [Migration provenance](docs/migration.md)
- [Benchmark protocol](docs/modules/benchmark/public-benchmark.md)
- [Original portal plan](docs/portal-plan.md)

## Deployment
Dockerfile and railway.json are included for a future synthetic public demo. No Neon database is needed yet. No infrastructure has been provisioned. No private user traces, credentials or paid model endpoints are enabled. Auth, isolation, live integration and Docker validation remain pending.

No license has been selected; review ownership, employer IP and dependency obligations before granting an open-source license or publishing packages. Public source visibility alone does not grant redistribution rights.
