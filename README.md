# RestoreProof — Backup Recoverability Gate

Prove backups can actually be restored—in measured minutes/hours, not from "the backup job reported success". RestoreProof enforces isolated restore testing, dependency-ordered recovery, application-level validation, and measured RTO/RPO gate verdicts.

- **Agensi Listing:** https://agensi.io/skills/restoreproof-backup-recoverability-gate (Free)
- **License:** MIT — see [LICENSE](LICENSE)

---

## Project Overview

A backup job reporting success proves only that an artifact was written—not that a service can be recovered within its Recovery Time Objective (RTO) and Recovery Point Objective (RPO). This repository provides:

1. **A deterministic recoverability workflow (`SKILL.md`)** covering dependency-ordered recovery DAGs, isolated restore-target verification, application smoke tests, controlled failure injection, and adversarial verification.
2. **A zero-dependency Python RTO/RPO gate CLI (`scripts/recoverability_gate.py`)** that enforces operator authorization and isolation invariants, rejects untested backups (`NO_EVIDENCE`), compares measured RTO/RPO against targets, and emits rule-based verdicts (`PASS`, `CONDITIONAL`, `BLOCKED`, `UNKNOWN`).

---

## Key Features

- **Isolation & Authorization Gate:** Missing operator authorization or unverified restore-target isolation immediately triggers `BLOCKED`.
- **Measured RTO & RPO Evaluation:** Compares `measured_rto_minutes` and `measured_rpo_minutes` against targets; never infers recoverability from backup schedules.
- **Validation Enforcement:** Requires both `integrity_passed` and `app_validation_passed` to be `true` before a backup set can pass.
- **No-Evidence Discipline:** Untested backup sets are recorded as `NO_EVIDENCE` and downgrade the overall gate from `PASS` to `CONDITIONAL` (or `BLOCKED` on failures).

---

## Architecture & Gate Flow

```mermaid
flowchart TD
    A["Gate Input JSON (System, Auth, Isolation, Backup Sets)"] --> B{"Authorized & Isolated?"}
    B -- "No" --> C["Verdict: BLOCKED (Safety Invariant)"]
    B -- "Yes" --> D{"Backup Sets Present?"}
    D -- "No" --> E["Verdict: UNKNOWN"]
    D -- "Yes" --> F["Evaluate Each Backup Set"]
    F --> G{"Restore Tested?"}
    G -- "No" --> H["Status: NO_EVIDENCE -> CONDITIONAL"]
    G -- "Yes" --> I{"Integrity + App Checks + RTO/RPO Met?"}
    I -- "No" --> J["Status: FAILED / TARGET_MISSED -> BLOCKED"]
    I -- "Yes" --> K["Status: PASS (or PASS_OVERDUE -> CONDITIONAL)"]
```

---

## Recoverability Gate Dashboard Wireframe

```text
+----------------------------------------------------------------------------------+
| RESTOREPROOF GATE — Orders Platform (Postgres + Analytics Warehouse)             |
| Isolation: [ VERIFIED ]  |  Operator Auth: [ APPROVED ]  |  Verdict: CONDITIONAL |
+----------------------------------------------------------------------------------+
| Backup Set                   | Status       | RTO (Meas / Tgt) | RPO (Meas / Tgt)|
|------------------------------+--------------+------------------+-----------------|
| Orders database (Postgres)   | PASS_OVERDUE | 52m / 60m        | 11m / 15m       |
| Analytics warehouse snapshot | NO_EVIDENCE  | Unknown / 240m   | Unknown / 60m   |
| Application config           | PASS         | 4m / 15m         | 0m / 5m         |
+----------------------------------------------------------------------------------+
| OPEN GAPS                                                                        |
| - Orders database (Postgres): restore test passed but cadence is overdue         |
| - Analytics warehouse snapshot: never restore-tested (no recoverability proof)   |
+----------------------------------------------------------------------------------+
```

### Listing Visual

![RestoreProof Agensi listing](assets/proof-5-seven-free.png)

---

## Repository Structure

```text
restoreproof-backup-recoverability-gate/
├── SKILL.md                         # Recoverability workflow & adversarial checks
├── scripts/
│   └── recoverability_gate.py       # Zero-dependency RTO/RPO gate CLI
├── tests/
│   └── test_recoverability_gate.py  # Automated unit & CLI tests (pytest)
├── examples/
│   ├── sample-gate-input.json       # Fictional Orders + Warehouse sample payload
│   └── sample-output.md             # Worked recoverability gate example
├── assets/
│   └── proof-5-seven-free.png       # Agensi listing screenshot
├── CHANGELOG.md
├── LICENSE
└── README.md
```

---

## Setup & Usage

Requires **Python 3.10+** (standard library only for the CLI; `pytest` for running tests).

```powershell
git clone https://github.com/VIKRAM-1318/restoreproof-backup-recoverability-gate.git
cd restoreproof-backup-recoverability-gate
python scripts/recoverability_gate.py examples/sample-gate-input.json
```

Output structured JSON:

```powershell
python scripts/recoverability_gate.py examples/sample-gate-input.json --format json
```

---

## Testing & Verification

```powershell
python -m py_compile scripts/recoverability_gate.py tests/test_recoverability_gate.py
python -m pytest -v
```

---

## Security & Operational Limits

- **Test environment only:** Restore drills must run only in an isolated test environment with operator approval—never against production.
- **No future certification:** One passing test proves only that specific run; RTO and RPO must be re-measured on every scheduled drill.
- **No secrets in evidence:** Never store credentials, private keys, or raw personal data in gate payloads.

---

## License

MIT — see [LICENSE](LICENSE).
