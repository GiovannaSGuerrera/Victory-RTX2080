# RTX 2080 tuning switches

The source keeps the general defaults unless a run opts in through its
`VICTORY_*` environment variables. For a controlled RTX 2080 8 GB experiment,
set these values in the launcher for that run:

```text
VICTORY_PIPELINE_WAIT_MS=1000
VICTORY_PIPELINE_SMALL_FIRST=1
VICTORY_PIPELINE_BIG_WORKERS=4
VICTORY_STAGING_POOL_MB=512
```

These settings increase the per-frame pipeline wait budget, prioritize smaller
pipelines, allow four large-pipeline workers when small-first scheduling is
enabled, and retain up to 512 MB of staging buffers. They are experiment
settings, not validated performance improvements. Compare against the same
scene and cache state before adopting them as a profile.
