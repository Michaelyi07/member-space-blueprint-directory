"""Acceptance tests for the deliverable bundle.

Every test maps to one acceptance-criteria threshold from the order; the
fail-closed behaviour of the hosting-module closed enum is exercised by
injecting a stray value in memory (no file is modified).

Run: python -m pytest tests/ -v
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import validator  # noqa: E402

EXPECTED_COLUMNS = validator.EXPECTED_COLUMNS
SWIMLANE_ORDER_NAMES = validator.SWIMLANE_ORDER_NAMES


def rows():
    _, records = validator.load_rows()
    return records


def report():
    return validator.build_checks()


def test_l1_domain_count_at_least_8():
    assert len({r["L1"] for r in rows()}) >= 8


def test_l3_process_count_at_least_40():
    assert len(rows()) >= 40


def test_no_empty_cells_in_any_entry():
    assert validator.check_empty_cells(rows()) == []


def test_column_schema_is_the_promised_11_columns():
    header, _ = validator.load_rows()
    assert header == EXPECTED_COLUMNS


def test_frequency_closed_enum():
    assert validator.check_frequency_enum(rows()) == []


def test_hosting_module_closed_enum():
    assert validator.check_hosting_enum(rows()) == []


def test_swimlane_value_closed_enum():
    assert validator.check_swimlane_enum(rows()) == []


def test_at_least_18_rows_flagged_yes():
    flagged = [r for r in rows() if r["swimlane_this_phase"] == "是"]
    assert len(flagged) >= 18


def test_all_18_order_processes_present_and_flagged():
    flagged_names = {r["process_name"] for r in rows() if r["swimlane_this_phase"] == "是"}
    assert set(SWIMLANE_ORDER_NAMES) <= flagged_names


def test_fail_closed_rejects_stray_hosting_module_with_row_id():
    stray = dict(rows()[0])
    stray["process_id"] = "STRAY-TEST"
    stray["hosting_module"] = "不存在的模块"
    rejected = validator.check_hosting_enum(rows() + [stray])
    assert "STRAY-TEST" in rejected


def test_fail_closed_accepts_offline_after_replacement():
    stray = dict(rows()[0])
    stray["process_id"] = "STRAY-TEST"
    stray["hosting_module"] = "线下"
    rejected = validator.check_hosting_enum(rows() + [stray])
    assert "STRAY-TEST" not in rejected


def test_blueprint_single_page():
    diagrams, _, _ = validator.parse_drawio()
    assert len(diagrams) == 1


def test_blueprint_has_6_chain_segments_and_4_support_domains():
    _, vertices, _ = validator.parse_drawio()
    labels = [v.get("value") or "" for v in vertices]
    chain = [n for n in validator.CHAIN_NAMES if any(n in lb for lb in labels)]
    support = [n for n in validator.SUPPORT_NAMES if any(n in lb for lb in labels)]
    assert chain == validator.CHAIN_NAMES
    assert support == validator.SUPPORT_NAMES


def test_blueprint_boxes_annotated_owner_and_module():
    _, vertices, _ = validator.parse_drawio()
    assert validator.box_annotation_violations(vertices) == []


def test_blueprint_chain_flow_arrows():
    _, vertices, edges = validator.parse_drawio()
    seg_ids = {v.get("id") for v in vertices if any(n in (v.get("value") or "") for n in validator.CHAIN_NAMES)}
    chain_edges = [e for e in edges if e.get("source") in seg_ids and e.get("target") in seg_ids]
    assert len(chain_edges) >= 5


def test_pass_fail_report_generated_and_all_pass():
    report_path = ROOT / "pass_fail_report.json"
    assert report_path.exists(), "run `python validator.py` to generate pass_fail_report.json"
    data = json.loads(report_path.read_text(encoding="utf-8"))
    assert data["all_pass"] is True
    assert all(c["result"] == "PASS" for c in data["checks"])
    check_ids = {c["check_id"] for c in data["checks"]}
    assert {"l1_domain_count", "l3_process_count", "empty_cell_count", "swimlane_18_verbatim",
            "hosting_module_enum_closed", "blueprint_chain_segments"} <= check_ids
