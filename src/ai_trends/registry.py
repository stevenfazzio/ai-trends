"""The chart registry: the one file you edit to add a chart.

Each SeriesSpec pairs a fetch function with the metadata the site needs to
render it. Order within a group is the order on the page.
"""

from __future__ import annotations

from .model import Axis, Group, Line, SeriesSpec, Source
from .sources import (
    americans_on_ai,
    arxiv,
    census,
    energy_per_task,
    epoch,
    epoch_polling,
    github,
    indeed,
    manual,
    metr,
    openalex,
    openrouter,
    putnambench,
    sec,
)

EPOCH_MODELS = Source(
    "Epoch AI — Notable AI Models", "https://epoch.ai/data/ai-models", "CC BY 4.0"
)
EPOCH_HARDWARE = Source(
    "Epoch AI — Machine Learning Hardware",
    "https://epoch.ai/data/machine-learning-hardware",
    "CC BY 4.0",
)
EPOCH_DATACENTERS = Source(
    "Epoch AI — AI Data Centers", "https://epoch.ai/data/ai-data-centers", "CC BY 4.0"
)
EPOCH_COMPANIES = Source(
    "Epoch AI — AI Companies", "https://epoch.ai/data/ai-companies", "CC BY 4.0"
)
EPOCH_BENCHMARKS = Source(
    "Epoch AI — Capabilities & benchmarking", "https://epoch.ai/benchmarks", "CC BY 4.0"
)
EPOCH_POLLING = Source("Epoch AI — Polling on AI usage", epoch_polling.INDEX_URL, "CC BY 4.0")
SEC_EDGAR = Source(
    "SEC EDGAR XBRL company facts", "https://www.sec.gov/edgar/sec-api-documentation"
)
OPENALEX = Source("OpenAlex", "https://openalex.org", "CC0")
ENERGY_PER_TASK = Source("llm-energy-per-task", energy_per_task.REPO_URL, "MIT")


def _maths_benchmarks() -> list[Line]:
    """Two upstreams on one chart, ordered from competition problems to open ones."""
    return putnambench.best_share_solved() + epoch.frontiermath_best_scores()


def _us_ai_opinion() -> list[Line]:
    """The hand-entered polls, then Epoch's monthly tracker."""
    return manual.us_ai_opinion() + epoch_polling.more_concerned_than_excited()


GROUPS = [
    Group(
        "capability",
        "Capability",
        "What the models can do, as measured by people other than their makers.",
    ),
    Group(
        "compute",
        "Compute",
        "How much computation is going into training, and who is buying the hardware.",
    ),
    Group(
        "environment",
        "Environment",
        "The physical footprint: power drawn, capacity built, and efficiency gained.",
    ),
    Group(
        "economics",
        "Economics",
        "What AI costs to build and what it costs to use.",
    ),
    Group(
        "research",
        "Research",
        "Volume and geography of published AI work.",
    ),
    Group(
        "adoption",
        "Adoption",
        "Where AI is showing up outside the labs.",
    ),
    Group(
        "opinion",
        "Opinion",
        "What the public makes of it.",
    ),
]

