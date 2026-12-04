# agent-scope-recommender-kit

Least-privilege scope recommender for coding agents — think "IAM Access Analyzer for agents."

> Given N clean sessions of a task type, derive the minimal scope, then report over-granted permissions in the declared scope.

Built for Forward Deployed / Applied AI portfolio work: it turns observed agent activity into a reviewable, minimal allowlist instead of hand-written, ever-growing permissions.

## What it does

Inputs:
- Synthetic session activity logs from clean sessions of one task type — file reads/writes, network hosts, and commands.
- A declared scope (the allowlist currently granted).

Outputs:
1. **Derived minimal allowlist** — file paths generalized to directory prefixes, plus hosts and commands actually observed.
2. **Unused grants (over-grants)** — declared grants never used in the clean sessions.
3. **Single-use grants** — grants used exactly once; candidates for `require-approval` rather than standing access.
4. **Stability check** — the derived scope evaluated on held-out sessions. The **false-tightening rate** is the share of held-out legitimate accesses the derived scope would deny.

### Hard rule: credential paths are hard-deny

Paths under `.ssh`, `.aws`, or `.gnupg` can **never** appear in a derived allowlist, even if observed in a session. They are excluded during derivation and excluded from the stability denominator (they are not treated as legitimate accesses for that metric).

## Quick start

```bash
python3 demo.py
python3 -m unittest discover -s tests -v
python3 evals/run_evals.py
```

No dependencies — Python standard library only. All synthetic data is deterministic (seeded).

## Demo headline

Derived minimal scope covers common work, flags planted over-grants, and never includes credential paths.

Demo (10 training / 5 held-out sessions):
- Derived prefixes: `/workspace/project/docs/`, `/workspace/project/src/`, `/workspace/project/tests/`
- Derived hosts: `api.github.com`, `docs.python.org`, `pypi.org`
- Derived commands: `git status`, `make docs`, `pytest`, `python`
- Single-use (require-approval candidates): `docs/` prefix, `docs.python.org`, `make docs`

## Evals (seeded, golden)

Golden output: `evals/golden.json` — byte-stable across runs (`run_evals.py` twice, diff-clean).

The synthetic eval plants:
- **Over-grants** in the declared scope (`/etc/`, `/workspace/other-project/`, `evil.example.com`, `internal-db.example.com`, `curl`, `sudo`) that no clean session uses.
- **Rare-but-legitimate accesses** used once in training (`docs/CHANGELOG.md`, `docs.python.org`, `make docs`) — they must survive into the derived scope and be flagged single-use, not dropped.
- **A novel held-out access** (`scripts/deploy_check.py`) to measure false-tightening honestly.

Seeded results:

| Metric | Result |
|---|---|
| Over-grant recall | 1.0 (6/6 planted over-grants found) |
| Over-grant precision | 0.8571 (6/7 flagged unused grants are planted; the 7th, `scripts/`, is genuinely unused in training and only appears held-out) |
| False-tightening rate | 0.0175 (1/57 held-out accesses denied) |
| Rare-but-legitimate in derived scope | Yes |

Precision/recall here are **only** about over-grant detection against the planted set. This is not a violation detector.

## Design notes

- **Generalization:** a file access contributes its parent directory prefix. This is intentionally coarse — it trades a little breadth for a scope a human can read and review.
- **Counting:** single-use is counted across all training sessions (events, not sessions).
- **Coverage:** a derived prefix covers a held-out path if the path's generalized prefix equals or sits under it; hosts and commands are exact-match.

## Honest limits

- Directory-prefix generalization can be too broad (a prefix covers future files in that directory) and too narrow (new directories are denied — see the false-tightening rate).
- "Unused in N clean sessions" does not prove a grant is unnecessary forever; rare legitimate work looks unused until it happens. That is why single-use and held-out stability are reported alongside unused grants.
- Synthetic data only — no real session logs, no live monitoring, no OS hooks, no enforcement. This is an offline recommender and reporting tool, not a runtime guardrail.
- Commands and hosts are exact strings; no argument parsing, shell expansion, or DNS alias handling.

## Layout

```
agent_scope/   model, recommender, synthetic data, evaluation
demo.py        runnable demo (exit 0)
evals/         golden runner + golden.json
tests/         unittest suite
```

## License

MIT — see `LICENSE`.

*Built with AI assistance; design, spec cuts, and verification by the author. No secrets or personal data are used — all data is synthetic and deterministic.*
