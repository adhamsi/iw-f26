"""Analyze midterm results by students' quiz-assignment group."""

from pathlib import Path

import pandas as pd


DATA_DIRECTORY = Path(__file__).resolve().parent
ALL_LABELS = set(range(1, 90))
ODD_WEEKS = (1, 3, 5)


def labels_in_interactive_week(week: int) -> set[int]:
    """Return student labels found in an interactive quiz week's results."""
    result_files = (
        DATA_DIRECTORY
        / "interactive"
    ).glob(f"COS_226_F2026_Q{week}*I_all_submissions.csv")

    labels: set[int] = set()
    for result_file in result_files:
        quiz_results = pd.read_csv(result_file, usecols=["Label"])
        labels.update(quiz_results["Label"].dropna().astype(int))

    return labels


# Group 1 took interactive quizzes in odd-numbered weeks. Every other label
# from 1 through 89 belongs to Group 2.
group_1 = set().union(
    *(labels_in_interactive_week(week) for week in ODD_WEEKS)
)
group_1 &= ALL_LABELS
group_2 = ALL_LABELS - group_1

groups = {
    "Group 1": group_1,
    "Group 2": group_2,
}

assert group_1.isdisjoint(group_2)
assert group_1 | group_2 == ALL_LABELS

print(group_1)
print(group_2)