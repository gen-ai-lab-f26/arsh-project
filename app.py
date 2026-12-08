"""PitchCheck's web page.

Run it:  uvicorn app:app --reload   (then open http://127.0.0.1:8000)

It reads an uploaded deck, asks a model to list the financial figures the deck
claims, and compares each one with the issuer's SEC filings in code. The deck
is read in memory and a temporary file, which is deleted before the page comes
back. Nothing is stored.
"""

from __future__ import annotations

import hmac
import os
import re
import tempfile
from datetime import date
from html import escape
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse

from pitchcheck.compare import check_claims
from pitchcheck.deck import read_deck
from pitchcheck.extract import extract_claims
from pitchcheck.sec import filing_figures, is_financial, load_env, load_issuer

load_env()
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
app = FastAPI(title="PitchCheck", docs_url=None, redoc_url=None)

STYLE = """
:root{--ink:#151a22;--ink2:#3b414c;--muted:#6b7079;--paper:#faf9f5;--panel:#f1efe8;--line:#e1ddd2;
--red:#b42318;--red-t:#fbeceb;--green:#1f6b45;--green-t:#e8f3ec;--amber:#8a5a00;--amber-t:#f8efd9;
--serif:'Newsreader',Georgia,serif;--sans:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;
--mono:'IBM Plex Mono',ui-monospace,'SF Mono',Menlo,monospace}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:15.5px/1.6 var(--sans);-webkit-font-smoothing:antialiased}
::selection{background:#f2c300}
.top{border-bottom:1px solid var(--line)}
.top div{max-width:1200px;margin:0 auto;padding:15px 32px;display:flex;align-items:center;justify-content:space-between;gap:16px}
.brand{display:flex;align-items:center;gap:10px;font-weight:650;font-size:17px;letter-spacing:-.01em;color:var(--ink);text-decoration:none}
.top span{font:11.5px/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
main{max-width:1200px;margin:0 auto;padding:0 32px 96px}
a{color:inherit;text-decoration-color:rgba(21,26,34,.4);text-underline-offset:3px}
a:hover{text-decoration-color:var(--ink)}
.k{display:block;font:500 11px/1 var(--mono);letter-spacing:.09em;text-transform:uppercase;color:var(--muted)}

/* Upload page */
.start{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,440px);gap:72px;align-items:start;padding-top:72px}
h1{font:650 clamp(36px,4.3vw,54px)/1.05 var(--serif);letter-spacing:-.022em;margin:18px 0 20px;text-wrap:balance}
.sub{font-size:18px;line-height:1.55;color:var(--ink2);margin:0 0 36px;max-width:520px}
.facts{border-top:1px solid var(--ink);max-width:560px}
.facts div{display:grid;grid-template-columns:120px 1fr;gap:16px;padding:14px 0;border-bottom:1px solid var(--line);font-size:14.5px;color:var(--ink2)}
.facts .k{padding-top:5px}
form{background:#fff;border:1px solid var(--line);padding:26px 26px 28px;box-shadow:0 30px 60px -40px rgba(21,26,34,.35)}
form .k.head{padding-bottom:16px;border-bottom:1px solid var(--ink);color:var(--ink)}
label{display:block;margin:20px 0 7px;font:500 11px/1 var(--mono);letter-spacing:.09em;text-transform:uppercase;color:var(--muted)}
input{font:inherit;width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:0;background:var(--paper);color:var(--ink)}
input[type=file]{padding:9px;font-size:14px}
input::file-selector-button{font:500 13px var(--sans);margin-right:12px;padding:6px 10px;border:1px solid var(--ink);background:#fff;color:var(--ink);cursor:pointer}
input:focus{outline:2px solid var(--ink);outline-offset:-1px}
.note{color:var(--muted);font-size:12.5px;line-height:1.45;margin-top:5px}
button{font:550 15px/1 var(--sans);padding:13px 20px;border:1px solid var(--ink);border-radius:0;background:var(--ink);color:var(--paper);cursor:pointer}
form button{width:100%;margin-top:26px}
button:disabled{background:var(--panel);color:var(--ink);cursor:progress}
button.ghost{background:transparent;color:var(--ink);font-size:14px;padding:10px 14px}
button.ghost:hover{background:var(--ink);color:var(--paper)}
.box{background:#fff;border:1px solid var(--line);border-left:3px solid var(--ink);padding:14px 18px;margin:16px 0;max-width:900px}
.err{border-left-color:var(--red);background:var(--red-t);color:#7a1810;max-width:none;margin:28px 0 -36px}
.warn{border-left-color:#f2c300;background:#fff}
@media(max-width:900px){.start{grid-template-columns:1fr;gap:40px;padding-top:44px}.top span{display:none}}

/* Result page */
.rhead{padding:56px 0 0}
h2{font:650 clamp(28px,3.4vw,40px)/1.1 var(--serif);letter-spacing:-.018em;margin:14px 0 10px}
.meta{font:12px/1.5 var(--mono);color:var(--muted);margin:0 0 26px}
.meta span{margin-right:18px;white-space:nowrap}
.strip{display:grid;grid-template-columns:repeat(4,1fr);border-top:1.5px solid var(--ink);border-bottom:1px solid var(--line);margin:0 0 22px;max-width:900px}
.strip>div{padding:14px 16px 16px 0}
.strip>div+div{border-left:1px solid var(--line);padding-left:16px}
.strip b{display:block;font:500 34px/1 var(--mono);letter-spacing:-.02em;margin:10px 0 8px}
.strip b.neg{color:var(--red)}
.strip i{display:block;font-style:normal;font-size:12.5px;line-height:1.35;color:var(--muted)}
.how{max-width:900px;color:var(--ink2);font-size:14.5px}
ul{margin:.5rem 0 0;padding:0;list-style:none;font-size:14.5px}
ul li{padding:5px 0 5px 18px;position:relative;border-top:1px solid var(--line)}
ul li:before{content:'';position:absolute;left:2px;top:1.05em;width:8px;height:1px;background:var(--ink)}
table{border-collapse:collapse;width:100%;margin-top:22px;font-size:13.5px;line-height:1.45;background:#fff;border:1px solid var(--line)}
th{font:500 10.5px/1.25 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--muted);text-align:left;padding:11px 14px;border-bottom:1px solid var(--ink);white-space:nowrap}
td{border-bottom:1px solid var(--line);padding:11px 14px;text-align:left;vertical-align:top}
td:first-child{font:500 12px/1.6 var(--mono);white-space:nowrap}
td.n{text-align:right;font:13px/1.6 var(--mono);white-space:nowrap}
tr.differs td{background:var(--red-t)}
tr.differs td:first-child{color:var(--red);box-shadow:inset 3px 0 0 var(--red)}
tr.matches td:first-child{color:var(--green)}
tr.not td:first-child{color:var(--amber)}
tr.differs td.n:nth-child(5){color:var(--red);font-weight:500}
td:nth-child(2){min-width:176px}
td a{white-space:nowrap}
.q{color:var(--muted);font-size:12.5px}
.hint{font-weight:600;margin:.25rem 0 0}
.tag{display:inline-block;font:11px/1.35 var(--mono);background:var(--panel);padding:4px 6px;margin:.3rem 0 .1rem}
td .note{max-width:260px}
.back{margin-top:28px}
@media(max-width:900px){.strip{grid-template-columns:1fr 1fr}.strip>div:nth-child(3){border-left:0;padding-left:0}
.strip>div:nth-child(n+3){border-top:1px solid var(--line)}table{display:block;overflow-x:auto}main{padding:0 18px 72px}.top div{padding:14px 18px}}
@media print{.top,form,button,a[href='/']{display:none}body{background:#fff}main{padding:0}}
"""


