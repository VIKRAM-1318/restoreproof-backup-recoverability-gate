# RestoreProof — Backup Recoverability Gate

**Prove your backups can actually be restored — in measured hours, not in 'the backup job said success'.**

- **Agensi:** https://agensi.io/skills/restoreproof-backup-recoverability-gate — Free — was $79, made free 30 Nov 2026
- **Version:** 1.1.0 (senior rework; was 1.0.0 in the live SKILL.md file)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

**GitHub:** [https://github.com/VIKRAM-1318/restoreproof-backup-recoverability-gate](https://github.com/VIKRAM-1318/restoreproof-backup-recoverability-gate)

## Who this is for

US SMB IT and DevOps teams, and SaaS founders who need to answer 'can we recover by Monday?' with a measured number, not a hope.

## What you get

A gated, evidence-first workflow that returns a verdict (PASS / CONDITIONAL / BLOCKED / UNKNOWN) with a findings table, the evidence behind each finding, and a concrete fix or next step for each one. Unknowns are marked UNKNOWN — never passed.

## Sample input

- Service inventory and RTO/RPO targets: RTO 4 hours, RPO 1 hour (fictional example)
- Backup catalog and policies: full backup set `BKUP-EXAMPLE-2026-11-20`, 120 GB (fictional)
- Dependency graph and key custody (fictional)
- Isolated restore environment (test only — never production)

## Sample output

*All times and counts below are fictional example values, not a real customer result.*

| Backup set | Restore time measured | RTO target | RTO met? | RPO target | RPO met? |
|---|---|---|---|---|---|
| `BKUP-EXAMPLE-2026-11-20` (full, 120 GB) | 3 h 40 min | 4 h | Yes | 1 h | Yes — last backup 35 min before cut-off |

The restore completed without manual intervention, the restored data passed its integrity check, and the measured restore time (3 h 40 min) sits inside the 4-hour RTO target, while the most recent backup point (35 minutes before the cut-off) sits inside the 1-hour RPO target.

**Verdict: PASS** — for this example backup set and this test run only. The verdict does not certify future restores; the next scheduled test must re-measure both targets, and any failed integrity check or missed target would block the gate.

## How to run it

1. Install the skill on Agensi and load SKILL.md in your agent.
2. Supply your own real inputs (see "Sample input" above for the shape).
3. Follow the workflow in SKILL.md in order; do not skip the evidence step.
4. Read the verdict, then the findings, then the fixes.

## Honest limits

- Restore tests run only in an isolated test environment, with operator approval. Never into production, never deleting production resources.
- One passing test does not certify future restores. RTO and RPO must be re-measured on every scheduled test.
- No restore evidence means no recoverability claim. Environment-specific tests do not guarantee every future recovery.

## Rework notes

See REWORK-NOTES.md for exactly what changed in this senior rework, and CHANGELOG.md for the version history. Price, slug, and core purpose are unchanged.
