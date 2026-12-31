"""AI research output by country, via OpenAlex.

OpenAlex tags every work with a topic hierarchy and with the countries of its
authors' institutions, and it will group counts by year server-side -- so each
series is a handful of cheap requests.
"""

from __future__ import annotations

from datetime import date

from ..http import get_json
from ..model import Line

API = "https://api.openalex.org/works"
# Artificial Intelligence, and Computer Vision and Pattern Recognition. OpenAlex
# files vision outside the AI subfield, and China's share is much higher in it,
# so leaving it out changes which country leads.
AI_SUBFIELDS = "subfields/1702|subfields/1707"

FIRST_YEAR = 2010

# A fifth or so of these works, varying by year, have no country recorded for
# any author. They can't be placed in any line or in a share's denominator.
KNOWN_COUNTRY = "countries_distinct_count:>0"

# "Rest of world" is defined by exclusion rather than subtraction: a paper with
# both US and Chinese authors counts once for each of those, so US + China +
# (world - US - China) would not reconcile.
#
# Exclusion on its own also matches every work with no known country, so the
# filter has to ask for at least one as well.
_QUERIES = {
    "United States": "authorships.countries:US",
    "China": "authorships.countries:CN",
    "Rest of world": f"authorships.countries:!US,authorships.countries:!CN,{KNOWN_COUNTRY}",
}

# OpenAlex ranks each work against others of the same type, year and subfield.
TOP_10_PERCENT = "citation_normalized_percentile.is_in_top_10_percent:true"
TOP_1_PERCENT = "citation_normalized_percentile.is_in_top_1_percent:true"


def _yearly_counts(*filters: str, last_year: int) -> dict[str, int]:
    """Matching AI works per publication year, keyed by year."""
    payload = get_json(
        API,
        {
            "filter": ",".join(
                [
                    f"primary_topic.subfield.id:{AI_SUBFIELDS}",
                    *filters,
                    f"publication_year:{FIRST_YEAR}-{last_year}",
                ]
            ),
            "group_by": "publication_year",
            "per_page": 200,
        },
    )
    return {
        group["key"]: group["count"]
        for group in payload.get("group_by", [])
        if group.get("key", "").isdigit()
    }


def ai_publications_by_country() -> list[Line]:
    # The current year is always partial; end at the last complete one.
    last_year = date.today().year - 1
    lines = []
    for label, country_filter in _QUERIES.items():
        counts = _yearly_counts(country_filter, last_year=last_year)
        lines.append(Line(label, [(f"{y}-01-01", float(n)) for y, n in sorted(counts.items())]))
    return lines


def top_10_percent_share_by_country() -> list[Line]:
    """Each country's share of the most-cited tenth of AI papers, in percent."""
    return _share_by_country(TOP_10_PERCENT)


def top_1_percent_share_by_country() -> list[Line]:
    """Each country's share of the most-cited hundredth of AI papers, in percent."""
    return _share_by_country(TOP_1_PERCENT)


def _share_by_country(top_cited: str) -> list[Line]:
    # One year behind the volume chart: papers from the year just ended have had
    # as little as a few weeks to be cited, so their ranking is mostly noise.
    last_year = date.today().year - 2
    totals = _yearly_counts(top_cited, KNOWN_COUNTRY, last_year=last_year)
    lines = []
    for label, country_filter in _QUERIES.items():
        counts = _yearly_counts(top_cited, country_filter, last_year=last_year)
        lines.append(
            Line(
                label,
                [(f"{y}-01-01", 100 * counts.get(y, 0) / n) for y, n in sorted(totals.items())],
            )
        )
    return lines