FONTS = (
    "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400..700"
    "&family=Newsreader:ital,opsz,wght@0,6..72,400..700;1,6..72,400..700&display=swap"
)
MARK = (
    "<svg width='17' height='17' viewBox='0 0 16 16' aria-hidden='true'><rect width='16' height='16' "
    "fill='#151a22'/><path d='M4 8.4l2.7 2.7L12 5.4' stroke='#faf9f5' stroke-width='1.8' fill='none'/></svg>"
)


def page(body: str) -> HTMLResponse:
    return HTMLResponse(
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>PitchCheck</title>"
        "<link rel='preconnect' href='https://fonts.googleapis.com'>"
        "<link rel='preconnect' href='https://fonts.gstatic.com' crossorigin>"
        f"<link href='{FONTS}' rel='stylesheet'><style>{STYLE}</style></head><body>"
        f"<header class='top'><div><a class='brand' href='/'>{MARK}PitchCheck</a>"
        "<span>Bond pitch figures against SEC filings</span></div></header>"
        f"<main>{body}</main></body></html>"
    )


def form(error: str = "") -> str:
    need_code = bool(os.environ.get("ACCESS_CODE"))
    return (
        (f"<div class='box err'>{escape(error)}</div>" if error else "")
        + "<div class='start'><div>"
        "<span class='k'>PitchCheck</span>"
        "<h1>Check the numbers before the committee votes.</h1>"
        "<p class='sub'>Check the numbers in a bond pitch against the issuer's SEC filings.</p>"
        "<div class='facts'>"
        "<div><span class='k'>What it does</span><span>Upload a bond pitch for a US company. "
        "PitchCheck lists the revenue, income, cash flow, cash and debt figures it states and "
        "compares each with the company's SEC filings. It takes up to a minute.</span></div>"
        "<div><span class='k'>Your deck</span><span>Your deck's text is sent to an outside AI "
        "model (through OpenRouter) to list its numbers. PitchCheck does not store your "
        "deck.</span></div>"
        "<div><span class='k'>Not checked</span><span>It does not check prices, spreads, "
        "ratings, ratios or segments, and it is not built for banks. One company per run: on a "
        "deck about two issuers it cannot yet tell their numbers apart.</span></div>"
        "</div></div>"
        "<form method='post' action='/check' enctype='multipart/form-data' "
        "onsubmit=\"var b=this.querySelector('button');b.disabled=true;"
        "b.textContent='Checking. This takes up to a minute.'\">"
        "<span class='k head'>New check</span>"
        "<label for='deck'>Pitch deck (.pptx or .pdf)</label>"
        "<input id='deck' name='deck' type='file' accept='.pptx,.pdf,.txt' required>"
        "<label for='ticker'>Issuer's stock ticker</label>"
        "<input id='ticker' name='ticker' placeholder='For example CVS' required>"
        "<div class='note'>The ticker, not the company name.</div>"
        "<label for='as_of'>Date on the pitch (not today's date)</label>"
        "<input id='as_of' name='as_of' type='date' required>"
        "<div class='note'>Figures are compared with the filings that existed on this date.</div>"
        + (
            "<label for='code'>Access code</label><input id='code' name='code' type='password' required>"
            if need_code
            else ""
        )
        + "<button type='submit'>Check</button></form></div>"
    )


