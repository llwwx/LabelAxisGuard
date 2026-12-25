"""Generate an editable SVG and high-resolution PNG from bundled fixture reports.
Run from any directory: python assets/render_demo.py (requires matplotlib).
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


GOOD = load("safe-report.json")
BAD = load("broken-report.json")
BG = "#F2F5F4"
INK = "#152B35"
MUTED = "#5F727B"
LINE = "#D8E3E1"
TEAL = "#147D75"
RED = "#C64C45"
PALE = "#E2F1ED"
ROSE = "#F9E7E3"
WHITE = "#FFFFFF"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 12,
        "svg.fonttype": "none",
        "axes.unicode_minus": False,
    }
)
fig = plt.figure(figsize=(12, 7), facecolor=BG)


def tx(x, y, s, size=12, color=INK, weight="normal", ha="left", family="DejaVu Sans"):
    fig.text(
        x,
        y,
        str(s),
        fontsize=size,
        color=color,
        fontweight=weight,
        ha=ha,
        va="center",
        fontfamily=family,
    )


def box(x, y, w, h, bg=WHITE, edge=LINE):
    fig.add_artist(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.008,rounding_size=0.013",
            transform=fig.transFigure,
            fc=bg,
            ec=edge,
            lw=1,
            zorder=-1,
        )
    )


def layout(name, headline, subtitle, index):
    fig.add_artist(Rectangle((0, 0.986), 1, 0.014, transform=fig.transFigure, fc=TEAL, ec="none"))
    tx(0.051, 0.94, "AI RELIABILITY / " + name, 11, TEAL, "bold")
    tx(0.95, 0.94, index + "   •   V0.2.0", 10, MUTED, "bold", "right")
    tx(0.05, 0.862, headline, 29, INK, "bold")
    tx(0.05, 0.795, subtitle, 13, MUTED)
    box(0.05, 0.16, 0.58, 0.57)
    box(0.658, 0.16, 0.292, 0.57)
    tx(0.05, 0.085, "CONTROLLED FIXTURE  /  ACTUAL LOCAL RESULTS", 10, MUTED, "bold")
    tx(0.95, 0.085, "No model/API benchmark claims", 10, MUTED, ha="right")


def chart(x=0.09, y=0.245, w=0.50, h=0.40):
    ax = fig.add_axes([x, y, w, h], facecolor=WHITE)
    ax.spines[["right", "top", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(LINE)
    ax.tick_params(color=LINE, labelcolor=MUTED, labelsize=11, length=0)
    ax.grid(axis="y", color=LINE, lw=0.8)
    ax.set_axisbelow(True)
    return ax


def panel_title(s):
    tx(0.075, 0.682, s, 13, INK, "bold")


def right(title, big, desc, checks):
    tx(0.682, 0.682, title.upper(), 11, MUTED, "bold")
    tx(0.682, 0.608, big, 31, RED, "bold")
    tx(0.682, 0.54, desc, 12, INK, "bold")
    y = 0.445
    for status, label in checks:
        color = TEAL if status == "PASS" else RED if status == "FAIL" else MUTED
        tx(0.684, y, status, 10, color, "bold")
        tx(0.684, y - 0.044, label, 11, INK)
        y -= 0.102


def arrow(x1, y1, x2, y2, color=MUTED):
    fig.add_artist(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            transform=fig.transFigure,
            color=color,
            arrowstyle="-|>",
            mutation_scale=13,
            lw=1.3,
        )
    )


def finish():
    fig.savefig(ROOT / "assets" / "fixture-chart.svg", facecolor=BG)
    svg = ROOT / "assets" / "fixture-chart.svg"
    svg.write_text(
        "\n".join(line.rstrip() for line in svg.read_text(encoding="utf-8").splitlines()) + "\n",
        encoding="utf-8",
    )
    fig.savefig(ROOT / "assets" / "demo.png", dpi=180, facecolor=BG)
    plt.close(fig)


layout(
    "LabelAxisGuard",
    "Correct shape. Wrong semantics.",
    "Three-class controlled example: compare label-aware and index-assumed evaluation.",
    "07",
)
panel_title("Confusion: mapped vs. naive")
labels = load("broken.json")["expected_order"]
cm = LinearSegmentedColormap.from_list("teal", ["#F1F7F5", TEAL])
cr = LinearSegmentedColormap.from_list("red", ["#FCF2EE", RED])
for key, xy, cmap, title in [
    ("semantic_confusion", [0.10, 0.32, 0.22, 0.29], cm, "Mapped"),
    ("index_assumed_confusion", [0.36, 0.32, 0.22, 0.29], cr, "Naive"),
]:
    ax = fig.add_axes(xy)
    mat = np.zeros((len(labels), len(labels)), dtype=int)
    for item in BAD[key]["cells"]:
        mat[labels.index(item["truth"]), labels.index(item["prediction"])] = item["count"]
    ax.imshow(mat, vmin=0, vmax=max(1, mat.max()), cmap=cmap)
    for i in range(len(labels)):
        for j in range(len(labels)):
            ax.text(
                j,
                i,
                str(mat[i, j]),
                ha="center",
                va="center",
                fontweight="bold",
                color=WHITE if mat[i, j] else MUTED,
            )
    ax.set_xticks(range(len(labels)), labels, rotation=0)
    ax.set_yticks(range(len(labels)), labels)
    ax.tick_params(length=0, labelsize=9)
    ax.set_title(title, color=INK, fontsize=12, pad=9)
    ax.set_xlabel("Prediction", fontsize=9, color=MUTED)
    for spine in ax.spines.values():
        spine.set_visible(False)
tx(0.079, 0.246, "Rows: truth · columns: prediction", 11, MUTED)
right(
    "Naive → mapped",
    f"{BAD['index_assumed_accuracy'] * 100:.0f}→{BAD['semantic_accuracy'] * 100:.0f}%",
    "Accuracy on 3 samples",
    [
        ("FAIL", "Class IDs permuted"),
        ("PASS", "Explicit mapping recovers meaning"),
        ("INFO", "This is metric correction, not training"),
    ],
)

finish()
