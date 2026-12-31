"""Energy per task for open-weight models, from llm-energy-per-task.

The one source here that is not somebody else's work: the measurements were
made for this site. They live in their own repository, which publishes the
method, every raw answer and the lines themselves, and this module treats it as
it would any other upstream. It plots the lines as published and does not
recompute them, so the rule for what counts as a step is the repository's.
"""

from __future__ import annotations

from collections import defaultdict

from ..http import get_csv, parse_float
from ..model import BandPoint, Line

REPO_URL = "https://github.com/stevenfazzio/llm-energy-per-task"
_RESULTS = "https://raw.githubusercontent.com/stevenfazzio/llm-energy-per-task/main/results"
# One row per step of every line: one line per task and 2023 model to match.
MATCHED_CSV = f"{_RESULTS}/matched.csv"
# One row per model and task. Read only for the date of the newest model.
SUMMARY_CSV = f"{_RESULTS}/summary.csv"

# The upstream's names for its tasks, and what the charts call them. Answers to
# the first three usually run to a few dozen tokens, and to the others to a
# hundred or more. The upstream also has "toolcall", an easier version of "toolchoice"
# with only one function to call, and names "toolchoice" as the one to chart.
_SHORT_ANSWERS = {
    "extraction": "Answer from a passage",
    "intent": "Route a customer message",
    "toolchoice": "Choose a function and call it",
}
_WORKED_ANSWERS = {
    "maths": "Solve a word problem",
    "code": "Write a Python function",
}


def _range_across(lines: list[list[dict]], until: str) -> list[BandPoint]:
    """The least and most energy on any of several lines, at each date one moves.

    It opens when the last of the lines does. Any earlier, an edge would move
    because a line had joined, not because energy had fallen.
    """
    opens = max(rows[0]["date"] for rows in lines)
    dates = sorted({row["date"] for rows in lines for row in rows if row["date"] >= opens})
    if dates[-1] != until:
        dates.append(until)

    def level(rows: list[dict], when: str) -> float:
        return [float(row["joules_per_item"]) for row in rows if row["date"] <= when][-1]

    levels = [(when, [level(rows, when) for rows in lines]) for when in dates]
    return [(when, round(min(at), 3), round(max(at), 3)) for when, at in levels]


def least_energy_short_answers() -> list[Line]:
    """Tasks answered in a label, a phrase or a function call."""
    return _least_energy_to_match_2023(_SHORT_ANSWERS)


def least_energy_worked_answers() -> list[Line]:
    """Tasks whose answer is worked out at length: maths and code."""
    return _least_energy_to_match_2023(_WORKED_ANSWERS)


def _least_energy_to_match_2023(tasks: dict[str, str]) -> list[Line]:
    """One line per task: least energy among models at least as good as a 2023 one.

    The repository draws a line for each of five 2023 models and names one of
    them the headline. The headline is the line here, and the shading is the
    range across all five. A step too close to the 2023 model's score to be
    sure of is drawn hollow. Near misses, which the file also records, are left
    out.
    """
    steps: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for row in get_csv(MATCHED_CSV):
        if row.get("task") not in tasks or not parse_float(row.get("joules_per_item")):
            continue
        if row.get("kind") != "near_miss":
            steps[row["task"]][row["reference"]].append(row)

    # Hold each line out to the newest model measured, not to today: a flat
    # stretch past that would claim measurements nobody has made.
    latest = max(row["released"] for row in get_csv(SUMMARY_CSV) if row.get("released"))

    lines = []
    for task, name in tasks.items():
        by_reference = [sorted(rows, key=lambda row: row["date"]) for rows in steps[task].values()]
        rows = next((rows for rows in by_reference if rows[0]["headline"] == "yes"), None)
        if rows is None:
            # Better a chart marked as out of date than one missing a line.
            raise ValueError(f"no headline line for {task} in {MATCHED_CSV}")
        points = [(row["date"], round(float(row["joules_per_item"]), 3)) for row in rows]
        # The model without its publisher, and what it scored.
        labels = [f"{row['model'].split('/')[-1]}, {float(row['score']):.1%}" for row in rows]
        hollow = [row["kind"] == "step_straddling" for row in rows]
        if points[-1][0] != latest:
            points.append((latest, points[-1][1]))
            labels.append("")
            hollow.append(False)
        band = _range_across(by_reference, latest)
        lines.append(Line(name, points, labels=labels, hollow=hollow, band=band))
    return lines
