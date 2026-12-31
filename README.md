# AI Trends

Time-series charts on AI compute, economics, research and adoption, rebuilt
daily from public sources and published to GitHub Pages.

**→ https://stevenfazzio.com/ai-trends/**

Every chart plots published numbers and links back to them. Almost all are
someone else's. The exceptions are the two charts of energy per task: they were
measured for this site, and are published with their method and raw data in
[llm-energy-per-task](https://github.com/stevenfazzio/llm-energy-per-task),
which the build reads like any other upstream.

## How it works

A GitHub Actions job runs each morning, fetches every series in the registry,
commits the result to `data/`, and deploys the static site.

```
src/ai_trends/
  registry.py     the list of charts -- the only file you edit to add one
  model.py        SeriesSpec / Line / Axis
  build.py        fetch -> data/*.json -> _site/
  http.py         shared session, retries, local response cache
  sources/        one module per upstream provider
data/             committed output, one JSON per series
cache/            committed intermediate counts (arXiv, GitHub), so CI stays cheap
manual/           hand-entered observations, one CSV per series, with citations
site/             index.html, app.js, style.css -- rendered with Plotly
events.toml       model-release markers drawn across the charts
```

### Two kinds of series

Sources differ in whether they hand you history, and the pipeline treats them
differently:

- **`recompute`** — the upstream holds the full history (Epoch, METR, SEC,
  Census, OpenAlex, arXiv, GitHub, Indeed, PutnamBench, Americans on AI,
  llm-energy-per-task).
  Every run rebuilds the series from scratch, so upstream revisions flow
  through.
- **`append`** — the upstream only exposes a current value (OpenRouter pricing).
  Each run records one observation. These series have no history before
  collection started and can never be backfilled, which is why the job runs
  daily rather than on demand.

### The date on each chart

Every series is fetched every day, so the date a chart shows is not when it was
last fetched but when that last turned up something new: a reading at a date the
series had none for. The build keeps it in each series' JSON as `new_data`, and
the page's contents list shows how long ago it was. Revised values don't count,
because OpenAlex, arXiv and GitHub restate some of their counts on most days. Nor
does the point a few charts hold out to today to say a record still stands:
`Line.hold_until` marks that point, so the build can leave it out.

### Hand-entered series

Some numbers have no feed at all. Public opinion polling is the case in point:
Pew, Gallup and Ipsos publish their AI trend questions as prose and images,
behind no API, and the figures move once or twice a year. Scraping that would be
brittle for data this slow, so those observations live in `manual/*.csv`, one row
per figure, each carrying the source and URL it came from. The loader refuses a
row without a URL. If a number can't be traced to a published release, it
doesn't belong in the file.

Two polls do have a feed, and the build reads them like any other upstream. Epoch
AI's monthly tracker with Ipsos publishes a CSV per wave, discovered from the
tracker's page and drawn on the same chart as the hand-entered Pew, Gallup and
YouGov lines. Americans on AI, fielded every two weeks by NORC, publishes a TSV
of every wave to date behind each of its charts, and has a chart of its own.

## Running it locally

```sh
uv sync
uv run python -m ai_trends.build          # everything
uv run python -m ai_trends.build --only nvidia-revenue
uv run python -m ai_trends.build --fail-fast   # stop on the first fetch error

python3 -m http.server 8000 --directory _site
```

A failing upstream does not blank a chart: the previously committed JSON stays
in place and the page shows a "last refresh failed" badge.

The first build populates `cache/arxiv_monthly_counts.json` by asking arXiv for
one count per category per month, at their requested one-request-per-three-
seconds. That takes roughly half an hour once; afterwards only the trailing two
months are refetched.

`cache/github_monthly_repo_counts.json` fills the same way, from one GitHub
search per language per month: about 650 searches, another half hour at the 30
a minute GitHub allows with a token, after which only the trailing three months
are refetched. Set `GITHUB_TOKEN` (`GITHUB_TOKEN=$(gh auth token)` works);
without one, GitHub allows 10 searches a minute.

## Adding a chart

1. Write a function in `src/ai_trends/sources/` returning `list[Line]`.
2. Add a `SeriesSpec` to `SERIES` in `registry.py`, with a `short_title` for
   the page's contents list.
3. `uv run python -m ai_trends.build --only your-new-id --fail-fast`

The page is driven entirely by `data/manifest.json`; no front-end changes are
needed.

## Sources

| Series | Source | Licence |
|---|---|---|
| Capabilities index | [Epoch AI — ECI](https://epoch.ai/eci) | CC BY 4.0 |
| Task time horizon | [METR](https://metr.org/time-horizons/), no longer updated since September 2026 | CC BY 4.0 |
| Maths problems solved | [Epoch AI — benchmarks](https://epoch.ai/benchmarks) (FrontierMath), [PutnamBench](https://trishullab.github.io/PutnamBench/leaderboard.html) | CC BY 4.0 (Epoch) |
| Largest known training run, training power draw | [Epoch AI — models](https://epoch.ai/data/ai-models) | CC BY 4.0 |
| Datacentre power capacity | [Epoch AI — data centers](https://epoch.ai/data/ai-data-centers) | CC BY 4.0 |
| Compute per watt | [Epoch AI — hardware](https://epoch.ai/data/machine-learning-hardware) | CC BY 4.0 |
| Cumulative equity raised, annualised revenue | [Epoch AI — companies](https://epoch.ai/data/ai-companies) | CC BY 4.0 |
| AI chip sales | [Epoch AI — chip sales](https://epoch.ai/data/ai-chip-sales) | CC BY 4.0 |
| Hyperscaler capex, NVIDIA revenue | [SEC EDGAR XBRL](https://www.sec.gov/edgar/sec-api-documentation) | public domain |
| Token price index | [OpenRouter](https://openrouter.ai/docs/api-reference/list-available-models) | — |
| Cheapest model at a fixed ARC-AGI score | [Epoch AI — benchmarks](https://epoch.ai/benchmarks), from the [ARC Prize leaderboard](https://arcprize.org/leaderboard) | CC BY 4.0 |
| AI papers by country, most-cited AI papers (top 10% and top 1%) | [OpenAlex](https://openalex.org) | CC0 |
| arXiv submissions | [arXiv API](https://info.arxiv.org/help/api/index.html) | — |
| AI share of job postings | [Indeed Hiring Lab](https://github.com/hiring-lab/ai-tracker) | Hiring Lab terms |
| Share of US businesses using AI | [Census Bureau — BTOS](https://www.census.gov/hfp/btos/data_downloads) | public domain |
| Share of developers using AI tools | [Stack Overflow](https://survey.stackoverflow.co/), [JetBrains](https://blog.jetbrains.com/research/2025/10/state-of-developer-ecosystem-2025/), [DORA](https://dora.dev/research/) | hand-entered, cited per row |
| Preprints acknowledging AI use | [Epoch AI — AI use in research](https://epoch.ai/data/ai-research-use) | CC BY 4.0 |
| New repos in proof-assistant languages | [GitHub repository search](https://docs.github.com/en/rest/search/search#search-repositories) | — |
| Software vulnerabilities | [Epoch AI — cyber vulnerabilities](https://epoch.ai/data/cve), from the [CVE Program](https://www.cve.org/) | CC BY 4.0 |
| American public opinion | [Pew](https://www.pewresearch.org/topic/internet-technology/emerging-technology/artificial-intelligence/), [Gallup](https://www.gallup.com/topic/artificial-intelligence.aspx), [YouGov](https://yougov.com/en-us/articles/56157-americans-are-using-ai-more-often-and-are-more-negative-about-its-effects-on-society), [Epoch AI — Polling on AI usage](https://epoch.ai/data/polling) | hand-entered, cited per row (Pew, Gallup, YouGov); CC BY 4.0 (Epoch) |
| American views on AI, every two weeks | [Americans on AI](https://www.americanson.ai/) | CC BY 4.0 |
| Opposition to a nearby data center | [Heatmap Pro / Embold](https://heatmap.news/tag/data-centers), [Gallup](https://news.gallup.com/poll/709772/americans-oppose-data-centers-area.aspx), [Reuters/Ipsos](https://whbl.com/2026/06/11/americans-wary-of-ai-driven-data-center-boom-reuters-ipsos-poll-shows/) | hand-entered, cited per row |

## Not here yet

**More capability benchmarks.** The group holds three charts: Epoch's
capabilities index, METR's time horizons, which METR no longer updates, and the
maths benchmarks. LMArena's HuggingFace mirror carries dated leaderboard CSVs from May
2023 but stopped updating in August 2025, so Elo history is available but
stale, and the live source needs work. SWE-bench Verified is reconstructable from per-submission metadata in
[SWE-bench/experiments](https://github.com/SWE-bench/experiments). ARC-AGI has
no JSON endpoint — the leaderboard is embedded in the page payload.

**Geographic splits** exist only where the upstream carries a country field:
Epoch (organisation country), OpenAlex (author institutions), Indeed (per
country, no China). Benchmarks, prices and arXiv have no usable country
dimension, so those charts are single-region by necessity rather than choice.
Epoch's datacentre coverage nominally has a country column, but 68 of the ~80
tracked sites are American, so splitting it would imply a comparison the data
can't support.

**Datacentre water use** is in Epoch's schema but populated for 10 of 441
timeline rows — too sparse to plot honestly.

**Non-US polling** would need Ipsos' AI Monitor, which covers ~30 countries
annually but publishes as PDF only.
