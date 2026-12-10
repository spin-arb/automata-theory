# Coherent certificate publication

The [law](../../../library/laws/deferred-copy-publication-refinement.md) separates
certificate geometry, coherent publication, destination ownership and repair
readiness. [INVESTIGATION.md](INVESTIGATION.md) freezes the scope, sources and
accuracy rule; [report.json](report.json) records deterministic finite evidence.

Reproduce from the repository root with assertions enabled:

```sh
python3 research/composition-and-summaries/deferred-copy-publication/checker.py > /tmp/publication-report.json
diff -u research/composition-and-summaries/deferred-copy-publication/report.json /tmp/publication-report.json
```

This checker models sequentially consistent scalar events and unit-edge word
paths. It neither simulates a hardware memory model nor measures T115.
