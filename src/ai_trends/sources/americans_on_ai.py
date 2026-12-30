"""Americans on AI, a survey run every two weeks by Athena Insights.

NORC at the University of Chicago fields it on its AmeriSpeak panel, asking the
same 26 items each time. Every chart on the project's front page has its data
beside it as a TSV holding all waves to date, so each run rereads the full
history. The rows carry the fieldwork dates, and each point sits at the middle
of them.

The TSVs identify a question by a short code and not by its wording, so a chart
file that no longer holds the expected code and answer fails here rather than
dropping a line from the chart. The wording behind each code is in the project's
repository, athena-insights/aoai-public, under data/tracker-bravo/*/dicts.
"""

from __future__ import annotations

import csv
import io
from datetime import date

from ..http import get_text, parse_float
from ..model import Line

PAGE_URL = "https://www.americanson.ai/"

# (line name, chart file, item code, answer key). "concerned" and "excited" are
# totals of the "very" and "somewhat" answers; the other two are single answers.
_LINES = [
    (
        "Concerned about AI's growing role",
        "concerned-over-time",
        "q_affect:response",
        "concerned",
    ),
    (
        "Excited about AI's growing role",
        "excited-over-time",
        "q_affect:response",
        "excited",
    ),
    (
        "AI already acts in unintended ways",
        "loss-of-control-over-time",
        "q_futures:unintended",
        "Already happening",
    ),
    (
        "AI's harms should be a top priority",
        "ai-harms-over-time",
        "q_priorities:ai_harms",
        "Top priority",
    ),
]


def _midpoint(start: str, end: str) -> str:
    first, last = date.fromisoformat(start), date.fromisoformat(end)
    return (first + (last - first) // 2).isoformat()


def views_by_wave() -> list[Line]:
    """Share of US adults giving each tracked answer, one point per wave."""
    lines = []
    for name, chart, item, key in _LINES:
        url = f"{PAGE_URL}{chart}.tsv"
        points: list[tuple[str, float]] = []
        for row in csv.DictReader(io.StringIO(get_text(url)), delimiter="\t"):
            if (row.get("group"), row.get("item"), row.get("key")) != ("total", item, key):
                continue
            share = parse_float(row.get("estimate"))
            if share is not None:
                points.append((_midpoint(row["field_start"], row["field_end"]), round(share, 1)))
        if not points:
            raise ValueError(f"{url} has no '{key}' answers to {item}")
        lines.append(Line(name, sorted(points)))
    return lines
