# Harness Lab unified architecture

## Product boundary
Harness Lab diagnoses and eventually optimizes external agent harnesses. The reference runtime is optional. The product should never require customers to adopt that runtime. Benchmarking and profiling are deterministic; model-generated hypotheses are not verified improvements.

## Current vs target
```mermaid
flowchart TD
  U[Developer / enterprise engineer] --> C[Browser chat / CLI]
  C --> A[Typed read-only analyst]
  A --> P[Profiler and matched comparator]
  T[Approved normalized JSONL] --> P
  L[Offline Langfuse / OTLP adapters] --> P
  B[Paired benchmark runner] --> P
  R[Reference runtime] --> B
  V[Independent verifier] --> B
  A --> H[Heatmaps and experiment hypotheses]
  H -. future .-> O[Bounded optimization proposer]
  O -. future .-> B
  X[External harness] -. future collector / runner .-> B
  N[Authenticated projects / Neon] -. future .-> C
```

## Dependency direction
harness_chat -> harness_profiler. harness_benchmark -> harness_profiler; optional reference-runtime integration -> harness_runtime. harness_runtime -> harness_profiler schema. Profiler has no reverse dependency. Retain four Python namespaces, one distribution and one repository. Do not add microservices without demonstrated need.

## Layered architecture
1. Experience: browser portal, CLI, chat questions, charts, evidence IDs; future authenticated MCP interface.
2. Intelligence: typed analysis, deterministic measurements, research-informed hypotheses; future proposer/search and bounded experiment planner.
3. Measurement: normalized Run/Span, offline OTLP/Langfuse, matched cohorts, phase interval unions, coverage, latency, tokens/cost per verified success; future causal/critical-path analysis and uncertainty.
4. Benchmark: public versioned task packs, fixture environment, deliverable contract, independent verifier, seeded repeated paired trials; future locked holdout and Pareto frontier.
5. Runtime: versioned package and capabilities, local DAG orchestration, model adapter, execution loop, context byte budget, tool authorization, local checkpoint lock, telemetry. Experimental Docker adapter.
6. Infrastructure: local CPU first; later Railway web/API, Neon metadata and isolated workers; artifact store only when justified.

## Sequence A — Diagnose an existing harness
```mermaid
sequenceDiagram
  participant U as User
  participant C as Portal / CLI
  participant I as Trace ingestion
  participant P as Profiler
  participant A as Analyst
  U->>C: Supply approved normalized traces or offline exports
  C->>I: Validate shape and scope
  I->>P: Run records + independent verification metadata
  P->>P: Check identity, matching, coverage and phase intervals
  A->>P: Compute comparison or baseline profile
  P-->>A: Metrics + evidence IDs + descriptive gate
  A-->>C: Heatmap and hypotheses
  C-->>U: Measured results, gaps and next experiment
```
Browser currently accepts normalized JSONL only (local opt-in); offline importers are CLI/library paths. A single baseline cannot prove improvement. Missing usage is unknown; overlapping phase durations are not critical path.

## Sequence B — Reference agent execution
```mermaid
sequenceDiagram
  participant S as Local supervisor
  participant R as Agent loop
  participant M as Model adapter
  participant P as Policy / capability registry
  participant K as Checkpoint
  participant T as Tool or sandbox
  participant V as Independent verifier
  S->>R: Versioned package and bounded task
  R->>K: Claim writer and check configuration
  loop Until complete or budget exhausted
    R->>R: Check context and resource budgets
    R->>K: Record inference attempt
    R->>M: Request next action
    M-->>R: Text or tool call
    alt Tool requested
      R->>P: Check bound capability and side-effect permission
      R->>K: Persist inflight intent
      R->>T: Execute approved action
      T-->>R: Observation (untrusted)
      R->>K: Persist result
    else Final output
      R->>K: Persist completion
    end
  end
  R->>V: Independent outcome check
  V-->>R: Verdict
  R-->>S: Result and measured trace
```
Checkpoint recovery refuses uncertain tool outcomes. Model adapter timeouts are not hard global cancellation; full JSON schema, scoped approvals, secrets broker, distributed durability and production isolation remain incomplete.

## Sequence C — Controlled harness evolution (target)
```mermaid
sequenceDiagram
  participant A as Optimization agent
  participant H as History
  participant B as Benchmark runner
  participant E as Independent verifier
  participant G as Promotion gate
  A->>H: Read scoped traces and prior experiments
  A->>A: Propose one bounded change
  A->>B: Candidate + pinned baseline + manifest
  B->>B: Repeated paired runs in isolated environments
  B->>E: Submit deliverable and policy evidence
  E-->>G: Quality and safety results
  B-->>G: Latency, cost, tokens and failures
  G-->>H: Record outcome, including rejected candidates
  G-->>A: Eligible or reject / insufficient evidence
```
Only promote after independent held-out testing, non-inferiority criteria, complete cost accounting and human approval. Do not let proposer see held-out answers. Track optimizer compute in total cost; never mutate security policies to optimize. Current implementation offers research-linked hypotheses and descriptive comparisons, not autonomous code evolution.

## Future deployment and trust boundary
One Railway web/API service and a Neon PostgreSQL database for authenticated project/run/experiment metadata only when required. Use separate user-owned or strongly isolated benchmark workers; never execute user-submitted code in the portal process. Private trace objects require scoped access, retention and deletion. Default public demo: synthetic, no upload, no provider keys. No deployment or resources created.
