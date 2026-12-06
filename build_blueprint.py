"""Build the one-page business landscape blueprint.

Outputs (all from the same coordinate model):
  - blueprint.drawio         draw.io XML source (one page)
  - blueprint.pdf            one-page PDF rendering of the same layout
  - blueprint_preview.png    PNG preview used as annotated evidence

Run: python build_blueprint.py
"""
import html
import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.font_manager import FontProperties

ROOT = Path(__file__).parent

CHAIN = [  # (segment name, owner role, hosting module) — 6 segments, order原文逐字
    ("获客与招商", "招商主管", "招商业务员工作台"),
    ("入会与入驻", "会员运营专员", "会员数据中台与 CRM"),
    ("会员服务与空间运营", "空间运营主管", "微信小程序会员端"),
    ("资源对接与商机", "资源运营主管", "资源对接与商机流转"),
    ("活动与内容", "活动运营专员", "微信小程序会员端"),
    ("续约与退出", "会员运营专员", "会员数据中台与 CRM"),
]
SUPPORT = [  # 4 support domains, 订单原文逐字
    ("财务结算", "财务主管", "会员数据中台与 CRM"),
    ("知识与 SOP 管理", "知识管理专员", "知识库与 SOP 工作台"),
    ("员工与岗位管理", "HR 专员", "会员数据中台与 CRM"),
    ("数据与系统管理", "数据管理员", "管理驾驶舱"),
]

TITLE = "会员空间平台 · 业务全景蓝图"
SUBTITLE = "主价值链 6 段 × 支撑域 4 个 · 每段标注主责岗位与承载模块（虚构测试数据）"

W, H = 1600, 900
BOX_W, BOX_H = 230, 150
BOX_GAP = 25
CHAIN_Y = 260
SUPPORT_W, SUPPORT_H = 360, 140
SUPPORT_Y = 600

FONT_PATH = "C:/Windows/Fonts/msyh.ttc"


def box_label(name: str, owner: str, module: str) -> str:
    return f"{name}\n主责岗位：{owner}\n承载模块：{module}"


def chain_x(i: int) -> int:
    return 35 + i * (BOX_W + BOX_GAP)


def support_x(i: int) -> int:
    return 35 + i * (SUPPORT_W + 30)


def write_drawio() -> None:
    cells = []

    def vertex(cid: str, x: int, y: int, w: int, h: int, label: str, style: str) -> None:
        cells.append(
            f'<mxCell id="{cid}" value="{html.escape(label, quote=True)}" style="{style}" '
            f'vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>'
        )

    vertex(
        "title", 35, 40, 1530, 60, f"{TITLE}　{SUBTITLE}",
        "text;html=1;align=center;verticalAlign=middle;fontSize=22;fontStyle=1;",
    )
    vertex(
        "chain_label", 35, 200, 400, 30, "主价值链（6 段）",
        "text;html=1;align=left;verticalAlign=middle;fontSize=16;fontStyle=1;",
    )
    chain_ids = []
    for i, (name, owner, module) in enumerate(CHAIN):
        cid = f"seg{i + 1}"
        chain_ids.append(cid)
        style = (
            "rounded=1;whiteSpace=wrap;html=1;fillColor=#DAE8FC;strokeColor=#6C8EBF;"
            "fontSize=14;fontStyle=1;verticalAlign=top;spacingTop=8;"
        )
        vertex(cid, chain_x(i), CHAIN_Y, BOX_W, BOX_H, box_label(name, owner, module), style)
    for a, b in zip(chain_ids, chain_ids[1:]):
        cells.append(
            f'<mxCell id="e_{a}_{b}" style="edgeStyle=orthogonalEdgeStyle;html=1;rounded=0;exitX=1;exitY=0.5;entryX=0;entryY=0.5;" '
            f'edge="1" parent="1" source="{a}" target="{b}"><mxGeometry relative="1" as="geometry"/></mxCell>'
        )
    vertex(
        "support_label", 35, 545, 400, 30, "支撑域（4 个）",
        "text;html=1;align=left;verticalAlign=middle;fontSize=16;fontStyle=1;",
    )
    for i, (name, owner, module) in enumerate(SUPPORT):
        style = (
            "rounded=1;whiteSpace=wrap;html=1;fillColor=#D5E8D4;strokeColor=#82B366;"
            "fontSize=14;fontStyle=1;verticalAlign=top;spacingTop=8;"
        )
        vertex(f"sup{i + 1}", support_x(i), SUPPORT_Y, SUPPORT_W, SUPPORT_H, box_label(name, owner, module), style)
    for i, cid in enumerate(chain_ids):
        cells.append(
            f'<mxCell id="d_{cid}" style="endArrow=open;dashed=1;html=1;exitX=0.5;exitY=1;entryX=0.5;entryY=0;" '
            f'edge="1" parent="1" source="{cid}" target="sup{min(i + 1, 4)}"><mxGeometry relative="1" as="geometry"/></mxCell>'
        )

    xml = (
        '<mxfile host="app.diagrams.net" modified="2026-12-06T00:00:00.000Z" agent="1" version="24.0.0">'
        '<diagram id="landscape" name="业务全景蓝图">'
        f'<mxGraphModel dx="1600" dy="900" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" '
        f'arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H}" math="0" shadow="0">'
        f"<root><mxCell id='0'/><mxCell id='1' parent='0'/>{''.join(cells)}</root>"
        "</mxGraphModel></diagram></mxfile>"
    )
    (ROOT / "blueprint.drawio").write_text(xml, encoding="utf-8")


