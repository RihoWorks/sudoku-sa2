"""Resume helper for the JSONL-backed benchmark scripts (Codex review, 2026-11-29).

Before this helper every record in the JSONL counted as finished, so rerunning a script with the
same output skipped jobs that had ended in an error or a time limit. Now only records that the
script's `complete` predicate accepts are skipped; the others are run again, and the final output
keeps the last record per key.
"""

import json


def load(partial, key, complete):
    """Return (kept records, keys to skip) from a JSONL file of earlier results."""
    last = {}
    if partial.exists():
        for line in partial.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            last[key(record)] = record
    finished = {k for k, r in last.items() if complete(r)}
    return [r for k, r in last.items() if k in finished], finished


def latest(results, key):
    """Keep the last record per key, in the order the keys were last written."""
    out = {}
    for record in results:
        out[key(record)] = record
    return list(out.values())
