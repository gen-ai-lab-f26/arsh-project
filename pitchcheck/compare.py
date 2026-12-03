"""Compare each claim from a pitch with the issuer's filing figure.

Code alone decides the status. A claim matches when it is within 1% of the
filing, or within the rounding of the number as the pitch wrote it.
"""

from __future__ import annotations

import re
from datetime import date, timedelta

from pitchcheck.extract import SCALES
from pitchcheck.sec import Figure, period_figure

TOLERANCE = 0.01
ORDER = {"differs": 0, "not found": 1, "matches": 2, "not a filing figure": 3}


def _rounding_slack(as_written: str, scale: float) -> float:
    """Half of the last digit shown: "$2.1bn" could be anything from 2.05 to 2.15."""
    number = re.search(r"\d[\d,]*(?:\.(\d+))?", as_written or "")
    decimals = len(number.group(1)) if number and number.group(1) else 0
    return 0.5 * 10 ** (-decimals) * scale


def _hint(claim, pitch_value, fig, slack, cik, facts, as_of) -> str:
    """A likely reason for a difference, when code can see one."""
    if fig.value and pitch_value:
        ratio = pitch_value / fig.value
        if abs(ratio * 1000 - 1) < 0.02 or abs(ratio / 1000 - 1) < 0.02:
            return "Looks like a units slip: the two numbers are 1,000 times apart. Check millions against billions."
    if claim["period_type"] in {"Q", "YTD", "LTM", "FY"} and fig.end:
        end = date.fromisoformat(fig.end)
        year_ago = (end - timedelta(days=365)).isoformat()
        prior_fy = (date.fromisoformat(fig.start) - timedelta(days=1)).isoformat() if fig.start else None
        candidates = [(claim["period_type"], year_ago, "the same period a year earlier")]
        if prior_fy and claim["period_type"] != "FY":
            candidates.append(("FY", prior_fy, "the last full fiscal year"))
        for kind, when, words in candidates:
            other = period_figure(cik, facts, claim["metric"], kind, when, as_of)
            if other.found and abs(pitch_value - other.value) <= max(slack, TOLERANCE * abs(other.value)):
                return f"The pitch's number equals the filing figure for {words}. It may be out of date."
    return ""


def check_claims(claims: list[dict], cik: int, facts: dict, as_of: str | None) -> list[dict]:
    rows = []
    for claim in claims:
        row = {
            "metric": claim["metric"],
            "period_type": claim["period_type"],
            "period_end": claim["period_end"],
            "as_written": claim["as_written"],
            "label": str(claim.get("label") or ""),
            "unit": {"bn": "bn", "m": "m", "k": "k", "one": ""}[claim["scale"]],
            "hint": "",
            "tag": "",
            "quote": claim.get("quote", ""),
            "slide": claim.get("slide"),
            "filing_value": None,
            "difference": None,
            "sources": [],
            "note": "",
        }
        if claim["metric"] == "non_gaap":
            row["status"] = "not a filing figure"
            row["note"] = "A non-GAAP measure. Filings do not report it, so it is not checked."
            rows.append(row)
            continue

        scale = SCALES[claim["scale"]]
        pitch_value = float(claim["value"]) * scale
        kind = "instant" if claim["period_type"] == "POINT" else claim["period_type"]
        fig: Figure = period_figure(cik, facts, claim["metric"], kind, claim["period_end"], as_of)
        if not fig.found:
            row["status"] = "not found"
            row["note"] = fig.note
            rows.append(row)
            continue

        slack = max(TOLERANCE * abs(fig.value), _rounding_slack(claim["as_written"], scale))
        row["filing_value"] = fig.value / scale
        row["difference"] = (pitch_value - fig.value) / fig.value if fig.value else None
        row["status"] = "matches" if abs(pitch_value - fig.value) <= slack else "differs"
        row["sources"] = fig.sources
        row["note"] = fig.note
        if "worked out" in fig.note:
            row["tag"] = "Derived"
        elif fig.period == "LTM" and len(fig.sources) > 1:
            row["tag"] = "LTM, built from three filed figures"
        if claim["metric"] == "debt":
            row["note"] = (row["note"] + " " if row["note"] else "") + (
                "Filings carry debt at book value, which can sit a little below face value."
            )
        if row["status"] == "differs":
            row["hint"] = _hint(claim, pitch_value, fig, slack, cik, facts, as_of)
        rows.append(row)
    rows.sort(key=lambda r: (ORDER[r["status"]], r["metric"], r["period_end"]))
    return rows