def write_mpl() -> None:
    font = FontProperties(fname=FONT_PATH)
    font_b = FontProperties(fname=FONT_PATH, weight="bold")
    fig, ax = plt.subplots(figsize=(16, 9), dpi=150)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.invert_yaxis()
    ax.axis("off")
    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

    ax.text(W / 2, 70, TITLE, ha="center", va="center", fontproperties=font_b, fontsize=26)
    ax.text(W / 2, 125, SUBTITLE, ha="center", va="center", fontproperties=font, fontsize=13, color="#555555")
    ax.text(40, 215, "主价值链（6 段）", ha="left", va="center", fontproperties=font_b, fontsize=15)

    def draw_box(x: int, y: int, w: int, h: int, name: str, owner: str, module: str, face: str, edge: str) -> None:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=4", facecolor=face, edgecolor=edge, linewidth=1.4))
        wrapped_module = "\n".join(textwrap.wrap(f"承载模块：{module}", width=14))
        label = f"{name}\n\n主责岗位：{owner}\n{wrapped_module}"
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontproperties=font, fontsize=12.5, linespacing=1.6)

    centers = []
    for i, (name, owner, module) in enumerate(CHAIN):
        x = chain_x(i)
        draw_box(x, CHAIN_Y, BOX_W, BOX_H, name, owner, module, "#DAE8FC", "#6C8EBF")
        centers.append(x + BOX_W / 2)
    for a, b in zip(centers, centers[1:]):
        ax.add_patch(FancyArrowPatch((a + BOX_W / 2 - 8, CHAIN_Y + BOX_H / 2), (b - BOX_W / 2 + 8, CHAIN_Y + BOX_H / 2),
                                     arrowstyle="-|>", mutation_scale=18, color="#6C8EBF", linewidth=1.4))

    ax.text(40, 560, "支撑域（4 个）", ha="left", va="center", fontproperties=font_b, fontsize=15)
    for i, (name, owner, module) in enumerate(SUPPORT):
        draw_box(support_x(i), SUPPORT_Y, SUPPORT_W, SUPPORT_H, name, owner, module, "#D5E8D4", "#82B366")
    for i in range(len(CHAIN)):
        sx = chain_x(i) + BOX_W / 2
        tx = support_x(min(i, len(SUPPORT) - 1)) + SUPPORT_W / 2
        ax.add_patch(FancyArrowPatch((sx, CHAIN_Y + BOX_H), (tx, SUPPORT_Y), arrowstyle="-|>",
                                     mutation_scale=14, color="#999999", linewidth=1.0, linestyle=(0, (4, 3))))

    fig.savefig(ROOT / "blueprint.pdf")
    fig.savefig(ROOT / "blueprint_preview.png")
    plt.close(fig)


def write_manifest() -> None:
    manifest = {
        "chain_segments": [{"name": n, "owner_role": o, "hosting_module": m} for n, o, m in CHAIN],
        "support_domains": [{"name": n, "owner_role": o, "hosting_module": m} for n, o, m in SUPPORT],
        "note": "虚构测试数据；主责岗位与承载模块为示例标注，枚举值逐字取自订单原文。",
    }
    (ROOT / "data" / "blueprint_model.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    write_drawio()
    write_mpl()
    write_manifest()
    print("written blueprint.drawio / blueprint.pdf / blueprint_preview.png / data/blueprint_model.json")
