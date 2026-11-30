# RestoreProof — sample output

> **This is an illustrative worked example, not a real customer result.** Names, dates and figures are fictional.

## Recoverability gate

- **System:** Orders database (Postgres) + analytics warehouse snapshot
- **RTO target:** 1 hour
- **RPO target:** 15 minutes
- **Gate date:** 2026-11-20

## Backup inventory

| Backup set | Schedule | Retention | Last success |
|---|---|---|---|
| Orders database | Nightly, 02:00 UTC | 30 days | 2026-11-19 |
| Analytics warehouse snapshot | Weekly, Sunday | 12 weeks | 2026-11-16 |
| Application config | On change | 90 days | 2026-11-18 |

## Restore-test results

| Backup set | Last restore test | Duration | Data loss | Result |
|---|---|---|---|---|
| Orders database | 2026-10-14 | 52 minutes | 11 minutes of transactions | ✅ Passed |
| Analytics warehouse snapshot | Never | — | — | ❌ Never tested |
| Application config | 2026-09-30 | 4 minutes | None | ✅ Passed |

## RTO / RPO vs. target

| Metric | Target | Measured | Status |
|---|---|---|---|
| RTO (orders database) | 1 hour | 52 minutes | ✅ Within target |
| RPO (orders database) | 15 minutes | 11 minutes | ✅ Within target |
| RTO (warehouse snapshot) | 4 hours | Unknown — never tested | ❌ No evidence |

## Gaps

1. **Warehouse snapshot never restore-tested** — run a test restore before the next DR review.
2. **Last orders-database restore test is 5 weeks old** — target is monthly; schedule the next test now.

## Verdict

**Recoverable with conditions.** The orders database restores within RTO and RPO targets, but the warehouse snapshot has no restore evidence and the last database test is overdue. Re-run the gate after the warehouse test restore.
