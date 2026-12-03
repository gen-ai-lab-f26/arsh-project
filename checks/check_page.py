"""Check the result page without calling a model.

Run it:  python checks/check_page.py

A fixed list of claims stands in for what the model would list from a deck.
The figures are a public company's, as of filings made by November 24, 2026.
Code looks each one up in SEC data and builds the page, and this checks what
the page says.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app  # noqa: E402
from pitchcheck.compare import check_claims  # noqa: E402
from pitchcheck.sec import load_issuer  # noqa: E402


def claim(metric, kind, end, value, scale, written, label, slide=5):
    return {
        "metric": metric, "period_type": kind, "period_end": end, "value": value, "scale": scale,
        "as_written": written, "label": label, "quote": f"{label} {written}", "slide": slide,
    }


CLAIMS = [
    claim("revenue", "Q", "2026-09-30", 108.4, "bn", "$108.4bn", "Q3 revenue", 4),
    claim("revenue", "Q", "2026-09-30", 108.4, "m", "$108.4m", "Q3 revenue (units slip)", 4),
    claim("revenue", "LTM", "2026-09-30", 418.2, "bn", "418.2", "Revenue"),
    claim("revenue", "Q", "2025-12-31", 105.7, "bn", "$105.7bn", "Q4 revenue"),
    claim("cash_from_operations", "YTD", "2026-09-30", 10.6, "bn", "$10.6bn", "Cash from operations", 4),
    claim("debt", "POINT", "2026-09-30", 60.7, "bn", "$60.7bn", "Bonds and notes"),
    claim("revenue", "FY", "2031-12-31", 500.0, "bn", "$500bn", "Revenue in 2031"),
    claim("non_gaap", "LTM", "2026-09-30", 17.3, "bn", "17.3", "EBITDA"),
]

failures = 0


def report(ok: bool, text: str) -> None:
    global failures
    failures += 0 if ok else 1
    print(("PASS  " if ok else "FAIL  ") + text)


def main() -> int:
    cik, facts = load_issuer(cik=64803)
    rows = check_claims(CLAIMS, cik, facts, "2026-11-24")
    by_label = {row["label"]: row for row in rows}
    html = app.result_html("Test issuer", False, rows, [], "--- Page 1 ---\n", "2026-11-24")

    report(by_label["Q3 revenue"]["status"] == "matches", "A right figure matches")
    report(by_label["Q3 revenue (units slip)"]["status"] == "differs", "A units slip differs")
    report("units slip" in by_label["Q3 revenue (units slip)"]["hint"], "and the row says it looks like a units slip")
    report("out of date" in by_label["Cash from operations"]["hint"], "A stale figure is called out as possibly out of date")
    report(by_label["Revenue"]["tag"].startswith("LTM"), "A trailing-twelve-month figure carries an LTM tag")
    report(by_label["Q4 revenue"]["tag"] == "Derived", "A fourth quarter carries a Derived tag")
    report("book value" in by_label["Bonds and notes"]["note"], "A debt row explains book value against face value")
    report(by_label["Revenue in 2031"]["status"] == "not found", "A period with no filing is 'not found'")
    report("filings made on or before 2026-11-24" in html, "The summary states the filing cutoff date")
    report("Not checked. Look at these yourself." in html and "EBITDA: 17.3" in html, "Non-GAAP figures are listed under 'Not checked'")
    report("<th>Checked against</th>" in html and "10-Q filed" in html, "Each checked row names its filing")
    report(html.count("<tr class='not") == 1 and "EBITDA" not in html.split("<table>")[1], "Non-GAAP rows stay out of the checked table")
    report("few figures" not in html, "A deck with enough figures gets no 'few figures' note")
    sparse = app.result_html("Test issuer", False, rows[:1], [], "--- Page 1 ---\n", "2026-11-24")
    report("few figures" in sparse, "A sparse deck is told a short table is normal")
    bank = app.result_html("Test issuer", True, rows, [], "--- Page 1 ---\n", "2026-11-24")
    report("bank or other financial company" in bank, "A financial company gets the warning")

    print(f"\n{failures} failed" if failures else "\nAll passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