STATUS_TEXT = {
    "differs": "Differs",
    "not found": "Not in filings",
    "matches": "Matches",
    "not a filing figure": "Not checked",
}
PERIOD_TEXT = {"FY": "Year to", "Q": "Quarter to", "YTD": "Year to date,", "LTM": "12 months to", "POINT": "At"}
METRIC_TEXT = {
    "revenue": "Revenue", "operating_income": "Operating income", "net_income": "Net income",
    "interest_expense": "Interest expense", "d_and_a": "Depreciation and amortization",
    "cash_from_operations": "Cash from operations", "buybacks": "Share repurchases",
    "cash": "Cash and equivalents", "debt": "Long-term debt", "non_gaap": "Non-GAAP measure",
}


def results_table(rows: list[dict]) -> str:
    """The figures that were looked up in the filings. Non-GAAP rows go in their own list."""
    out = []
    for row in rows:
        if row["status"] == "not a filing figure":
            continue
        filing = "" if row["filing_value"] is None else f"${row['filing_value']:,.2f}{row['unit']}"
        diff = f"{row['difference']:+.1%}" if row["status"] == "differs" and row["difference"] is not None else ""
        name = METRIC_TEXT.get(row["metric"], row["metric"])
        if row["label"] and row["label"].lower() != name.lower():
            name = f"{escape(row['label'])}<div class='note'>{name}</div>"
        hint = f"<div class='hint'>{escape(row['hint'])}</div>" if row["hint"] else ""
        links = "<br>".join(
            f"<a href='{escape(s.url)}' target='_blank' rel='noopener'>{escape(s.form)} "
            f"filed {escape(s.filed)}</a>"
            for s in {s.accession: s for s in row["sources"]}.values()
        )
        tag = f"<div class='tag'>{escape(row['tag'])}</div>" if row.get("tag") else ""
        note = f"<div class='note'>{escape(row['note'])}</div>" if row["note"] else ""
        css = row["status"].split()[0]
        out.append(
            f"<tr class='{css}'><td>{STATUS_TEXT[row['status']]}</td>"
            f"<td>{name}<div class='note'>"
            f"{PERIOD_TEXT[row['period_type']]} {escape(row['period_end'])}</div></td>"
            f"<td class='n'>{escape(str(row['as_written']))}</td><td class='n'>{filing}</td>"
            f"<td class='n'>{diff}</td>"
            f"<td>{links}{tag}{note}</td>"
            f"<td><div class='q'>Slide {escape(str(row['slide']))}: “{escape(row['quote'][:160])}”</div>"
            f"{hint}</td></tr>"
        )
    if not out:
        return "<p>No figure in this deck could be looked up in the filings.</p>"
    return (
        "<table><tr><th>Status</th><th>Figure</th><th>Pitch says</th><th>Filing says</th>"
        "<th>Gap</th><th>Checked against</th><th>Where in the deck</th></tr>" + "".join(out) + "</table>"
    )


