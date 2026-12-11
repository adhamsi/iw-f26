import argparse
from pathlib import Path

import pandas as pd


parser = argparse.ArgumentParser(
    description="Compare midterm question scores between the two groups."
)
parser.add_argument(
    "c",
    type=float,
    nargs="?",
    default=0,
    help="percentage of students to exclude from each end of each group",
)
args = parser.parse_args()
if not 0 <= args.c < 50:
    parser.error("c must be at least 0 and less than 50")

group_1 = {2, 4, 5, 6, 7, 9, 10, 12, 13, 18, 19, 21, 24, 26, 28, 30, 31, 32, 33, 40, 42, 43, 44, 45, 46, 48, 49, 51, 54, 55, 56, 59, 61, 63, 64, 67, 68, 73, 74, 80, 82, 85, 87, 88}
group_2 = {1, 3, 8, 11, 14, 15, 16, 17, 20, 22, 23, 25, 27, 29, 34, 35, 36, 37, 38, 39, 41, 47, 50, 52, 53, 57, 58, 60, 62, 65, 66, 69, 70, 71, 72, 75, 76, 77, 78, 79, 81, 83, 84, 86, 89}

scores_path = Path(__file__).resolve().parent / "Midterm_Exam_scores.csv"
scores = pd.read_csv(scores_path)
question_columns = scores.columns[3:]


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


group_1_scores = trim_group(group_1, args.c)
group_2_scores = trim_group(group_2, args.c)

group_1_averages = group_1_scores[question_columns].mean()
group_2_averages = group_2_scores[question_columns].mean()
group_1_standard_deviations = group_1_scores[question_columns].std()
group_2_standard_deviations = group_2_scores[question_columns].std()

print(
    f"{'Question':<65} "
    f"{'Group 1 avg':>11} {'Group 1 std':>11} "
    f"{'Group 2 avg':>11} {'Group 2 std':>11}"
)
print("-" * 113)
for question in question_columns:
    print(
        f"{question:<65} "
        f"{group_1_averages[question]:>11.2f} "
        f"{group_1_standard_deviations[question]:>11.2f} "
        f"{group_2_averages[question]:>11.2f} "
        f"{group_2_standard_deviations[question]:>11.2f}"
    )

group_1_higher_count = (group_1_averages > group_2_averages).sum()
group_2_higher_count = (group_2_averages > group_1_averages).sum()

print()
print(f"Questions with a higher Group 1 average: {group_1_higher_count}")
print(f"Questions with a higher Group 2 average: {group_2_higher_count}")