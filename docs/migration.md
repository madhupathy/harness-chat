# Consolidation provenance — 2026-12-10
The migration candidate uses the portal branch as its base and imports source, tests and component docs from the following immutable snapshots:
| Repository | Snapshot |
| --- | --- |
| madhupathy/harness-chat | 2550baf356122c68e73b805de5192622928dac56 (feature/benchmark-portal) |
| madhupathy/harness-profiler | 6ee926f1d672ff3d530fbc3596be94601e4555c2 (main) |
| madhupathy/harness-runtime | 375a27d3ab90331426a039f26731c2cc881d0eaa (main) |
| madhupathy/harness-benchmark | a8ad8d2c5cfe779ca6b7a1075c43c9ead0e650b6 (feature/harnessbench-preview) |
Legacy docs are historical; root README, architecture and security take precedence. One setuptools distribution exposes existing CLI entrypoints and four namespaces; Docker no longer fetches sibling repos. Manual-only CI avoids unattended runs. Original repositories and branches remain unchanged. No license or publication decision. Local GitHub network blocked; unified test and Docker validation not established. Do not merge until reviewed and validated. After validation, repository owner may rename harness-chat to harness-lab and archive legacy repositories, preserving history.
