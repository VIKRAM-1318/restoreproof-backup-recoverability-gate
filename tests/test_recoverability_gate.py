"""Unit tests for scripts/recoverability_gate.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from recoverability_gate import evaluate_gate, main  # noqa: E402


def test_sample_gate_returns_conditional_for_untested_warehouse() -> None:
    payload = json.loads((ROOT / "examples" / "sample-gate-input.json").read_text(encoding="utf-8"))
    report = evaluate_gate(payload)

    assert report["verdict"] == "CONDITIONAL"
    assert len(report["results"]) == 3
    assert report["results"][1]["status"] == "NO_EVIDENCE"


def test_unisolated_environment_is_blocked() -> None:
    report = evaluate_gate(
        {
            "system_name": "Billing DB",
            "operator_authorized": True,
            "isolation_verified": False,
            "backup_sets": [],
        }
    )
    assert report["verdict"] == "BLOCKED"


def test_missed_rto_is_blocked() -> None:
    report = evaluate_gate(
        {
            "system_name": "Logistics DB",
            "operator_authorized": True,
            "isolation_verified": True,
            "backup_sets": [
                {
                    "name": "Main DB",
                    "restore_tested": True,
                    "rto_target_minutes": 60,
                    "measured_rto_minutes": 95,
                    "rpo_target_minutes": 15,
                    "measured_rpo_minutes": 10,
                    "integrity_passed": True,
                    "app_validation_passed": True,
                }
            ],
        }
    )
    assert report["verdict"] == "BLOCKED"
    assert report["results"][0]["status"] == "TARGET_MISSED"


def test_cli_json_and_missing_file() -> None:
    assert main([str(ROOT / "examples" / "sample-gate-input.json"), "--format", "json"]) == 0
    assert main([str(ROOT / "examples" / "missing.json")]) == 2
