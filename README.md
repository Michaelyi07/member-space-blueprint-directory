# Business Landscape Blueprint & L1–L3 Process Directory

One-page business landscape blueprint (draw.io + PDF) and a three-level (L1–L3)
process directory (Excel) with a field dictionary, closed-enum validation and
per-check verification records. Built entirely on **fictional test data**; no
real personal or enterprise information, no client name appears anywhere.

## Contents

| File | Purpose |
|---|---|
| `blueprint.drawio` | draw.io source of the one-page landscape blueprint (6 value-chain segments + 4 support domains, each box annotated with 主责岗位 / 承载模块) |
| `blueprint.pdf` | one-page PDF rendering of the same layout |
| `blueprint_preview.png` | rendered preview of the blueprint |
| `process_directory.xlsx` | L1–L3 process directory: 11 columns × 56 L3 rows, 10 L1 domains, zero empty cells, 18 phase-1 swimlane processes flagged 是 |
| `field_dictionary.md` | per-column definition, closed enums, fail-closed rules |
| `pass_fail_report.json` | one row per acceptance threshold (check_id / expected / actual / result) |
| `validator.py` | closed-enum + threshold validation; regenerates `pass_fail_report.json` |
| `build_excel.py`, `build_blueprint.py` | regenerate `process_directory.xlsx` and the blueprint from `data/` |
| `data/process_directory.json` | directory source data (56 rows) |
| `data/blueprint_model.json` | blueprint annotation model (segments, owners, modules) |
| `tests/test_deliverables.py` | 16 acceptance tests mapped to the order's acceptance criteria |

## Environment used for verification

- OS: Windows Server 2025 (win32), x64
- Python: 3.13.14 (independent venv)
- Dependencies: openpyxl 3.1.5, matplotlib 3.11.2, pytest 9.2.0

## Run

```bash
python -m venv .venv
.venv/Scripts/python -m pip install openpyxl matplotlib pytest   # Linux/macOS: use .venv/bin/python
.venv/Scripts/python build_excel.py        # regenerate process_directory.xlsx
.venv/Scripts/python build_blueprint.py    # regenerate blueprint.drawio/.pdf/.png
.venv/Scripts/python validator.py          # regenerate pass_fail_report.json (exit 1 on any FAIL)
```

## Test

```bash
.venv/Scripts/python -m pytest tests/ -v
```

16 tests, all passing on the delivered commit — see the verification section in
`pass_fail_report.json` and the delivery note for the captured original output.

## Acceptance-criteria mapping

1. **One-page blueprint, 6 chain segments + 4 support domains, each annotated**
   → `blueprint.drawio` / `blueprint.pdf`; checked by
   `blueprint_single_page`, `blueprint_chain_segments`, `blueprint_support_domains`,
   `blueprint_owner_module_annotation`, `blueprint_chain_flow` in
   `pass_fail_report.json` and by 4 tests in `tests/test_deliverables.py`.
2. **≥ 8 L1 domains, ≥ 40 L3 processes, no empty fields**
   → `process_directory.xlsx` (10 L1 / 56 L3 / 0 empty cells); checked by
   `l1_domain_count`, `l3_process_count`, `empty_cell_count` + 3 tests.
3. **All 18 phase-1 swimlane processes marked 是**
   → checked by `swimlane_flagged_count`, `swimlane_18_verbatim` + 2 tests.
4. **Hosting-module column drawn from the 8 specified modules or 线下**
   → closed enum with fail-closed behaviour; checked by
   `hosting_module_enum_closed`, `fail_closed_stray_module_reject`,
   `fail_closed_offline_accept` + 4 enum/fail-closed tests.

## Regeneration note

`process_directory.xlsx` is generated from `data/process_directory.json` by
`build_excel.py`. The blueprint layout (segments, owner roles, hosting modules)
is defined in `build_blueprint.py` and written to `data/blueprint_model.json`
as a machine-readable copy; re-running `build_blueprint.py` regenerates
`blueprint.drawio`, `blueprint.pdf` and `blueprint_preview.png` from that
layout. `validator.py` regenerates `pass_fail_report.json` deterministically.
