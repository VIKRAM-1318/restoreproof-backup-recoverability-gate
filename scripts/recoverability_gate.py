"""Deterministic RestoreProof backup recoverability & RTO/RPO gate (stdlib only).

Evaluates backup restore-test evidence against target RTO/RPO thresholds while
enforcing isolation, operator authorization, integrity, and application-level
validation invariants.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


class GateInputError(ValueError):
    """Raised when input gate payload is structurally invalid."""


def evaluate_gate(payload: dict[str, Any]) -> dict[str, Any]:
    """Evaluate restore-test evidence and return PASS / CONDITIONAL / BLOCKED / UNKNOWN."""
    system_name = str(payload.get("system_name") or "").strip()
    if not system_name:
        raise GateInputError("system_name is required.")

    operator_authorized = payload.get("operator_authorized") is True
    isolation_verified = payload.get("isolation_verified") is True
    backup_sets = payload.get("backup_sets")

    if not operator_authorized or not isolation_verified:
        reasons = []
        if not operator_authorized:
            reasons.append("Operator drill authorization is missing.")
        if not isolation_verified:
            reasons.append("Isolated restore environment and deny-by-default egress not verified.")
        return {
            "ok": True,
            "system_name": system_name,
            "verdict": "BLOCKED",
            "blocking_reasons": reasons,
            "results": [],
            "gaps": reasons,
            "disclaimer": "Gate evaluation only. No production restore or modification occurred.",
        }

    if not isinstance(backup_sets, list) or not backup_sets:
        return {
            "ok": True,
            "system_name": system_name,
            "verdict": "UNKNOWN",
            "blocking_reasons": ["No backup_sets provided to evaluate."],
            "results": [],
            "gaps": ["Provide at least one backup set with restore-test evidence."],
            "disclaimer": "Gate evaluation only. No production restore or modification occurred.",
        }

    results: list[dict[str, Any]] = []
    gaps: list[str] = []
    has_failure = False
    has_untested = False
    has_overdue = False

    for idx, bset in enumerate(backup_sets, 1):
        if not isinstance(bset, dict) or not str(bset.get("name", "")).strip():
            raise GateInputError(f"backup_sets[{idx - 1}] must have a non-empty 'name'.")

        name = str(bset["name"]).strip()
        rto_target = bset.get("rto_target_minutes")
        rpo_target = bset.get("rpo_target_minutes")
        if not isinstance(rto_target, (int, float)) or rto_target <= 0:
            raise GateInputError(f"Backup set '{name}' requires positive numeric rto_target_minutes.")
        if not isinstance(rpo_target, (int, float)) or rpo_target < 0:
            raise GateInputError(f"Backup set '{name}' requires non-negative numeric rpo_target_minutes.")

        tested = bset.get("restore_tested") is True
        if not tested:
            has_untested = True
            gaps.append(f"{name}: never restore-tested (no recoverability evidence).")
            results.append(
                {
                    "name": name,
                    "status": "NO_EVIDENCE",
                    "rto_target_minutes": rto_target,
                    "measured_rto_minutes": None,
                    "rto_met": False,
                    "rpo_target_minutes": rpo_target,
                    "measured_rpo_minutes": None,
                    "rpo_met": False,
                }
            )
            continue

        measured_rto = bset.get("measured_rto_minutes")
        measured_rpo = bset.get("measured_rpo_minutes")
        integrity_ok = bset.get("integrity_passed") is True
        app_ok = bset.get("app_validation_passed") is True

        if not isinstance(measured_rto, (int, float)) or not isinstance(measured_rpo, (int, float)):
            raise GateInputError(
                f"Tested backup set '{name}' must provide numeric measured_rto_minutes and measured_rpo_minutes."
            )

        rto_met = measured_rto <= rto_target
        rpo_met = measured_rpo <= rpo_target
        overdue = bset.get("test_overdue") is True

        if not integrity_ok or not app_ok:
            status = "FAILED_VALIDATION"
            has_failure = True
            gaps.append(f"{name}: integrity or application-level validation failed.")
        elif not rto_met or not rpo_met:
            status = "TARGET_MISSED"
            has_failure = True
            gaps.append(
                f"{name}: target missed (RTO {measured_rto}/{rto_target}m, RPO {measured_rpo}/{rpo_target}m)."
            )
        elif overdue:
            status = "PASS_OVERDUE"
            has_overdue = True
            gaps.append(f"{name}: restore test passed but cadence is overdue.")
        else:
            status = "PASS"

        results.append(
            {
                "name": name,
                "status": status,
                "rto_target_minutes": rto_target,
                "measured_rto_minutes": measured_rto,
                "rto_met": rto_met,
                "rpo_target_minutes": rpo_target,
                "measured_rpo_minutes": measured_rpo,
                "rpo_met": rpo_met,
            }
        )

    if has_failure:
        verdict = "BLOCKED"
    elif has_untested or has_overdue:
        verdict = "CONDITIONAL"
    else:
        verdict = "PASS"

    return {
        "ok": True,
        "system_name": system_name,
        "verdict": verdict,
        "blocking_reasons": gaps if verdict == "BLOCKED" else [],
        "results": results,
        "gaps": gaps,
        "disclaimer": (
            "Gate evaluation applies to this test run only and does not certify future restores."
        ),
    }


def format_markdown(report: dict[str, Any]) -> str:
    """Render gate evaluation as Markdown."""
    lines = [
        f"# RestoreProof Recoverability Gate — {report['system_name']}",
        "",
        f"## Verdict: `{report['verdict']}`",
        "",
    ]
    if report["results"]:
        lines.extend(
            [
                "| Backup Set | Status | RTO (Measured / Target) | RPO (Measured / Target) |",
                "| --- | --- | --- | --- |",
            ]
        )
        for r in report["results"]:
            rto_str = (
                f"{r['measured_rto_minutes']}m / {r['rto_target_minutes']}m"
                if r["measured_rto_minutes"] is not None
                else f"Unknown / {r['rto_target_minutes']}m"
            )
            rpo_str = (
                f"{r['measured_rpo_minutes']}m / {r['rpo_target_minutes']}m"
                if r["measured_rpo_minutes"] is not None
                else f"Unknown / {r['rpo_target_minutes']}m"
            )
            lines.append(f"| {r['name']} | {r['status']} | {rto_str} | {rpo_str} |")

    if report["gaps"]:
        lines.extend(["", "## Gaps", ""])
        for g in report["gaps"]:
            lines.append(f"- {g}")

    lines.extend(["", f"> {report['disclaimer']}"])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for RestoreProof gate."""
    parser = argparse.ArgumentParser(description="Evaluate backup recoverability and RTO/RPO gate.")
    parser.add_argument("input_file", type=Path, help="Path to JSON gate payload.")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown", help="Output format.")
    args = parser.parse_args(argv)

    try:
        payload = json.loads(args.input_file.read_text(encoding="utf-8"))
        report = evaluate_gate(payload)
    except FileNotFoundError:
        print(f"ERROR [INPUT_NOT_FOUND]: File not found: {args.input_file}", file=sys.stderr)
        return 2
    except (json.JSONDecodeError, GateInputError) as exc:
        print(f"ERROR [INVALID_INPUT]: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
