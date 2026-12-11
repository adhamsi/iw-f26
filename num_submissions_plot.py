from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent


def all_submissions_file_path(week, order, interactive):
    directory = "interactive" if interactive else "noninteractive"
    suffix = "I" if interactive else ""
    quiz_order = order if week > 1 else ""
    return (
        BASE_DIR
        / directory
        / f"COS_226_F2026_Q{week}{quiz_order}{suffix}_all_submissions.csv"
    )


def submission_counts(week, order, interactive):
    df = pd.read_csv(all_submissions_file_path(week, order, interactive))
    students = df["Label"].unique()
    df = df[~df["Question"].str.contains("analysis", case=False, na=False)]

    graded = df[df["Score"].notna()].copy()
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
    graded = graded.loc[~previous_correct]

    # Divide by the quiz length so longer quizzes are comparable.
    question_count = df["Question"].nunique()
    return (
        graded.groupby("Label")
        .size()
        .reindex(students, fill_value=0)
        / question_count
    )


fig, axes = plt.subplots(
    2, 5, figsize=(15, 7), sharey=True, constrained_layout=True
)
colors = {False: "tab:blue", True: "tab:orange"}
labels = {False: "Non-interactive", True: "Interactive"}

for column, week in enumerate(range(1, 6)):
    for row, order in enumerate(("A", "B")):
        ax = axes[row, column]

        for position, interactive in enumerate((False, True)):
            counts = submission_counts(week, order, interactive)
            ax.bar(
                position,
                counts.mean(),
                yerr=counts.sem(),
                capsize=4,
                color=colors[interactive],
                label=labels[interactive],
            )

        ax.set_title(f"Quiz {week}{order}")
        ax.set_xticks((0, 1), ("Non-interactive", "Interactive"), rotation=25)
        ax.grid(axis="y", alpha=0.25)
        if column == 0:
            ax.set_ylabel("Mean submissions per question")

handles, legend_labels = axes[0, 0].get_legend_handles_labels()
fig.legend(handles, legend_labels, loc="outside lower center", ncol=2)
fig.suptitle(
    "Submissions per question through first correct answer (mean ± SE)"
)

output_path = BASE_DIR / "num_submissions_plot.png"
fig.savefig(output_path, dpi=300)
print(f"Saved plot to {output_path}")

# Quiz 1 has no A/B split; later quizzes are ordered 2A, 2B, 3A, ...
quizzes = [(1, "A")] + [
    (week, order) for week in range(2, 6) for order in ("A", "B")
]
quiz_labels = [
    "Union–Find",
    "Stacks and Queues I: Resizable Arrays",
    "Stacks and Queues II: Linked Lists",
    "Elementary Sorts",
    "Mergesort",
    "Quicksort",
    "Priority Queues",
    "Binary Search Trees",
    "Balanced Search Trees",
]

line_fig, line_ax = plt.subplots(figsize=(12, 6), constrained_layout=True)
series_means = {}
for interactive in (False, True):
    means = []
    errors = []
    for week, order in quizzes:
        counts = submission_counts(week, order, interactive)
        means.append(counts.mean())
        errors.append(counts.sem())
    series_means[interactive] = means
    line_ax.errorbar(
        quiz_labels,
        means,
        yerr=errors,
        marker="o",
        capsize=4,
        color=colors[interactive],
        label=labels[interactive],
    )

line_ax.tick_params(axis="x", labelrotation=40)
plt.setp(line_ax.get_xticklabels(), ha="right")
line_ax.set_ylabel("Mean submissions per question")
line_ax.set_title(
    "Submissions per question through first correct answer (mean ± SE)"
)
line_ax.grid(axis="y", alpha=0.25)
line_ax.legend()

line_output_path = BASE_DIR / "num_submissions_line.png"
line_fig.savefig(line_output_path, dpi=300)
print(f"Saved plot to {line_output_path}")

# Same quiz means as points, with a separate least-squares line for each series.
fit_fig, fit_ax = plt.subplots(figsize=(12, 6), constrained_layout=True)
x = np.arange(len(quiz_labels), dtype=float)
for interactive in (False, True):
    y = np.asarray(series_means[interactive], dtype=float)
    # Fit in log space, so the line is straight on the log axis and the slope
    # reads as a percent change per quiz.
    slope, intercept = np.polyfit(x, np.log(y), 1)
    fitted = np.exp(slope * x + intercept)
    mse = float(np.mean((y - fitted) ** 2))
    percent_per_quiz = (np.exp(slope) - 1) * 100
    fit_ax.scatter(
        x,
        y,
        color=colors[interactive],
        zorder=3,
        label=(
            f"{labels[interactive]} "
            f"({percent_per_quiz:+.1f}% per quiz, MSE = {mse:.3f})"
        ),
    )
    fit_ax.plot(x, fitted, color=colors[interactive], linestyle="--", zorder=2)
    print(
        f"{labels[interactive]} log fit: {percent_per_quiz:+.1f}% per quiz, "
        f"MSE={mse:.3f}"
    )

fit_ax.set_yscale("log")
y_ticks = np.arange(1.2, 2.81, 0.2)
fit_ax.set_yticks(y_ticks, [f"{tick:.1f}" for tick in y_ticks])
fit_ax.minorticks_off()
fit_ax.set_xticks(x, quiz_labels)
fit_ax.tick_params(axis="x", labelrotation=40)
plt.setp(fit_ax.get_xticklabels(), ha="right")
fit_ax.set_ylabel("Mean submissions per question (log scale)")
fit_ax.set_title("Best fit of submissions per question (least squares, log scale)")
fit_ax.grid(axis="y", alpha=0.25)
fit_ax.legend()

fit_output_path = BASE_DIR / "num_submissions_fit.png"
fit_fig.savefig(fit_output_path, dpi=300)
print(f"Saved plot to {fit_output_path}")

plt.show()
