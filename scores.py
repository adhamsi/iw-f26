from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent


def score_stats_file_path(week, order, interactive):
    directory = "interactive" if interactive else "noninteractive"
    suffix = "I" if interactive else ""
    return (
        BASE_DIR
        / directory
        / f"COS_226_F2026_Q{week}{order if week > 1 else ""}{suffix}_score_stats.csv"
    )


def read_average_score(week, order, interactive):
    csv_path = score_stats_file_path(week, order, interactive)
    return pd.read_csv(csv_path).iloc[0]["Mean"]


cell_text = []
for order in ("A", "B"):
    row = []
    for week in range(1, 6):
        noninteractive_mean = read_average_score(week, order, False)
        interactive_mean = read_average_score(week, order, True)
        row.append(
            f"Non-interactive: {noninteractive_mean:.2f}%\n"
            f"Interactive: {interactive_mean:.2f}%"
        )
    cell_text.append(row)

fig, ax = plt.subplots(figsize=(14, 4))
ax.axis("off")

table = ax.table(
    cellText=cell_text,
    rowLabels=["Quiz A", "Quiz B"],
    colLabels=[f"Week {week}" for week in range(1, 6)],
    cellLoc="center",
    rowLoc="center",
    loc="center",
)
table.auto_set_font_size(False)
table.set_fontsize(11)
table.scale(1, 2.5)

for column in range(5):
    table[(0, column)].set_facecolor("#d9eaf7")
    table[(0, column)].set_text_props(weight="bold")

for row in range(1, 3):
    table[(row, -1)].set_facecolor("#d9eaf7")
    table[(row, -1)].set_text_props(weight="bold")

ax.set_title("Average quiz scores", fontsize=16, pad=20)

output_path = BASE_DIR / "scores_table.png"
fig.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"Saved table to {output_path}")

plt.show()
