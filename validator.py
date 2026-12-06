"""Closed-enum validation and acceptance checks for the deliverable bundle.

Reads process_directory.xlsx + blueprint.drawio, produces pass_fail_report.json
(one row per acceptance threshold, result = PASS | FAIL). Exit code 1 if any FAIL.

Run: python validator.py
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).parent
XLSX = ROOT / "process_directory.xlsx"
DRAWIO = ROOT / "blueprint.drawio"
REPORT = ROOT / "pass_fail_report.json"

EXPECTED_COLUMNS = [
    "process_id", "process_name", "L1", "L2", "L3", "owner_role",
    "trigger_event", "frequency", "involved_roles", "hosting_module",
    "swimlane_this_phase",
]
FREQUENCY_ENUM = ["日", "周", "月", "年", "按需"]
HOSTING_MODULE_ENUM = [
    "会员数据中台与 CRM", "知识库与 SOP 工作台", "资源对接与商机流转",
    "招商业务员工作台", "微信小程序会员端", "官网", "管理驾驶舱",
    "AI 辅助工具", "线下",
]
SWIMLANE_ENUM = ["是", "否"]
SWIMLANE_ORDER_NAMES = [
    "入会", "续约", "退租与退出", "活动全流程", "商机撮合", "招商接待与参观",
    "报价审批", "房态变更", "签约后交接", "客服转人工", "员工离职交接",
    "会议室预订与计费", "访客登记与门禁", "账单与催缴", "SOP 编写审核发布",
    "创始人播客生产与转化", "AI 输出复核", "资源方入库审核",
]
CHAIN_NAMES = ["获客与招商", "入会与入驻", "会员服务与空间运营", "资源对接与商机", "活动与内容", "续约与退出"]
SUPPORT_NAMES = ["财务结算", "知识与 SOP 管理", "员工与岗位管理", "数据与系统管理"]


def load_rows(path=XLSX):
    wb = load_workbook(path, read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    header = [str(c).split("\n")[0].strip() for c in rows[0]]
    records = [dict(zip(header, r)) for r in rows[1:]]
    return header, records


def check_hosting_enum(records):
    """Fail-closed: any hosting_module outside the closed enum -> reject with row ids."""
    bad = [r["process_id"] for r in records if r["hosting_module"] not in HOSTING_MODULE_ENUM]
    return bad


def check_frequency_enum(records):
    return [r["process_id"] for r in records if r["frequency"] not in FREQUENCY_ENUM]


def check_swimlane_enum(records):
    return [r["process_id"] for r in records if r["swimlane_this_phase"] not in SWIMLANE_ENUM]


def check_empty_cells(records):
    bad = []
    for r in records:
        for col in EXPECTED_COLUMNS:
            v = r[col]
            if v is None or str(v).strip() == "":
                bad.append(f"{r['process_id']}.{col}")
    return bad


def parse_drawio(path=DRAWIO):
    root = ET.parse(path).getroot()
    diagrams = root.findall("diagram")
    cells = root.findall(".//mxCell")
    vertices = [c for c in cells if c.get("vertex") == "1"]
    edges = [c for c in cells if c.get("edge") == "1"]
    return diagrams, vertices, edges


def box_annotation_violations(vertices):
    bad = []
    for v in vertices:
        val = v.get("value") or ""
        if "主责岗位：" not in val or "承载模块：" not in val:
            continue
        for marker in ("主责岗位：", "承载模块："):
            content = val.split(marker, 1)[1].split("\n")[0].strip()
            if not content:
                bad.append(v.get("id"))
    return bad


def build_checks():
    checks = []

    def add(cid, expected, actual, ok):
        checks.append({"check_id": cid, "expected": expected, "actual": actual,
                       "result": "PASS" if ok else "FAIL"})

    diagrams, vertices, edges = parse_drawio()
    add("blueprint_single_page", "diagram count = 1", f"diagram count = {len(diagrams)}", len(diagrams) == 1)

    labels = [v.get("value") or "" for v in vertices]
    chain_found = [n for n in CHAIN_NAMES if any(n in lb for lb in labels)]
    support_found = [n for n in SUPPORT_NAMES if any(n in lb for lb in labels)]
    add("blueprint_chain_segments", f"6 verbatim segments {CHAIN_NAMES}",
        f"{len(chain_found)} found: {chain_found}",
        len(chain_found) == 6 and chain_found == CHAIN_NAMES)
    add("blueprint_support_domains", f"4 verbatim domains {SUPPORT_NAMES}",
        f"{len(support_found)} found: {support_found}",
        len(support_found) == 4 and support_found == SUPPORT_NAMES)

    annotated = [v for v in vertices if "主责岗位：" in (v.get("value") or "") and "承载模块：" in (v.get("value") or "")]
    viol = box_annotation_violations(vertices)
    add("blueprint_owner_module_annotation", "0 boxes with blank owner/module annotation",
        f"{len(annotated)} annotated boxes, {len(viol)} blank violations", len(viol) == 0)

    seg_ids = {v.get("id") for v in vertices if any(n in (v.get("value") or "") for n in CHAIN_NAMES)}
    chain_edges = [e for e in edges if e.get("source") in seg_ids and e.get("target") in seg_ids]
    add("blueprint_chain_flow", ">= 5 arrows chaining the 6 segments in order",
        f"{len(chain_edges)} chain arrows", len(chain_edges) >= 5)

    header, records = load_rows()
    add("catalog_columns", f"11 columns verbatim {EXPECTED_COLUMNS}",
        f"{header}", header == EXPECTED_COLUMNS)

    l1_set = {r["L1"] for r in records}
    add("l1_domain_count", "distinct L1 >= 8", f"distinct L1 = {len(l1_set)}: {sorted(l1_set)}", len(l1_set) >= 8)

    add("l3_process_count", "L3 rows >= 40", f"L3 rows = {len(records)}", len(records) >= 40)

    empty = check_empty_cells(records)
    add("empty_cell_count", "0 empty cells across 11 columns", f"{len(empty)} empty: {empty[:5]}", not empty)

    bad_freq = check_frequency_enum(records)
    add("frequency_enum_closed", f"frequency in {FREQUENCY_ENUM}",
        f"{len(bad_freq)} violations: {bad_freq[:5]}", not bad_freq)

    bad_mod = check_hosting_enum(records)
    add("hosting_module_enum_closed",
        f"hosting_module in {HOSTING_MODULE_ENUM} (fail-closed)",
        f"{len(bad_mod)} violations: {bad_mod[:5]}", not bad_mod)

    bad_sw = check_swimlane_enum(records)
    add("swimlane_enum_closed", "swimlane_this_phase in ['是', '否']",
        f"{len(bad_sw)} violations: {bad_sw[:5]}", not bad_sw)

    yes_rows = [r for r in records if r["swimlane_this_phase"] == "是"]
    add("swimlane_flagged_count", "rows flagged 是 >= 18", f"{len(yes_rows)} rows flagged 是", len(yes_rows) >= 18)

    catalog_names = {r["process_name"] for r in yes_rows}
    missing = [n for n in SWIMLANE_ORDER_NAMES if n not in catalog_names]
    add("swimlane_18_verbatim", "all 18 order-named processes present and flagged 是",
        f"{len(SWIMLANE_ORDER_NAMES) - len(missing)}/18 matched, missing: {missing}", not missing)

    stray = dict(records[0])
    stray["process_id"] = "STRAY-TEST"
    stray["hosting_module"] = "不存在的模块"
    stray_reject = check_hosting_enum(records + [stray])
    add("fail_closed_stray_module_reject", "stray module value rejected with row id",
        f"rejected rows: {stray_reject}", "STRAY-TEST" in stray_reject)

    replaced = dict(stray)
    replaced["hosting_module"] = "线下"
    accept_after = check_hosting_enum(records + [replaced])
    add("fail_closed_offline_accept", "'线下' accepted after replacement",
        f"rejected rows: {accept_after}", "STRAY-TEST" not in accept_after)

    report = {"checks": checks}
    report["all_pass"] = all(c["result"] == "PASS" for c in checks)
    return report


def main() -> int:
    report = build_checks()
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    for c in report["checks"]:
        print(f"[{c['result']}] {c['check_id']}: expected {c['expected']}; actual {c['actual']}")
    print(f"ALL_PASS={report['all_pass']}")
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