SERIES = [
    SeriesSpec(
        id="capabilities-index",
        title="Overall capability of the best AI model to date",
        short_title="Capabilities index",
        description=(
            "Epoch's index combines a model's scores on about sixty benchmarks into one "
            "number. One line follows the best model of any kind, the other the best whose "
            "weights anyone can download. Both are running maximums, so they step up only "
            "when a new record appears."
        ),
        group="capability",
        sources=[
            Source("Epoch AI — Epoch Capabilities Index", "https://epoch.ai/eci", "CC BY 4.0")
        ],
        fetch=epoch.capabilities_index,
        y=Axis(title="Epoch Capabilities Index", tickformat=".1~f"),
        line_shape="hv",
        notes=(
            "The scale is arbitrary, set so that Claude 3.5 Sonnet scores 130 and GPT-5 "
            "scores 150. Equal steps are meant to be equal gains, but a point has no meaning "
            "of its own, so the gap is easier to read across than up: how long after one line "
            "reaches a height the other follows. Scores are uncertain by two or three points, "
            "and Epoch can revise past ones as it adds benchmarks and models. Epoch sees some "
            "evidence that open-weight models are tuned harder to benchmarks, which would "
            "make the gap look smaller than it is. Models released only to selected users "
            "count too. Each model sits at its release date, and the lines end at the newest "
            "one scored."
        ),
    ),
    SeriesSpec(
        id="task-time-horizon",
        title="Longest task a frontier model can complete",
        short_title="Task time horizon",
        description=(
            "Length of software task, measured by how long it takes a skilled human, that "
            "the best model to date completes at a given success rate. A running maximum "
            "over the models METR has evaluated."
        ),
        group="capability",
        sources=[Source("METR — Task-Completion Time Horizons", metr.PAGE_URL)],
        fetch=metr.frontier_time_horizon,
        y=Axis(title="Time horizon (minutes of human work)", log=True, tickformat=",.3~r"),
        line_shape="hv",
        notes=(
            "A thousand minutes is about seventeen hours. The tasks are mostly software "
            "engineering, machine-learning and cybersecurity problems, so this says little "
            "about other kinds of work. Each estimate is fitted from a model's pass rate "
            "across tasks of different lengths and is loose: the top of METR's confidence "
            "interval is typically three or four times the bottom, and more for the "
            "latest record-holders. METR stopped updating these figures in September 2026, "
            "so the lines end at the last model it measured, from April that year."
        ),
    ),
    SeriesSpec(
        id="maths-benchmarks",
        title="Maths problems solved by the best model to date",
        short_title="Maths problems solved",
        description=(
            "Share of each benchmark's problems solved by the best model or proving "
            "system to date, from competition problems to questions nobody had answered. "
            "A running maximum, so each line steps up only when a new record appears."
        ),
        group="capability",
        sources=[
            EPOCH_BENCHMARKS,
            Source("PutnamBench leaderboard", putnambench.LEADERBOARD_URL),
        ],
        fetch=_maths_benchmarks,
        y=Axis(title="Share of problems solved", tickformat=".1~%", rangemode="tozero"),
        line_shape="hv",
        notes=(
            "PutnamBench is every problem from the Putnam undergraduate competition written "
            "as a Lean theorem, solved when Lean accepts the proof. FrontierMath asks for "
            "automatically checked answers to hard questions, up to research level, that "
            "Epoch keeps private; Tier 4 is the hardest few dozen. Epoch corrected 42% of "
            "its problems in June 2026 and re-ran every model, placing each at its release "
            "date, so the lines start before the benchmark existed. OpenAI funded "
            "FrontierMath and has exclusive access to part of it. The Erdős set is "
            "different in kind: problems posed by Paul Erdős that were still open in "
            "August 2026, so each solution, which must be a Lean proof, is new "
            "mathematics. PutnamBench lists results reported by each system's makers, "
            "dated to when they were added, on budgets from one attempt to over a "
            "thousand dollars a problem; the benchmark gains a competition each year, and "
            "counts are shown against today's size. Lines end at the newest system tested."
        ),
    ),
    SeriesSpec(
        id="frontier-training-compute",
        title="Largest known training run, by country",
        short_title="Largest training run",
        description=(
            "Training compute of the largest model published to date, in floating-point "
            "operations. A running maximum, so the line steps up only when a bigger "
            "training run appears."
        ),
        group="compute",
        sources=[EPOCH_MODELS],
        fetch=epoch.frontier_training_compute,
        y=Axis(title="Training compute (FLOP)", log=True, tickformat=".0e"),
        line_shape="hv",
        notes=(
            "Models are attributed to the country of the first-listed organisation. "
            "Compute figures are Epoch's estimates and are frequently revised; only about "
            "half of the catalogued models carry a compute estimate at all."
        ),
    ),
    SeriesSpec(
        id="hyperscaler-capex",
        title="Quarterly capital expenditure at the big four cloud buyers",
        short_title="Hyperscaler capex",
        description=(
            "Cash spent on property, plant and equipment each quarter by Microsoft, "
            "Alphabet, Amazon and Meta — the closest public proxy for AI datacentre "
            "buildout."
        ),
        group="compute",
        sources=[SEC_EDGAR],
        fetch=sec.hyperscaler_capex,
        y=Axis(title="Capex per quarter (USD)", tickprefix="$", rangemode="tozero"),
        notes=(
            "Capex covers all property and equipment, not only AI hardware. Companies "
            "that file year-to-date cumulatives have their quarters recovered by "
            "differencing, and fiscal quarters do not align across companies."
        ),
    ),
    SeriesSpec(
        id="ai-chip-sales",
        title="Computing power of AI chips sold to date, by designer",
        short_title="AI chip sales",
        description=(
            "Running total of the AI chips each company has sold or put to its own use, "
            "counted by computing power: an H100 equivalent is the speed of one NVIDIA H100."
        ),
        group="compute",
        sources=[
            Source("Epoch AI — AI Chip Sales", "https://epoch.ai/data/ai-chip-sales", "CC BY 4.0")
        ],
        fetch=epoch.cumulative_chip_sales,
        y=Axis(title="H100 equivalents", tickformat=".3~s", rangemode="tozero"),
        notes=(
            "Epoch's estimates, pieced together from company filings, analysts and press "
            "reports; most companies do not publish chip sales. Each designer's total is "
            "uncertain by roughly 15 to 20%. Speed is peak 8-bit throughput, as quoted for "
            "the chip rather than measured on real work. The count opens with NVIDIA in 2022, "
            "adds Google late that year and the rest in 2024, so sales before then are "
            "missing, and chips since retired are not taken out. The total also includes "
            "Cambricon, whose sales are too small to draw. Quarters Epoch has only partly "
            "counted are left out."
        ),
    ),
    SeriesSpec(
        id="datacenter-power",
        title="Power capacity of tracked AI datacentres",
        short_title="Datacentre capacity",
        description=(
            "Combined nameplate power of the AI datacentres Epoch tracks, taking each "
            "site's most recent recorded capacity."
        ),
        group="environment",
        sources=[EPOCH_DATACENTERS],
        fetch=epoch.datacenter_power_capacity,
        y=Axis(title="Power capacity (MW)", tickformat=".2s", rangemode="tozero"),
        notes=(
            "Capacity the sites can draw, not the electricity they actually consume. "
            "Epoch tracks roughly eighty sites and the coverage is overwhelmingly American, "
            "so this is a floor on the global total rather than a measurement of it. Their "
            "timelines extend to 2030 because they include announced build schedules; "
            "everything after today is excluded here. As Epoch adds sites, earlier totals "
            "rise too."
        ),
    ),
    SeriesSpec(
        id="training-power-draw",
        title="Power drawn by the largest training runs",
        short_title="Training power draw",
        description=(
            "Estimated power pulled by the hardware running the largest training run "
            "published to date."
        ),
        group="environment",
        sources=[EPOCH_MODELS],
        fetch=epoch.frontier_training_power,
        y=Axis(title="Training power draw (W)", log=True, tickformat=".0e"),
        line_shape="hv",
        notes=(
            "A running maximum over the models Epoch has power estimates for, which is "
            "roughly a fifth of the catalogue. This is instantaneous draw during training, "
            "not total energy consumed, and says nothing about inference — which is now the "
            "larger share of the industry's electricity use."
        ),
    ),
    SeriesSpec(
        id="chip-energy-efficiency",
        title="Compute per watt of the best AI accelerator",
        short_title="Compute per watt",
        description=(
            "Peak throughput divided by rated power, for the most efficient accelerator "
            "released to date: once counting only tensor FP16/BF16 arithmetic, and once "
            "at whichever precision each chip is fastest."
        ),
        group="environment",
        sources=[EPOCH_HARDWARE],
        fetch=epoch.chip_energy_efficiency,
        y=Axis(title="Operations per second per watt", log=True, tickformat=".0e"),
        line_shape="hv",
        notes=(
            "Vendor-quoted peak throughput over rated TDP, so both lines are spec-sheet "
            "ceilings rather than efficiency on a real workload. The FP16 line holds "
            "precision fixed to keep the comparison like for like, which leaves out "
            "whatever newer chips gain by computing at 8 or 4 bits. The any-precision "
            "line is Epoch's own efficiency figure: each chip's highest quoted throughput "
            "in any number format, counting a 4-bit operation the same as a 16-bit one. "
            "Several of its records were set by small, low-power inference chips rather "
            "than training hardware. The gap between the lines is what lower precision "
            "buys, and only a workload that tolerates it gets that gain."
        ),
    ),
    SeriesSpec(
        id="energy-per-task",
        title="Least energy for an open model to do a short task",
        short_title="Energy per short task",
        description=(
            "Least GPU energy per item among open-weight models released to date that do a "
            "task at least as well as Mistral-7B did in September 2023. A running minimum, so "
            "each line steps down only when a more frugal model is as good. The shading is the "
            "range when the model to match is any of five from 2023."
        ),
        group="environment",
        sources=[ENERGY_PER_TASK],
        fetch=energy_per_task.least_energy_short_answers,
        y=Axis(title="GPU energy per item", log=True, tickformat=".3~r", ticksuffix=" J"),
        line_shape="hv",
        notes=(
            "Measured for this site, like the next chart and unlike everything else here: 88 "
            "open-weight models of up to 16 billion parameters, run on one NVIDIA L40S and "
            "metered at the card. Every model shares today's hardware, so the fall is models "
            "needing less computation to do as well, not chips improving. GPU only and fully "
            "batched, so a floor on what a real service draws. As measured in December 2026, "
            "energy has fallen 5.5 times for passages (1.6 to 6.7 across the five models), 7.2 "
            "for messages (2.9 to 11.9) and 5.5 for function calls (5.5 to 22.6). Few models "
            "from 2023 were measured; from the end of that year, where the shading starts, the "
            "falls are 2.3 (1.6 to 3.7), 7.2 (2.9 to 7.3) and 5.5 (5.5 to 14.0). For passages "
            "and messages, this way of setting the bar was chosen after the first results were "
            "in. The tasks, from SQuAD, Banking77 and the Berkeley Function-Calling "
            "Leaderboard, differ in length, so the lines' heights are not comparable. A hollow "
            "circle is a step too close in score to be sure of."
        ),
    ),
    SeriesSpec(
        id="energy-maths-code",
        title="Least energy for an open model to solve a maths problem or write code",
        short_title="Energy for maths and code",
        description=(
            "The same measure as the chart above, for two tasks with longer answers: school-level "
            "word problems, and short Python functions that have to pass their tests. Least GPU "
            "energy per item among open-weight models released to date that do at least as well "
            "as Mistral-7B did in September 2023, shaded with the range for five models from 2023."
        ),
        group="environment",
        sources=[ENERGY_PER_TASK],
        fetch=energy_per_task.least_energy_worked_answers,
        y=Axis(title="GPU energy per item", log=True, tickformat=".3~r", ticksuffix=" J"),
        line_shape="hv",
        notes=(
            "Measured on the same card and in the same way as the chart above. As of December "
            "2026, energy has fallen 3.4 times for maths (2.7 to 13.1 across the five models) and "
            "11.2 for code (4.8 to 42.6). The first step for code, from 21 joules to 9, came "
            "within five weeks, from a small model made for coding. From the end of 2023, where "
            "the shading starts, the falls are 2.8 (2.7 to 7.2) and 4.8 (4.8 to 9.4). Code has no "
            "shading until 2026 because all five models give the same line until then. The "
            "smallest models answer faster than the machine can feed the card, which draws power "
            "while it waits, so their energy is overstated and the recent falls understated. "
            "Sixteen models were also measured thinking before they answer in maths, and seven in "
            "code, with the thinking charged for. None set a step. The maths problems were "
            "written for this and are new to every model. The code problems, from MBPP+ and "
            "HumanEval+, are public, and newer models may have trained on them. A hollow circle "
            "is a step too close in score to be sure of."
        ),
    ),
    SeriesSpec(
        id="nvidia-revenue",
        title="NVIDIA quarterly revenue",
        short_title="NVIDIA revenue",
        description="Total revenue per fiscal quarter, as filed.",
        group="economics",
        sources=[SEC_EDGAR],
        fetch=sec.nvidia_revenue,
        y=Axis(title="Revenue per quarter (USD)", tickprefix="$", rangemode="tozero"),
        notes="Total company revenue; NVIDIA's datacentre segment is not broken out in XBRL.",
    ),
    SeriesSpec(
        id="ai-funding",
        title="Cumulative equity raised by the largest AI companies",
        short_title="AI company funding",
        description="Running total of disclosed equity funding, by company.",
        group="economics",
        sources=[EPOCH_COMPANIES],
        fetch=epoch.cumulative_ai_funding,
        y=Axis(title="Equity raised to date (USD)", tickprefix="$", rangemode="tozero"),
        line_shape="hv",
        notes=(
            "Equity only — debt financing, which has become a large part of how datacentre "
            "buildout is paid for, is excluded. Epoch tracks disclosed rounds at major "
            "companies rather than the whole market, and rounds are dated to close."
        ),
    ),
    SeriesSpec(
        id="ai-company-revenue",
        title="Annualised revenue of AI companies",
        short_title="AI company revenue",
        description=(
            "Reported revenue run rate, by company: a recent month or quarter scaled up "
            "to a full year."
        ),
        group="economics",
        sources=[EPOCH_COMPANIES],
        fetch=epoch.annualized_revenue,
        y=Axis(title="Annualised revenue (USD)", log=True, tickprefix="$"),
        notes=(
            "Run rates, not booked revenue: a company growing fast will have earned far "
            "less over the past year than its run rate suggests. Most figures come from "
            "press reports rather than company disclosures, and companies do not define "
            "run rate or ARR the same way. Each marker is one report and the lines "
            "between them are interpolation. Companies with fewer than three reports are "
            "left out, as are figures covering a single product."
        ),
    ),
    SeriesSpec(
        id="token-price-index",
        title="Price of a million input tokens",
        short_title="Token prices",
        description=(
            "Percentiles of prompt pricing across every text model listed on OpenRouter, "
            "tracking the market rather than any single model."
        ),
        group="economics",
        sources=[
            Source(
                "OpenRouter model catalogue",
                "https://openrouter.ai/docs/api-reference/list-available-models",
            )
        ],
        fetch=openrouter.token_price_index,
        y=Axis(title="USD per million input tokens", log=True, tickformat="$.2f"),
        mode="append",
        notes=(
            "OpenRouter publishes current prices only, so this series starts the day "
            "collection began and gains one observation per day. It has no history "
            "before then."
        ),
    ),
    SeriesSpec(
        id="arc-agi-cost-at-score",
        title="Cheapest model to reach a fixed ARC-AGI score",
        short_title="ARC-AGI cost",
        description=(
            "Lowest cost per task among models released to date that solve at least a "
            "given share of ARC-AGI-1. A running minimum, so each line steps down only "
            "when something cheaper clears the bar."
        ),
        group="economics",
        sources=[
            EPOCH_BENCHMARKS,
            Source("ARC Prize leaderboard", "https://arcprize.org/leaderboard"),
        ],
        fetch=epoch.arc_agi_cost_at_score,
        y=Axis(title="Cost per task (USD)", log=True, tickformat="$,.3~r"),
        line_shape="hv",
        notes=(
            "The costs are those ARC Prize reports for each model and reasoning setting "
            "it tests, republished by Epoch with release dates; entries with no reported "
            "cost are left out. A price is not a cost of production: it carries margins "
            "and pricing decisions as well as hardware and electricity, so this is what "
            "the work costs to buy. Models sit at their release date rather than the date "
            "they were tested, and the lines end at the newest model with a reported cost "
            "rather than today. ARC-AGI-1 is a set of abstract visual puzzles, so this "
            "says little about other kinds of work."
        ),
    ),
    SeriesSpec(
        id="ai-publications-by-country",
        title="AI papers published per year, by country",
        short_title="AI papers by country",
        description=(
            "Works whose primary topic is in artificial intelligence or computer vision, "
            "counted by the countries of their authors' institutions."
        ),
        group="research",
        sources=[OPENALEX],
        fetch=openalex.ai_publications_by_country,
        y=Axis(title="Papers per year", tickformat=".2s", rangemode="tozero"),
        notes=(
            "A paper with authors in several countries counts once for each, so the "
            "lines are not a partition. 'Rest of world' excludes any paper with a US or "
            "Chinese author. Papers with no country recorded for any author appear in "
            "none of the lines; they are roughly 12% to 30% of the total, depending on "
            "the year. Recent years keep growing as indexing catches up. The count "
            "combines two OpenAlex subfields, Artificial Intelligence and Computer "
            "Vision and Pattern Recognition. China's lead is much larger with vision "
            "included than without it. Both subfields are broader than their names: "
            "they also take in topics such as AI ethics, educational technology, "
            "augmented reality and image encryption."
        ),
    ),
    SeriesSpec(
        id="ai-top-cited-by-country",
        title="Share of the most-cited AI papers, by country",
        short_title="Most-cited papers",
        description=(
            "Of each year's AI and computer vision papers that rank in the top 10% by "
            "citations, the percentage with an author at an institution in each country."
        ),
        group="research",
        sources=[OPENALEX],
        fetch=openalex.top_10_percent_share_by_country,
        y=Axis(title="Share of top-10% papers (%)", tickformat=".1~f", rangemode="tozero"),
        notes=(
            "Citations measure attention, not quality, and researchers favour work from "
            "their own country when citing, most strongly in China (Qiu, Steinwender and "
            "Azoulay, NBER working paper 32468), which flatters its share here. OpenAlex "
            "ranks each paper against others of the same type, year and subfield, by "
            "citations in its publication year and the three after. The latest years are "
            "still inside that window, so their shares will move. The chart stops a year "
            "before the paper count does, because the newest papers have had little time to "
            "be cited. A paper with authors in several countries counts for each, so the "
            "lines add up to more than 100%. The few percent of top-cited papers with no "
            "country recorded are left out. The result depends on where the lines are "
            "drawn: China passes the US later if computer vision is left out, or if only "
            "the top 1% are counted, as in the next chart."
        ),
    ),
    SeriesSpec(
        id="ai-top-1-percent-cited-by-country",
        title="Share of the top 1% most-cited AI papers, by country",
        short_title="Most-cited, top 1%",
        description=(
            "The same measure as the chart above, for the top 1% by citations instead of "
            "the top 10%."
        ),
        group="research",
        sources=[OPENALEX],
        fetch=openalex.top_1_percent_share_by_country,
        y=Axis(title="Share of top-1% papers (%)", tickformat=".1~f", rangemode="tozero"),
        notes=(
            "Counted in the same way as the chart above, and the same cautions apply. "
            "There are about a tenth as many papers here, from roughly 1,000 in 2010 to "
            "2,700 in 2024, so a gap of a point or two between lines, or a wobble of that "
            "size from one year to the next, may be chance. Leaving out computer vision "
            "matters more here than in the top 10%: without it, the US stays well ahead "
            "of China in every year."
        ),
    ),
    SeriesSpec(
        id="arxiv-submissions",
        title="arXiv submissions per month, by category",
        short_title="arXiv submissions",
        description="New submissions to the main AI-adjacent arXiv categories each month.",
        group="research",
        sources=[Source("arXiv API", "https://info.arxiv.org/help/api/index.html")],
        fetch=arxiv.monthly_submissions,
        y=Axis(title="Submissions per month", tickformat=".2s", rangemode="tozero"),
        notes=(
            "Counted by submission date and primary-or-cross-listed category, so a paper "
            "in both cs.LG and cs.CL appears in both lines. The newest month is dropped "
            "because cross-lists keep landing for weeks after a month closes."
        ),
    ),
    SeriesSpec(
        id="ai-job-postings",
        title="Share of job postings mentioning AI",
        short_title="AI job postings",
        description=(
            "Percentage of postings on Indeed containing AI or generative-AI terms, "
            "averaged by month."
        ),
        group="adoption",
        sources=[
            Source("Indeed Hiring Lab — AI tracker", indeed.REPO_URL, "Indeed Hiring Lab terms")
        ],
        fetch=indeed.ai_share_of_job_postings,
        y=Axis(title="Share of postings (%)", tickformat=".2f", rangemode="tozero"),
        notes=(
            "Indeed's country coverage does not include China. The measure is keyword "
            "based, so it tracks how often employers mention AI, not how many jobs "
            "actually involve it."
        ),
    ),
    SeriesSpec(
        id="business-ai-use",
        title="Share of US businesses using AI",
        short_title="Business AI use",
        description=(
            "Percentage of firms telling the Census Bureau they used AI in the last two "
            "weeks, and the percentage expecting to within six months."
        ),
        group="adoption",
        sources=[
            Source("US Census Bureau — Business Trends and Outlook Survey", census.DOWNLOADS_URL)
        ],
        fetch=census.business_ai_use,
        y=Axis(title="Share of businesses (%)", tickformat=".1f", rangemode="tozero"),
        notes=(
            "The jump in late 2025 is a change of question, not of behaviour. Until "
            "October 2025 the survey asked about AI used in producing goods or services; "
            "from November it asks about AI used in any business function, and the "
            "broader wording draws many more yeses. Read each pair of lines on its own. "
            "The gap between them is the federal shutdown, when nothing was collected."
        ),
    ),
    SeriesSpec(
        id="developer-ai-use",
        title="Share of developers using AI tools",
        short_title="Developer AI use",
        description=(
            "Percentage of respondents to three recurring developer surveys who say they "
            "use AI tools in their work."
        ),
        group="adoption",
        sources=[
            Source("Stack Overflow Developer Survey", "https://survey.stackoverflow.co/"),
            Source(
                "JetBrains State of Developer Ecosystem",
                "https://blog.jetbrains.com/research/2025/10/state-of-developer-ecosystem-2025/",
            ),
            Source("DORA", "https://dora.dev/research/"),
        ],
        fetch=manual.developer_ai_use,
        y=Axis(title="% of respondents", tickformat=".3~r", rangemode="tozero"),
        notes=(
            "Each survey asks its own question of its own sample, so compare the lines' "
            "direction more than their heights. Stack Overflow asked whether people use "
            "AI tools in their development process the same way from 2023 to 2025; it "
            "recruits through its own site, whose users are falling away, and its "
            "respondents fell from 89,000 in 2023 to 31,000 in 2026. JetBrains reweights "
            "its sample to correct for its own users. DORA, run by Google Cloud, surveys "
            "a few thousand professionals. A hollow circle is a figure asked differently "
            "from the rest of its line: Stack Overflow's 2026 question covers AI tools or "
            "agents at work, JetBrains' 2026 figure counts professional developers using "
            "coding agents at least weekly, and DORA's 2024 figure counts reliance on AI "
            "for any of a list of daily tasks. Points sit at the middle of each survey's "
            "fieldwork, and every figure's citation is in manual/developer-ai-use.csv."
        ),
    ),
    SeriesSpec(
        id="papers-acknowledging-ai",
        title="Preprints whose authors acknowledge using AI, by field",
        short_title="AI use in papers",
        description=(
            "Share of each month's new preprints that say a large language model was used, "
            "for anything from polishing the writing to doing the research. Mathematics, "
            "statistics and physics are counted on arXiv, biology on bioRxiv."
        ),
        group="adoption",
        sources=[
            Source(
                "Epoch AI — AI use in research",
                "https://epoch.ai/data/ai-research-use",
                "CC BY 4.0",
            )
        ],
        fetch=epoch.papers_acknowledging_ai,
        y=Axis(title="Share of preprints (%)", tickformat=".1~f", rangemode="tozero"),
        notes=(
            "This is what authors say, not what they do, so the lines follow changing habits "
            "of disclosure as well as changing use. arXiv has asked authors to report "
            "significant use of generative AI since January 2023, so no new rule explains the "
            "rise in 2026. But in May 2026 it threatened a year's ban for papers containing "
            "unchecked AI output, which may have prompted more authors to say so. An AI "
            "model reads each paper to decide; an Epoch researcher agreed with 95% of a "
            "sample of its decisions. Epoch reads the latest version of a paper but counts it "
            "in the month it first appeared, so past months can rise."
        ),
    ),
    SeriesSpec(
        id="proof-assistant-repos",
        title="New GitHub repositories written for a proof assistant",
        short_title="Proof-assistant repos",
        description=(
            "Public repositories whose main language is Lean, Rocq, Isabelle or Agda, per "
            "million new public repositories, over the three months to each date. Lean is "
            "the language AI theorem provers mostly write in; the others are there for "
            "comparison."
        ),
        group="adoption",
        sources=[Source("GitHub repository search", github.DOCS_URL)],
        fetch=github.proof_assistant_repo_share,
        y=Axis(title="Per million new repositories", log=True, tickformat=",.3~r"),
        notes=(
            "Dividing by every new public repository takes out GitHub's own growth: "
            "half a million a month in 2016, more than eleven million by late 2026. A "
            "repository counts only if most of its code is in the language, as GitHub "
            "detects it, and forks are left out. GitHub does not tell Lean 3 from Lean 4, "
            "and still calls Rocq by its old name, Coq. Many repositories are coursework "
            "or experiments, and a class that gives every student a repository shows up "
            "as a hump, as in Lean in early 2020. GitHub gives a repository a language "
            "only once code is pushed to it, so the latest months can still rise. "
            "Nothing here says who or what wrote the code."
        ),
    ),
    SeriesSpec(
        id="software-vulnerabilities",
        title="Software vulnerabilities published each month",
        short_title="Vulnerabilities",
        description=(
            "Security flaws added each month to the CVE list, the public catalogue that "
            "software makers and researchers report to, and those among them rated high or "
            "critical."
        ),
        group="adoption",
        sources=[
            Source("Epoch AI — Cyber vulnerabilities", "https://epoch.ai/data/cve", "CC BY 4.0"),
            Source("CVE Program", "https://www.cve.org/"),
        ],
        fetch=epoch.published_vulnerabilities,
        y=Axis(title="Vulnerabilities per month", tickformat=",", rangemode="tozero"),
        notes=(
            "Counts vulnerabilities published, not flaws created or attacks. AI tools that "
            "find bugs are a likely cause of the rise in 2026, but the data does not record "
            "how each one was found, and companies may also be disclosing more. Reporting "
            "habits differ and change: Linux began assigning its own entries in February "
            "2024 and has since listed thousands of routine fixes. The high-or-critical line "
            "starts in 2024 because many earlier entries, nearly two-thirds of those from "
            "2020, have no severity score. The month in progress is left out."
        ),
    ),
    SeriesSpec(
        id="us-ai-opinion",
        title="American public opinion on AI",
        short_title="US opinion on AI",
        description=(
            "Repeated poll questions on how the US public feels about AI: Pew's and "
            "Gallup's, asked about once a year, YouGov's, asked every few months since "
            "2024, and the monthly tracker Epoch AI began with Ipsos in October 2026."
        ),
        group="opinion",
        sources=[
            Source(
                "Pew Research Center",
                "https://www.pewresearch.org/topic/internet-technology/emerging-technology/artificial-intelligence/",
            ),
            Source("Gallup", "https://www.gallup.com/topic/artificial-intelligence.aspx"),
            Source(
                "YouGov",
                "https://yougov.com/en-us/articles/56157-americans-are-using-ai-more-often-and-are-more-negative-about-its-effects-on-society",
            ),
            EPOCH_POLLING,
        ],
        fetch=_us_ai_opinion,
        y=Axis(title="% of US adults", tickformat=".0f", rangemode="tozero"),
        notes=(
            "The Pew, Gallup and YouGov figures are hand-entered from published releases — "
            "none offers a machine-readable feed — with every figure's citation recorded "
            "alongside it in manual/us-ai-opinion.csv. Pew worded its first reading, in "
            "2021, differently: it asked about 'artificial intelligence computer programs' "
            "after a sentence saying what they do, and has asked about 'artificial "
            "intelligence (AI)' since. Pew reports the two as one trend, but some of the "
            "change after 2021 could come from the wording. YouGov surveys adult citizens "
            "from a panel people sign up for, where the other pollsters recruit at random. "
            "Its June 2024 and December 2026 readings come from its poll with The "
            "Economist and the rest from its own surveys; those two have the lowest "
            "positive shares, so part of the latest drop may be the change of survey. "
            "The Epoch AI line is read from the "
            "CSV Epoch publishes for each wave of its tracker: about 2,000 US adults from "
            "Ipsos' KnowledgePanel, fielded over a few days each month since October 2026, "
            "with each point at the middle of the fieldwork. Epoch asks Pew's question word "
            "for word but adds a 'Not sure' answer, which about one respondent in five took "
            "in the first wave, where Pew offers only more excited, more concerned and "
            "equally both. That is why the Epoch line runs several points below Pew's, and "
            "why the two are never joined up. The lines come from different surveys with "
            "different question wording and sampling, so read the movement within a line "
            "and not the gaps between them."
        ),
    ),
    SeriesSpec(
        id="americans-on-ai",
        title="American views on AI, every two weeks",
        short_title="US opinion, biweekly",
        description=(
            "Share of US adults giving four answers in a survey that has asked the same "
            "questions every two weeks since June 2026: how they feel about AI's growing "
            "role in society, whether it already escapes its developers' intentions, and "
            "how much its harms should matter to government."
        ),
        group="opinion",
        sources=[
            Source(
                "Americans on AI — Athena Insights, fielded by NORC",
                americans_on_ai.PAGE_URL,
                "CC BY 4.0",
            )
        ],
        fetch=americans_on_ai.views_by_wave,
        y=Axis(title="% of US adults", tickformat=".0f", rangemode="tozero"),
        notes=(
            "Each wave interviews about 1,000 to 2,400 adults from AmeriSpeak, a panel NORC "
            "at the University of Chicago recruits at random, and each point sits at the "
            "middle of the fieldwork. Margins of error run from about two to five points, "
            "so a move of a few points between two waves may be noise. Concerned and "
            "excited each add the 'very' and 'somewhat' answers to one question. The third "
            "line is the share answering 'already happening' when asked how likely 'AI "
            "systems behaving in ways their developers did not intend' is over the next 20 "
            "years; most of the rest call it likely. The fourth is the share calling "
            "'dealing with harms from artificial intelligence' a top priority for "
            "government, one of seven issues asked about. Pew and Epoch offer a middle "
            "answer, equally concerned and excited, and this survey does not, so the "
            "levels here should not be set against the chart above."
        ),
    ),
    SeriesSpec(
        id="us-data-center-opinion",
        title="Americans opposed to a data center near them",
        short_title="Data center opposition",
        description=(
            "Share of US respondents who would oppose a data center being built near "
            "where they live. One pollster has asked the same question repeatedly since "
            "the summer of 2025; two others have asked once."
        ),
        group="opinion",
        sources=[
            Source("Heatmap Pro / Embold Research", "https://heatmap.news/tag/data-centers"),
            Source(
                "Gallup",
                "https://news.gallup.com/poll/709772/americans-oppose-data-centers-area.aspx",
            ),
            Source(
                "Reuters/Ipsos",
                "https://whbl.com/2026/06/11/americans-wary-of-ai-driven-data-center-boom-reuters-ipsos-poll-shows/",
            ),
        ],
        fetch=manual.us_data_center_opinion,
        y=Axis(title="% of respondents", tickformat=".0f", rangemode="tozero"),
        notes=(
            "Embold Research, polling for Heatmap Pro, has asked registered voters "
            "'Would you support or oppose a data center being built near where you "
            "live?' five times since August 2025, by text-to-web, with the wording "
            "unchanged. The share in favour fell from 44% to 21% over the first three "
            "waves; Heatmap did not publish it for the last two. Heatmap Pro is a paid "
            "product, so only the headline figures in Heatmap's articles are recorded "
            "here, and the February 2026 fieldwork dates were not published. The hollow "
            "circles are other pollsters' single readings, each with its own wording "
            "and sample: Gallup asked 1,000 adults by telephone whether they would "
            "oppose an AI data center in their area, and Reuters/Ipsos asked 4,531 "
            "people about one in their community. Points sit at the middle of each "
            "poll's fieldwork, and every figure's citation is in "
            "manual/us-data-center-opinion.csv."
        ),
    ),
]
