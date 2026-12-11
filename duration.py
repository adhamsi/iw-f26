from pathlib import Path
import re

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent


def duration_stats_file_path(week, order, interactive):
    directory = "interactive" if interactive else "noninteractive"
    suffix = "I" if interactive else ""
    return (
        BASE_DIR
        / directory
        / f"COS_226_F2026_Q{week}{order if week > 1 else ""}{suffix}_duration_stats.csv"
    )


def numbered_columns(columns, prefix):
    """Return columns beginning with prefix, sorted by their trailing number."""
    pattern = re.compile(rf"^{re.escape(prefix)}(\d+)(?: \(s\))?$")
    matching = [
        (int(match.group(1)), column)
        for column in columns
        if (match := pattern.fullmatch(column))
    ]
    return [column for _, column in sorted(matching)]


def read_histogram(csv_path):
    row = pd.read_csv(csv_path).iloc[0]
    boundary_columns = numbered_columns(row.index, "Hist boundary ")
    count_columns = numbered_columns(row.index, "Hist ")

    edges_minutes = row[boundary_columns].astype(float).to_numpy() / 60
    counts = row[count_columns].astype(float).to_numpy()

    if len(edges_minutes) != len(counts) + 1:
        raise ValueError(
            f"{csv_path} has {len(edges_minutes)} boundaries for "
            f"{len(counts)} histogram bins"
        )

    return edges_minutes, counts


fig, axes = plt.subplots(2, 5, figsize=(16, 8), constrained_layout=True)
colors = {False: "tab:blue", True: "tab:orange"}
labels = {False: "Non-interactive", True: "Interactive"}
missing_files = []

for column, week in enumerate(range(1, 6)):
    for row, order in enumerate(("A", "B")):
        ax = axes[row, column]

        for interactive in (False, True):
            csv_path = duration_stats_file_path(week, order, interactive)
            if not csv_path.exists():
                missing_files.append(csv_path)
                continue

            edges, counts = read_histogram(csv_path)
            ax.bar(
                edges[:-1],
                counts,
                width=edges[1:] - edges[:-1],
                align="edge",
                alpha=0.55,
                color=colors[interactive],
                edgecolor=colors[interactive],
                label=labels[interactive],
            )

        ax.set_title(f"Quiz {week}{order}")
        ax.grid(axis="y", alpha=0.25)
        if row == 1:
            ax.set_xlabel("Time spent (minutes)")
        if column == 0:
            ax.set_ylabel("Students")

handles, legend_labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, legend_labels, loc="outside upper center", ncol=2)
fig.suptitle("Time spent on quizzes")

output_path = BASE_DIR / "duration_histograms.png"
fig.savefig(output_path, dpi=300)

for missing_file in missing_files:
    print(f"Warning: skipped missing file {missing_file}")
print(f"Saved plot to {output_path}")

plt.show()