def unchecked_list(rows: list[dict]) -> str:
    """What the reader still has to check by hand, stated right under the summary."""
    items = "".join(
        f"<li>{escape(row['label'] or 'Non-GAAP measure')}: {escape(str(row['as_written']))} "
        f"<span class='note'>(slide {escape(str(row['slide']))})</span></li>"
        for row in rows
        if row["status"] == "not a filing figure"
    )
    found = f"<ul>{items}</ul>" if items else ""
    return (
        "<div class='box warn'><b>Not checked. Look at these yourself.</b> "
        "Ratios (leverage, coverage, margins), prices, yields, spreads, ratings and guidance are "
        "never checked and are not listed. Non-GAAP measures such as EBITDA and free cash flow "
        "are listed here but not checked, because filings do not report them."
        f"{found}</div>"
    )


def result_html(name: str, financial: bool, rows: list[dict], dropped_claims: list, text: str, as_of: str) -> str:
    """The result page's body. Kept apart from the request so it can be checked without a model."""
    counts = {status: sum(1 for r in rows if r["status"] == status) for status in STATUS_TEXT}
    sections = text.count("--- Slide") + text.count("--- Page")
    pictures = text.count("[Picture: not read]")
    read_line = f"Read {sections} slides or pages."
    if pictures:
        read_line += f" {pictures} pictures were not read (logos count), so numbers inside images are not checked."
    checked = counts["differs"] + counts["matches"]
    summary = (
        f"Checked {checked} figures against SEC filings made on or before {as_of}: "
        f"{counts['differs']} differ and {counts['matches']} match. "
        f"Not in the filings for the period the pitch gives: {counts['not found']}. "
        f"Non-GAAP measures, not checked: {counts['not a filing figure']}."
    )
    if checked < 5:
        summary += (
            " This deck has few figures of the kind PitchCheck checks, so a short table is "
            "normal here and says nothing about the pitch."
        )
    caution = (
        "No flags is not an all-clear. PitchCheck checks only revenue, income, cash flow, cash "
        "and debt figures, and it can miss one."
    )
    bank = (
        "<div class='box warn'>This company is a bank or other financial company. PitchCheck is "
        "not built for these: it checks net income and little else. Deposits, loans, capital "
        "and credit losses are not checked.</div>"
        if financial
        else ""
    )
    # Numbers the model listed that could not be tied to a slide. Leave out any
    # that made it into the table from another reading.
    shown = {str(r["as_written"]) for r in rows}
    loose = [
        str(d["claim"].get("as_written", ""))
        for d in dropped_claims
        if isinstance(d["claim"], dict) and re.search(r"\d", str(d["claim"].get("as_written", "")))
    ]
    loose = sorted({value for value in loose if value not in shown})
    dropped = (
        f"<p class='note'>{len(loose)} more numbers could not be tied to a slide and were not "
        f"checked: {escape(', '.join(loose))}.</p>"
        if loose
        else ""
    )
    def cell(label: str, count: int, sub: str, css: str = "") -> str:
        return f"<div><span class='k'>{label}</span><b class='{css}'>{count}</b><i>{sub}</i></div>"

    strip = (
        "<div class='strip'>"
        + cell("Checked", checked, "Figures looked up in a filing")
        + cell("Differ", counts["differs"], "More than 1% from the filing", "neg" if counts["differs"] else "")
        + cell("Match", counts["matches"], "Within 1% or rounding")
        + cell("Not checked", counts["not found"] + counts["not a filing figure"], "Not in filings, or non-GAAP")
        + "</div>"
    )
    return (
        "<div class='rhead'><span class='k'>PitchCheck result</span>"
        f"<h2>{escape(name)}</h2>"
        f"<p class='meta'><span>SEC filings made on or before {escape(as_of)}</span></p></div>"
        + bank
        + strip
        + f"<div class='box'>{escape(summary)} <b>{escape(caution)}</b></div>"
        + unchecked_list(rows)
        + "<p class='how'>A figure matches when it is within 1% of the filing or within the rounding of the "
        "number as written. \"Checked against\" names the filing each figure came from; a tag "
        "marks a figure PitchCheck worked out from several filed numbers. Look at each row "
        "marked \"Differs\", open its filing link, and decide whether the pitch needs to change. "
        "PitchCheck never changes your deck.</p>"
        "<p><button class='ghost' onclick='window.print()'>Print or save as PDF</button></p>"
        + results_table(rows)
        + dropped
        + f"<p class='note'>{escape(read_line)}</p>"
        + "<p class='back'><a href='/'>Check another deck</a></p>"
    )


