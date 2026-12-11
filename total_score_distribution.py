from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "Midterm_Exam_scores.csv"
OUTPUT_PATH = BASE_DIR / "total_score_distribution.png"


scores = pd.read_csv(CSV_PATH)["Total Score"].dropna()

fig, ax = plt.subplots(figsize=(10, 6))
ax.hist(scores, bins=range(0, 65, 5), color="#4C78A8", edgecolor="white")
ax.set(
    title="Distribution of Midterm Total Scores",
    xlabel="Total Score",
    ylabel="Number of Students",
    xlim=(0, 60),
)
ax.set_xticks(range(0, 61, 5))
ax.grid(axis="y", alpha=0.25)

fig.tight_layout()
fig.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight")
print(f"Saved histogram to {OUTPUT_PATH}")

plt.show()
