# Midterm Data Analysis

Analysis scripts for a COS 226 (Fall 2026) study comparing **interactive** and **non-interactive** weekly quizzes, and whether those quizzes are linked to differences in midterm exam performance.

## Data

```
Midterm_Exam_scores.csv   One row per student: Label, Total Score, Max Points, then one column per midterm item
interactive/              Interactive quiz exports (file names end in "I", e.g. COS_226_F2026_Q2AI_*)
noninteractive/           Non-interactive quiz exports (e.g. COS_226_F2026_Q2A_*)
```

Each quiz has three exports:

- `*_all_submissions.csv`: every submission, with `Label`, `Question`, `Score`, `Correct`, and `Submission date`.
- `*_score_stats.csv`: summary score statistics, including `Mean`.
- `*_duration_stats.csv`: a histogram of time spent on the quiz.

`noninteractive/COS_226_F2026_Q3A_duration_stats.csv` is missing; `duration.py` warns and skips that panel.

## Setup

The scripts use f-string syntax that needs Python 3.12 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy matplotlib
```

Run the scripts from this directory. `count_unique_students.py` and `num_submissions.py` use relative paths and will fail if run from elsewhere.

## Scripts

### Groups

- **`get_groups.py`**: Derives the two groups from the data. Group 1 is everyone who appears in an interactive quiz in an odd week; Group 2 is everyone else. Prints both sets. The resulting sets are hard-coded in `midterm_analysis.py` and `midterm_plot.py`.
- **`count_unique_students.py`**: Prints the number of unique students in each quiz's submissions file for weeks 2–5.

### Midterm

- **`midterm_analysis.py [c]`**: Prints the mean and standard deviation of every midterm item for each group, and how many items each group scored higher on. `c` (default `0`) trims the lowest and highest `c`% of each group by total score.

  ```bash
  python midterm_analysis.py > midterm_by_group.txt
  python midterm_analysis.py 10 > midterm_by_group_middle80.txt
  ```

- **`midterm_plot.py [c]`**: For each midterm item linked to a quiz topic, plots the interactive group's score minus the non-interactive group's score, as a percentage of the item's points. `c` defaults to `10` (middle 80% of each group). Writes `midterm_plot.png`.
- **`total_score_distribution.py`**: Histogram of midterm total scores. Writes `total_score_distribution.png`.

### Quizzes

- **`scores.py`**: Table of average interactive and non-interactive scores for each quiz. Writes `scores_table.png`.
- **`duration.py`**: Histograms of time spent on each quiz, interactive versus non-interactive. Writes `duration_histograms.png`.
- **`num_submissions.py`**: Prints submission statistics per quiz and format.
- **`num_submissions_plot.py`**: Plots mean submissions per question, interactive versus non-interactive. Writes three figures:
  - `num_submissions_plot.png`: bar chart per quiz (mean ± standard error).
  - `num_submissions_line.png`: the same means across the nine quizzes as a line chart.
  - `num_submissions_fit.png`: a least-squares fit in log space for each format, labeled with the percent change per quiz.

Both submission scripts ignore "analysis" questions and save-only submissions (no `Score`), and only count attempts up to and including a student's first correct answer to each question.