def figures_table(result: dict) -> str:
    rows = []
    for fig in result["figures"]:
        if fig.found:
            value = f"{fig.value / 1e6:,.0f}"
            links = " ".join(
                f"<a href='{escape(s.url)}' target='_blank' rel='noopener'>{escape(s.form)} "
                f"filed {escape(s.filed)}</a>"
                for s in {s.accession: s for s in fig.sources}.values()
            )
        else:
            value, links = "not found", ""
        note = f"<div class='note'>{escape(fig.note)}</div>" if fig.note else ""
        rows.append(
            f"<tr><td>{escape(fig.label)}</td><td>{escape(fig.period)}</td>"
            f"<td>{escape(fig.end or '')}</td><td class='n'>{value}</td><td>{links}{note}</td></tr>"
        )
    return (
        "<table><tr><th>Figure</th><th>Period</th><th>Ends</th><th>$ millions</th>"
        "<th>Filing</th></tr>" + "".join(rows) + "</table>"
    )


@app.get("/", response_class=HTMLResponse)
def home() -> HTMLResponse:
    return page(form())


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True}


@app.get("/healthz/sec")
def healthz_sec() -> dict:
    """Can this server reach SEC? Looks up one fixed issuer. Shows no secrets."""
    try:
        result = filing_figures(ticker="CVS")
    except Exception as error:  # report any failure; this route exists to diagnose
        return {"sec": "failed", "reason": f"{type(error).__name__}: {error}"[:300]}
    found = sum(1 for fig in result["figures"] if fig.found)
    return {
        "sec": "ok",
        "issuer": result["name"],
        "figures_found": found,
        "model_key_set": bool(os.environ.get("OPENROUTER_API_KEY")),
    }


@app.post("/check", response_class=HTMLResponse)
async def check(
    deck: UploadFile = File(...),
    ticker: str = Form(...),
    as_of: str = Form(...),
    code: str = Form(""),
) -> HTMLResponse:
    expected = os.environ.get("ACCESS_CODE", "")
    if expected and not hmac.compare_digest(code.strip(), expected):
        return page(form("That access code is not right."))

    try:
        date.fromisoformat(as_of)
    except ValueError:
        return page(form("Enter the pitch date as a date."))

    data = await deck.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        return page(form("That file is over 20 MB. Export a smaller copy and try again."))

    suffix = Path(deck.filename or "").suffix.lower()
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(data)
    try:
        text = read_deck(tmp.name)
    except ValueError as error:
        return page(form(str(error)))
    except Exception:
        return page(form("That file could not be read. Is it a real .pptx or .pdf?"))
    finally:
        os.unlink(tmp.name)

    try:
        cik, facts = load_issuer(ticker=ticker)
    except LookupError as error:
        return page(form(str(error)))
    except Exception:
        return page(form("SEC is not answering right now. Wait a minute and try again."))
    try:
        found = extract_claims(text)
    except Exception:
        return page(form("The AI model did not return a usable answer. Try again in a minute."))
    rows = check_claims(found["claims"], cik, facts, as_of)

    return page(result_html(facts.get("entityName", ticker), is_financial(cik), rows, found["dropped"], text, as_of))
