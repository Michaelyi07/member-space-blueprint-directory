"""Build process_directory.xlsx from data/process_directory.json.

Run: python build_excel.py
Output: process_directory.xlsx (11 columns, one header row, no empty cells)
"""
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "process_directory.json"
OUT = ROOT / "process_directory.xlsx"

HEADER_CN = [
    "流程编号", "流程名称", "L1 领域", "L2 归属", "L3 流程",
    "流程负责人岗位", "触发事件", "发生频次", "涉及岗位", "承载模块",
    "本期是否绘制泳道图",
]


def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    columns = data["columns"]
    assert columns == [
        "process_id", "process_name", "L1", "L2", "L3", "owner_role",
        "trigger_event", "frequency", "involved_roles", "hosting_module",
        "swimlane_this_phase",
    ], "column schema drift"

    wb = Workbook()
    ws = wb.active
    ws.title = "流程目录"

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="44546A")
    for col_idx, (key, cn) in enumerate(zip(columns, HEADER_CN), start=1):
        cell = ws.cell(row=1, column=col_idx, value=f"{key}\n{cn}")
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for row_idx, row in enumerate(data["rows"], start=2):
        assert len(row) == len(columns), f"row {row_idx} width mismatch"
        for col_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(vertical="center", wrap_text=True)

    widths = [10, 22, 20, 16, 22, 16, 22, 10, 34, 20, 18]
    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(columns))}{len(data['rows']) + 1}"

    wb.save(OUT)
    print(f"written {OUT} rows={len(data['rows'])}")


if __name__ == "__main__":
    main()
