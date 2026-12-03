"""Measure what one run costs: run the checker ten times and divide by ten.

Run it:  python checks/cost.py

Uses the real decks in pitches/ (which Git ignores). The cost of each run is
what OpenRouter reports for the call. SEC data is free.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pitchcheck.compare import check_claims  # noqa: E402
from pitchcheck.deck import read_deck  # noqa: E402
from pitchcheck.extract import extract_claims  # noqa: E402
from pitchcheck.sec import load_issuer  # noqa: E402

# (deck, ticker, pitch date, how many runs)
RUNS = [
    ("pitches/cvs_2028.pdf", "CVS", "2026-11-20", 3),
    ("pitches/Fortinet_Bond_Pitch.pptx", "FTNT", "2026-11-17", 4),
    ("pitches/First_Citizens_2032_Investment_Committee.pptx", "FCNCA", "2026-11-18", 3),
]


def main() -> int:
    costs, seconds = [], []
    for label, (path, ticker, as_of, times) in zip("ABC", RUNS):
        cik, facts = load_issuer(ticker=ticker)
        text = read_deck(path)
        for _ in range(times):
            started = time.time()
            found = extract_claims(text)
            rows = check_claims(found["claims"], cik, facts, as_of)
            took = time.time() - started
            cost = float(found["usage"].get("cost") or 0)
            differs = sum(1 for r in rows if r["status"] == "differs")
            print(f"deck {label}: {len(rows)} figures, {differs} flagged, {took:.0f}s, ${cost:.4f}")
            costs.append(cost)
            seconds.append(took)
    print(
        f"\n{len(costs)} runs, total ${sum(costs):.4f}, average ${sum(costs) / len(costs):.4f} a run, "
        f"from ${min(costs):.4f} to ${max(costs):.4f}; {min(seconds):.0f} to {max(seconds):.0f} seconds"
    )
    print(f"Model: {found['model']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
