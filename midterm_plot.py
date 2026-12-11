import argparse
import re
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch


parser = argparse.ArgumentParser(
    description=(
        "Plot interactive minus non-interactive midterm scores "
        "on quiz-linked items."
    )
)
parser.add_argument(
    "c",
    type=float,
    nargs="?",
    default=10,
    help="percentage of students to exclude from each end of each group",
)
args = parser.parse_args()
if not 0 <= args.c < 50:
    parser.error("c must be at least 0 and less than 50")

# Group 1 took interactive quizzes in odd weeks. Same split as midterm_analysis.py.
group_1 = {2, 4, 5, 6, 7, 9, 10, 12, 13, 18, 19, 21, 24, 26, 28, 30, 31, 32, 33, 40, 42, 43, 44, 45, 46, 48, 49, 51, 54, 55, 56, 59, 61, 63, 64, 67, 68, 73, 74, 80, 82, 85, 87, 88}
group_2 = {1, 3, 8, 11, 14, 15, 16, 17, 20, 22, 23, 25, 27, 29, 34, 35, 36, 37, 38, 39, 41, 47, 50, 52, 53, 57, 58, 60, 62, 65, 66, 69, 70, 71, 72, 75, 76, 77, 78, 79, 81, 83, 84, 86, 89}

# Quiz-linked midterm items, and which group saw the interactive quiz.
# Group 1: odd weeks (union–find, elementary sorts, mergesort, search trees).
# Group 2: even weeks (quicksort, priority queues).
QUIZ_LINKED_ITEMS = [
    ("2.2", "2.2 Minimum 2–3 tree nodes", 1),
    ("2.3", "2.3 Maximum 2–3 tree nodes", 1),
    ("3.1", "3.1 Union–find insert", 1),
    ("3.2", "3.2 Subtree A size", 1),
    ("3.3", "3.3 Subtree A height", 1),
    ("3.4", "3.4 Binary heap insert", 2),
    ("3.5", "3.5 Red-black BST operation 1", 1),
    ("3.6", "3.6 Red-black BST operation 2", 1),
    ("3.7", "3.7 Red-black BST operation 3", 1),
    ("3.8", "3.8 Red-black BST operation 4", 1),
    ("4.1", "4.1 Insertion sort identification", 1),
    ("4.2", "4.2 Mergesort identification", 1),
    ("4.3", "4.3 Selection sort identification", 1),
    ("4.4", "4.4 Quicksort identification", 2),
    ("5.1", "5.1 Selection sort analysis", 1),
    ("5.2", "5.2 Insertion sort analysis", 1),
    ("5.3", "5.3 3-way quicksort analysis", 2),
]

GROUP_COLORS = {1: "#1f77b4", 2: "#ff7f0e"}
POINTS_PATTERN = re.compile(r"\(([0-9.]+) pts\)")

base_dir = Path(__file__).resolve().parent
scores = pd.read_csv(base_dir / "Midterm_Exam_scores.csv")
question_columns = list(scores.columns[3:])


def trim_group(group: set[int], c: float) -> pd.DataFrame:
    """Remove the lowest- and highest-scoring c% of a group."""
    group_scores = (
        scores.loc[scores["Label"].isin(group)]
        .sort_values("Total Score")
        .reset_index(drop=True)
    )
    trim_count = int(len(group_scores) * c / 100)
    if trim_count == 0:
        return group_scores
    return group_scores.iloc[trim_count:-trim_count]


def column_for(number: str) -> str:
    prefix = f"{number}:"
    matches = [column for column in question_columns if column.startswith(prefix)]
    if len(matches) != 1:
        raise SystemExit(f"Expected one column for {number}, found {matches}")
    return matches[0]


group_1_averages = trim_group(group_1, args.c)[question_columns].mean()
group_2_averages = trim_group(group_2, args.c)[question_columns].mean()

labels = []
differences = []
colors = []
for number, label, interactive_group in QUIZ_LINKED_ITEMS:
    column = column_for(number)
    points = float(POINTS_PATTERN.search(column).group(1))
    if interactive_group == 1:
        difference = group_1_averages[column] - group_2_averages[column]
    else:
        difference = group_2_averages[column] - group_1_averages[column]
    labels.append(label)
    differences.append(difference / points * 100)
    colors.append(GROUP_COLORS[interactive_group])
    rounded = round(differences[-1], 1)
    if rounded > 0:
        shown = f"+{rounded:.1f}"
    elif rounded < 0:
        shown = f"{rounded:.1f}"
    else:
        shown = "0.0"
    print(f"{label:<40} {shown:>6}")

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "axes.unicode_minus": False,
    }
)

fig, ax = plt.subplots(figsize=(10.6, 7.3))
positions = range(len(labels))
ax.barh(positions, differences, color=colors, height=0.62, zorder=3)
ax.set_yticks(positions, labels)
ax.set_ylim(len(labels) - 0.45, -0.55)
ax.set_xlim(-20, 20)
ax.set_xticks(range(-20, 21, 5))
ax.set_xlabel("Interactive − non-interactive score (percentage points)")
ax.axvline(0, color="#8cbee1", linewidth=2, zorder=4)
ax.grid(axis="x", color="#ededed", zorder=0)
ax.set_axisbelow(True)
ax.tick_params(axis="y", length=0)
ax.tick_params(axis="x", length=3.5)

for position, difference in zip(positions, differences):
    rounded = round(difference, 1)
    if rounded > 0:
        text = f"+{rounded:.1f}"
        horizontal_alignment = "left"
        x = difference + 0.4
    elif rounded < 0:
        text = f"{rounded:.1f}"
        horizontal_alignment = "right"
        x = difference - 0.4
    else:
        text = "0.0"
        horizontal_alignment = "left"
        x = 0.4
    ax.text(
        x,
        position,
        text,
        ha=horizontal_alignment,
        va="center",
        fontsize=9,
        color="#222222",
        clip_on=False,
    )

ax.legend(
    handles=[
        Patch(facecolor=GROUP_COLORS[1], label="Group 1 interactive"),
        Patch(facecolor=GROUP_COLORS[2], label="Group 2 interactive"),
    ],
    loc="lower right",
    framealpha=1,
    edgecolor="#d0d0d0",
)

fig.tight_layout(rect=(0, 0, 1, 0.90))
axes_position = ax.get_position()
center = (axes_position.x0 + axes_position.x1) / 2
header_y = axes_position.y1 + 0.012
fig.text(
    (axes_position.x0 + center) / 2,
    header_y,
    "Non-interactive higher",
    ha="center",
    va="bottom",
    fontsize=11,
)
fig.text(
    (center + axes_position.x1) / 2,
    header_y,
    "Interactive higher",
    ha="center",
    va="bottom",
    fontsize=11,
)
fig.suptitle(
    "Midterm performance on quiz-linked items",
    fontsize=16,
    fontweight="bold",
    va="bottom",
    y=header_y + 0.028,
)

output_path = base_dir / "midterm_plot.png"
fig.savefig(output_path, dpi=200)
print(f"Saved plot to {output_path}")

plt.show()
