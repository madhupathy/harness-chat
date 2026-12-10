# Harness Benchmark
Paired experiments for Harness Lab. Randomize variant order within each task/trial; preserve failed attempts and independently verify outcomes.

Clone harness-profiler alongside this repository. Install: `python -m pip install -e ../harness-profiler -e .`. Run `harness-benchmark --output scripted-runs.jsonl`. Then analyze with harness-profiler or harness-chat, using baseline structured and candidate batched.

The demo executes small deterministic arithmetic fixtures, not a model or Bash process. Timings are local Python timings. Token counts and cost are unknown. Do not use this demo to claim model savings. The runner accepts trusted Python executors, not untrusted submitted code. No production deployment.

## End-to-end runtime experiment
Clone harness-runtime and harness-chat alongside the benchmark and profiler. Install all four from their local directories (avoid resolving unverified packages from public indexes). From the common parent:
```sh
python -m pip install -e ./harness-profiler -e ./harness-runtime -e ./harness-chat -e ./harness-benchmark
harness-runtime-benchmark --output runtime-runs.jsonl
harness-agent runtime-runs.jsonl --baseline structured --candidate batched --action heatmap
```
Runs a real reference execution loop, package bindings, context budgeting, policy checks, local checkpoint writes and independent sum verification. The model policy and tasks are scripted; no LLM or Bash runs, no token or cost savings claim. Timing depends on machine and filesystem. The 12 fixtures x 3 repetitions x 2 variants yield 72 run records. Tests assume local sibling runtime and profiler.

## HarnessBench public preview
Six versioned synthetic enterprise tasks with fixture environments, artifact contracts and deterministic criteria. See docs/public-benchmark.md. Run `python -m harness_benchmark.public_suite --manifest` for the portable manifest. This is a public development suite, not a hidden holdout or real-model leaderboard.
