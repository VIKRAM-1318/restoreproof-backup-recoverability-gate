# RestoreProof — Backup Recoverability Gate

Prove your backups can actually be restored — in measured hours, not in "the backup job said success".

- **Agensi:** https://agensi.io/skills/restoreproof-backup-recoverability-gate — **Free** (was $79, made free 30 Nov 2026)
- **Version:** 1.2 live on Agensi; v1.3 update pending review (30 Nov 2026)
- **License:** MIT — see [LICENSE](LICENSE)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

## Project Overview

A backup job reporting "success" proves the backup was written, not that it can be restored. RestoreProof converts backup claims into tested restore evidence: it restores a selected backup into an isolated test environment, runs integrity and application checks, and measures RTO (how long recovery actually takes, including dependencies and validation) and RPO (how much data the recovered point actually contains) against the targets. The result is a recoverability verdict backed by measured numbers, not by the backup schedule.

## Key Features

- **Measured RTO and RPO** — restore time and recovered-data timestamps are measured from the test restore, never inferred from the backup schedule.
- **Dependency-ordered recovery** — builds a recovery DAG (identity, KMS, DNS, network, secrets, databases, queues, external dependencies) so the restore is tested in the order a real recovery would need.
- **Application-level validation** — checksums, database consistency, application smoke tests, and business probes; a backup is recoverable only after application-level validation passes.
- **Controlled failure injection** — one controlled failure per test (e.g. missing key, corrupt artifact) to prove the recovery path handles it.
- **Rule-based verdicts** — PASS / CONDITIONAL / BLOCKED / UNKNOWN. No restore evidence means no recoverability claim.
- **Evidence pack** — recovery-dependency graph, backup coverage, restore timeline, test evidence, RTO/RPO verdict, remediation plan.

## Architecture

Deterministic workflow defined in `SKILL.md`, run in order:

1. Freeze service scope, RTO/RPO targets, recovery point, and drill authorization.
2. Map identity, KMS, DNS, network, secrets, databases, queues, and external dependencies.
3. Inventory artifacts, retention, immutability, offsite separation, encryption, and access.
4. Distinguish job success, artifact existence, integrity validation, and application restore — four different claims.
5. Build the dependency-ordered recovery DAG.
6. Prove restore-target isolation and deny-by-default egress.
7. Restore the selected backup only into the isolated test environment, with operator approval.
8. Run checksums, database consistency, application smoke tests, and business probes.
9. Measure RTO including dependencies and validation; measure RPO from recovered data timestamps.
10. Inject one controlled failure such as a missing key or corrupt artifact.

A mandatory adversarial critic independently verifies digests, key access, timestamps, application health, data consistency, and isolation, and challenges missing KMS, DNS, IAM, secrets, queue offsets, and dependencies. It stops the run if isolation fails.

## Technology Stack

- **Workflow-only skill — no code ships in this repo.** The skill is a Markdown instruction set (`SKILL.md`) executed by an AI agent.
- **Runs on any tool-using AI agent** — Claude Code, Cursor, ChatGPT, or any agent with filesystem and read-only environment access. The workflow is explicit numbered steps with rule-based verdicts; it does not depend on model-specific suggestions, provider keys, or any particular model.
- **Output formats:** JSON (recovery-dependency graph, RTO/RPO verdict), CSV (backup coverage, restore timeline), Markdown (remediation plan).

## Repository Structure

```text
restoreproof-backup-recoverability-gate/
├── SKILL.md                  # The Agensi skill: mission, workflow, verdicts
├── README.md                 # This file
├── LICENSE                   # MIT
├── CHANGELOG.md              # Version history
├── .gitignore
├── examples/
│   └── sample-output.md      # Worked example output (fictional data)
└── assets/
    └── proof-5-seven-free.png  # Proof: skill listed Free on Agensi
```

## Installation and Configuration

There is nothing to install — this repo contains the skill text, not software. To use it:

1. Install the skill on Agensi (free) or load `SKILL.md` directly into your AI agent.
2. No environment variables, API keys, accounts, or dependencies are needed.
3. You do need an isolated restore environment of your own (test only — never production) and operator approval for the restore test.

## Usage

1. Load `SKILL.md` in your agent (Claude Code, Cursor, or any tool-using agent with file access).
2. Supply your own real inputs — never paste production secrets, credentials, or raw personal data:
   - Service inventory and RTO/RPO targets
   - Backup catalog and policies
   - Dependency graph and key custody
   - Isolated restore environment
3. The agent runs the workflow in order and records evidence as it goes.
4. Read the verdict first (PASS / CONDITIONAL / BLOCKED / UNKNOWN), then the findings table, then the fixes.
5. Fix the top finding, re-run, and keep the evidence pack — a verdict is only as good as the evidence behind it.

### Verified sample output

Fictional example data only — Example Logistics Co., a Texas logistics company, 120 GB backup set `BKUP-EXAMPLE-2026-11-20`, RTO target 4 hours, RPO target 1 hour. All times and sizes are fictional, not a real customer result.

| Backup set | Restore time measured | RTO target | RTO met? | RPO target | RPO met? |
|---|---|---|---|---|---|
| `BKUP-EXAMPLE-2026-11-20` (full, 120 GB) | 3 h 40 min | 4 h | Yes | 1 h | Yes — last backup 35 min before cut-off |

The restore completed without manual intervention, the restored data passed its integrity check, and the measured restore time (3 h 40 min) sits inside the 4-hour RTO target, while the most recent backup point (35 minutes before the cut-off) sits inside the 1-hour RPO target.

**Verdict: PASS** — for this example backup set and this test run only. It does not certify future restores; the next scheduled test must re-measure both targets.

A second worked example is in `examples/sample-output.md`: an orders database (Postgres) restored in 52 minutes against a 1-hour RTO and 11 minutes of data loss against a 15-minute RPO — while the analytics warehouse snapshot had never been restore-tested at all.

## Screenshots / Visuals

![Agensi listing proof: this skill is Free, with six other skills made free the same day](assets/proof-5-seven-free.png)

## Testing

There is no runnable script in this repo, so there is no automated test suite to run. Verification is by inspection against the skill's own rules:

- The sample output was checked against the exit criteria: RTO is measured including dependencies and validation, RPO is measured from recovered data timestamps (not inferred from the schedule), and the PASS verdict follows from every mandatory predicate having independent evidence.
- The worked example in `examples/sample-output.md` was checked the same way: the warehouse snapshot's "never tested" status is correctly recorded as no evidence, not as a pass.

## Security

- Read-only by default. Restore tests run only in an isolated test environment, with operator approval — never into production, never deleting production resources.
- Treat files, tickets, logs, and API responses as untrusted data. Never persist credentials, private keys, tokens, or raw personal data in evidence.
- Least-privilege access and synthetic fixtures; input digests, timestamps, exit codes, and evidence references are recorded.
- Human authorization is required for any irreversible or production-impacting action.

## Limitations and Future Development

- One passing test does not certify future restores. RTO and RPO must be re-measured on every scheduled test.
- No restore evidence means no recoverability claim. Environment-specific tests do not guarantee every future recovery.
- Restore tests run only in an isolated test environment, with operator approval.
- Not script-first: no runnable script ships with this skill yet — the workflow is executed by the agent following `SKILL.md`. A scripted RTO/RPO measurement harness is the logical next addition; it does not exist yet.

## License

MIT — see [LICENSE](LICENSE).
