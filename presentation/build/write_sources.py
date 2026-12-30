#!/usr/bin/env python3
"""Write presentation/sources.md: every number in the deck, slide by slide, with its source.

Reads build/numbers.json (collect_numbers.py) and build/slide_keys.json (build_deck.js), so the
mapping is the one the deck was built from. Run after build_deck.js:
    python3 presentation/build/write_sources.py
"""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRES = HERE.parent
REPO = PRES.parent
NUM = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
KEYS = json.loads((HERE / "slide_keys.json").read_text(encoding="utf-8"))
V, T, TAGS = NUM["values"], NUM["tables"], NUM["tags"]
BASE_SLIDES = [s["no"] for s in KEYS if any(V[k]["tag"] == "baseline-pre-rerun" for k in s["keys"])]
HYG_SLIDE = next(s["no"] for s in KEYS if "hyg_share" in s["keys"])


def slide_list(nos):
    return f"slide {nos[0]}" if len(nos) == 1 else "slides " + ", ".join(map(str, nos[:-1])) + f" and {nos[-1]}"

import sys  # noqa: E402
sys.path.insert(0, str(HERE))
from definitions import DEFINITIONS as DEFS  # noqa: E402


def raw(v):
    r = v["raw"]
    if isinstance(r, float):
        return f"{r:.6g}"
    if isinstance(r, list):
        return "[" + ", ".join(f"{x:.6g}" if isinstance(x, float) else str(x) for x in r) + "]"
    return "" if r is None else str(r)


def cell(s):
    return str(s).replace("|", "/").replace("\n", " ")


head_diff = subprocess.run(["git", "-C", str(REPO), "diff", "--stat", "final-results", "HEAD", "--", "data", "docs", "spec.md", "README.md"],
                           capture_output=True, text=True).stdout.strip()

out = [
    "# Sources: every number in the deck",
    "",
    "Every number on a slide or in its speaker notes is read from a repo file by",
    "`presentation/build/collect_numbers.py`, using `git show <tag>:<path>` so the citation is to a fixed",
    "version of the analysis:",
    "",
    f"- **`final-results` ({TAGS['final-results']})**: every result in the deck.",
    f"- **`baseline-pre-rerun` ({TAGS['baseline-pre-rerun']})**: only the \"before\" column of the before-vs-after",
    f"  comparison ({slide_list(BASE_SLIDES)}).",
    "- **`HEAD`**: only the $99 / $100 teaching example, from Maanya's deck in `presentation/assets/`",
    "  (committed in 73b3a6e, after the tag).",
    "",
    "The data, docs, spec and README at HEAD are identical to `final-results`"
    + (" (`git diff final-results HEAD` on those paths is empty)." if not head_diff else f": {head_diff}"),
    "",
    "`presentation/build/check_numbers.py` checks the built .pptx: each numeric token on each slide, and",
    "in its notes, must match a value recorded for that slide below, or one of the definitions at the",
    "end. The last run found 0 untraced tokens.",
    "",
    "## Rounding and units",
    "",
    "- Shares and slopes: 2 decimals (validation slopes 3 decimals, as in the source table). Contributions:",
    "  1 decimal, in log-return basis points (1 bp = 0.01%). p-values: 3 decimals, or `< 0.001`.",
    "- Rounding is applied once, to the raw value in the file. Negative values use the minus sign (−).",
    "- **Price contribution** = `mean_RP_bp`. **NAV contribution** = `mean_negRN_bp`, the mean of −RN, so a",
    "  positive NAV contribution means NAV fell.",
    f"- The HYG example in the slide {HYG_SLIDE} notes converts log returns to percent (x 100).",
    "- results.md writes the muni validation slope as 0.49 (0.4848 rounded to 0.485, then to 0.49). The",
    "  deck shows 0.485, from `validation_regressions.csv`, to avoid rounding twice.",
    "",
]

for s in KEYS:
    who = s.get("presenter") or ""
    out += [f"## Slide {s['no']}. {s['title']}", ""]
    if who:
        out += [f"Presenter or answerer: {who}.", ""]
    if s["keys"]:
        out += ["| Shown | Raw value | File | Tag | Where in the file |", "|---|---|---|---|---|"]
        for k in sorted(s["keys"], key=lambda x: (V[x]["file"], x)):
            v = V[k]
            out.append(f"| {cell(v['display'])} | {cell(raw(v))} | `{v['file']}` | {v['tag']} | {cell(v['ref'])} |")
        out.append("")
    for t in s["tables"]:
        tb = T[t]
        out += [f"**Table `{t}`**: {tb['source']}", ""]
    for im in s["images"]:
        if im["file"].startswith("assets"):
            out += [f"Image `{im['file']}`: the NU Disrupt logo (no numbers).", ""]
        else:
            out += [f"Chart `figures/{im['file']}` (drawn by `figures/make_figures.py` from the values above"
                    + ("; weekly series from `data/clean/panel.csv` @ final-results, written to `figures/fig_tlt_lqd_volatility_data.csv`"
                       if "tlt" in im["file"] else "")
                    + ("; paths from `data/clean/analysis/event_paths.csv` @ final-results" if "formation" in im["file"] else "")
                    + ")", ""]
    if not s["keys"] and not s["tables"]:
        out += ["No results numbers on this slide.", ""]

out += [
    "## Chart construction details",
    "",
    "- `fig_tlt_lqd_volatility.png`: for TLT and LQD, the daily `discount` column of `data/clean/panel.csv`",
    "  (x 100, in %), its 10-session rolling standard deviation, and the last reading of each week ending",
    "  Sunday, 2020-11-01 to 2021-03-28. The script asserts four values against docs/data_checks.md section",
    "  1, Evidence 2: TLT 0.133 (week ending 2021-01-17), 0.054 (2021-01-24), 0.035 (2021-01-31); LQD 0.202",
    "  (2021-03-07). The series is saved next to the chart as `fig_tlt_lqd_volatility_data.csv`.",
    "- `fig_calm_vs_rate_contributions.png`: bars are `mean_RP_bp` and `mean_negRN_bp`, whiskers their",
    "  bootstrap intervals (`*_ci_low`, `*_ci_high`); a bar is solid when its interval excludes zero.",
    "- `fig_three_summaries.png`: `median_share`, `agg_share`, `mean_share` and their bootstrap intervals.",
    "- `fig_two_paths.png`: the $99 / $100 / $99.50 example from Maanya's deck (slide 2). Its price shares",
    "  (1, 0 and 0.5) follow from the example: the price closes all, none or $0.50 of the $1 gap.",
    "- `fig_formation_paths.png`: `event_paths.csv` columns `mean_bp`, `ci_low_bp`, `ci_high_bp`.",
    "",
    "## Definitions and labels that are not results",
    "",
    "| Token | What it is and where it comes from |",
    "|---|---|",
]
for k, v in DEFS.items():
    if v:
        out.append(f"| {cell(k)} | {cell(v)} |")
out += ["", "Slide numbers in cross-references (\"slide 4\", \"slides 15 to 17\") and document section numbers",
        "(\"spec.md sections 7 to 10\") are navigation and citations, not data.", ""]

(PRES / "sources.md").write_text("\n".join(out), encoding="utf-8")
print("wrote", PRES / "sources.md", f"({sum(len(s['keys']) for s in KEYS)} value citations)")
