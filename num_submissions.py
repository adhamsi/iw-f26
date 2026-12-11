
import argparse
import pandas as pd

def all_submissions_file_path(week, order, interactive):
  return f"{"non" if not interactive else ""}interactive/COS_226_F2026_Q{week}{order if week > 1 else ""}{"I" if interactive else ""}_all_submissions.csv"

group1 = {}
group2 = {}

for week in range(1, 6):
  for order in ["A", "B"]:
    for interactive in [True, False]:
      df = pd.read_csv(all_submissions_file_path(week, order, interactive))

      # Include all students, even those with zero graded submissions
      students = df["Label"].unique()

      # Only include questions that are not "analysis".
      df = df[~df["Question"].str.contains("analysis", case=False, na=False)]

      # Exclude save-only submissions (missing Score), order attempts, and
      # discard anything submitted after the student's first correct answer
      # to each question.
      graded = df[df["Score"].notna()].copy()
      save_only_count = len(df) - len(graded)
      graded["Submission date"] = pd.to_datetime(
          graded["Submission date"], utc=True
      )
      graded = graded.sort_values("Submission date")
      graded["_is_correct"] = (
          graded["Correct"].astype(str).str.upper().eq("TRUE")
      )
      previous_correct = (
          graded.groupby(["Label", "Question"])["_is_correct"]
          .transform(lambda answers: answers.shift(fill_value=False).cummax())
      )
      graded = graded.loc[~previous_correct].drop(columns="_is_correct")

      # Count attempts through the first correct one for every question.
      counts = (
          graded.groupby("Label")
          .size()
          .reindex(students, fill_value=0)
      )

      print(week, order, interactive)

      print(f"Students: {len(students)}")
      print(f"Graded submissions: {len(graded)}")
      print(f"Save-only submissions: {save_only_count}")
      print(f"Mean submissions/student: {counts.mean():.2f}")
      print(f"Median submissions/student: {counts.median():.2f}")
      print(f"Standard deviation: {counts.std():.2f}")
