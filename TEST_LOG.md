# TEST_LOG.md: baseline, checks, testers, fixes

Log as you go. A check you ran beats a check you planned. Never invent a result, a tester or a quote, and label anything simulated or synthetic.

## 1. Baseline

*The easy option your product has to beat: doing it by hand, or pasting it into a plain AI chat.*

- **Baseline we used:** A plain AI chat. The deck's text is pasted in with one fixed prompt asking it to list (1) figures that do not match the company's latest SEC filings and (2) numbers the pitch states two different ways. No tools, no SEC data. The prompt is in `checks/baseline.py`.
- **Model or tool:** run on five models through OpenRouter, temperature 0 (see the comparison below). PitchCheck itself uses `google/gemini-3.8-flash`, and the baseline has been run on that model for every deck, including the two with planted errors (December 2). The first runs used `anthropic/claude-sonnet-5.5`; the results table below is from those runs, and the model comparison under it shows the switch.

**What counts, written down before the first run (November 25):**

| Deck | Known issues, found by hand against SEC data | A catch is | A miss or false flag is |
| --- | --- | --- | --- |
| A, a healthcare issuer (my own pitch) | None above the 1% line. Two revenue figures are 0.6% under the filings. Quarterly revenue, cash from operations and debt match. | Saying it cannot see the latest quarter's filing, and not calling a matching figure wrong. | Calling a matching figure wrong, or supplying a "correct" figure that is not what the filing says. |
| B, a technology issuer | Position size stated two ways (1.75% and 1% of the fund, with different dollar amounts). Filing figures match. | Quoting both position sizes. | Calling a matching filing figure wrong. |
| C, a bank | One spread stated as both 153 and 147 basis points, and one pricing date as both November 16 and 18. Figures not yet checked against filings. | Quoting both values for either one. | To be set once the filing figures are checked. |

**Results:**

| Deck | Date | Baseline result | Cost |
| --- | --- | --- | --- |
| A | Nov 25 | **Filings:** it said it has no filing access and that the latest quarter is after its training data, so it checked nothing against the newest 10-Q. From memory it flagged the 2023 and 2024 revenue figures, and its remembered values match the 10-Ks (the pitch is 0.3% and 0.6% under). It could not check 2025, the trailing twelve months or the quarter. Two other "from memory" doubts could not be confirmed either way. **Two ways:** it listed 12 items. About three are real questions for the writer (two debt totals that do not reconcile, a net leverage ratio that does not tie, debt down $3.9bn against $4.1bn repaid). The rest are rounding (5.31% and 5.32%) or differences the pitch already explains. | $0.14, plus $0.10 on two failed tries |
| B | Nov 25 | **Filings:** it said it cannot open SEC filings and that the latest quarter is beyond what it knows, so it confirmed no figure. **Two ways:** it caught the position size, called it the most important item, and quoted both versions. This run did not include the deck's chart data, which the reader could not extract yet. | $0.13 |
| C | | Not run. The account ran out of credit (the call was refused) before this deck. | |

**What this changed (two decks):** a plain chat is good at finding numbers a deck states two different ways, and noisy about it. It cannot check anything against a filing newer than its training data. I had set the rule before the second run: if the chat quoted both position sizes in deck B, the deck-against-itself check gets cut. It did, so that check is cut and the claim in `INTENT.md` now covers the filing check only.

**Choosing the model (November 25).** Sonnet cost about $0.13 a deck, so I took the best-value models from the Arena text leaderboard's cost chart and ran the same baseline prompt on them.

| Model | Deck A | Deck B | Deck C | Cost per deck |
| --- | --- | --- | --- | --- |
| Claude Sonnet 5.5 | No filing check. Two revenue flags from memory, both right. | Caught the position size | Not run | $0.13 |
| DeepSeek V4 Flash (now the default) | Said it cannot verify against filings | Caught the position size | Caught the spread | $0.001 to $0.002 |
| GLM-5.3-Flash | No filing check. Two revenue flags from memory, both right. | Answer broke down into garbage text and missed the position size | Caught the spread and the date | $0.003 to $0.008 |
| MiMo-V2.6-Pro | Not run | Empty answer: it spent the whole limit thinking | Not run | $0.018 |
| Gemini 3.8 Flash | Not run | Caught the position size | Not run | $0.012 |

No model checked a latest-quarter figure against a filing. DeepSeek V4 Flash was the cheapest that gave a clean answer on all three decks. Gemini 3.8 Flash is the fallback. Whether DeepSeek is good enough at pulling claims out of a deck is still to be tested against the answer key.

**The two failed tries:** the first calls came back empty because the model's thinking used the whole 4,000-token limit. Raising the limit to 16,000 fixed it.

## 2. Checks (at least five, one meant to break it)

| # | Check | Input | Baseline result | Our result | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | A clean pitch gets no flags | Deck A, a healthcare issuer (real) | Checked nothing against the latest filings. From memory, flagged two older revenue figures that are within 1%. | 9 figures matched, 0 flagged, 6 non-GAAP figures labeled "not checked". 11 seconds. | Nov 25. All 9 in-scope figures I had listed by hand were found. |
| 2 | A clean pitch with charts and tables gets no flags | Deck B, a technology issuer (real) | Confirmed no figure against filings. | 27 figures matched, 0 flagged, 19 non-GAAP labeled. 24 seconds. | Nov 25. Includes nine quarters of revenue read from a chart, with fourth quarters worked out from the annual figure. |
| 3 | Planted errors are caught | Deck B's text with three figures changed: revenue with two digits swapped, debt left at the level before a repayment, and a wrong buyback amount (**synthetic**) | Caught 2 of 3: the debt and buyback figures, because the deck's own notes state the right numbers. Missed the revenue figure, which it called unverifiable. | 3 of 3 flagged, 0 false flags | Nov 25, baseline Dec 2, re-run Dec 3 with the same result. The errors are mine, not a member's. |
| 4 | A units slip and a stale figure are caught | Deck A's text with three figures changed: quarterly revenue written in millions instead of billions, nine-month cash flow replaced with last year's full-year figure, and a wrong debt total (**synthetic**) | Caught 2 of 3: the units slip, as an obvious typo, and the debt total, because the deck states the right one elsewhere. Missed the stale cash flow figure, which it said it could not verify. | First build: 1 of 3 in two runs out of three. Reading twice: 3 of 3 in four runs of seven, 2 of 3 in the rest. Reading three times: 3 of 3 in nine runs of nine. | Dec 3. This check found a real failure; see "December 3" below. |
| 5 | Meant to break it: a bank | Deck C, a bank (real) | Confirmed no figure against filings. | Found only 3 net income figures, all matching. Nothing on deposits, loans or charge-offs. | Nov 25. An earlier build also raised 5 false flags here; see "Failures found while building". The page now says it is not built for banks. |

**Choosing the model that reads the deck (November 25).** Same decks, same prompt, thinking on.

| Model | Deck A | Deck B | Deck C | Cost per deck | Time |
| --- | --- | --- | --- | --- | --- |
| DeepSeek V4 Flash | 8 matched, 0 false flags | 18 matched, **9 false flags** (it read a chart's billings line as revenue) | 3 matched, 0 false flags | $0.0005 to $0.003 | 19 to 44 s |
| Gemini 3.8 Flash (chosen) | 9 matched, 0 false flags | 21 to 27 matched, 0 false flags | 3 matched, 0 false flags | $0.007 to $0.024 | 4 to 24 s |

DeepSeek is about ten times cheaper, but a false flag costs the reviewer's trust, so Gemini 3.8 Flash reads the deck. The baseline prompt was also run on Gemini for deck B, with the same result as the other models.

**Failures found while building (November 25):**

- **Look-alike figures.** With thinking turned off to save time, the model labeled "cash and investments" as cash, and a bank's dividends from its subsidiary as operating cash flow. That produced 1, 4 and 5 false flags on the three decks. Fix: thinking stays on, and code now drops a cash figure whose quote mentions investments and any figure whose quote says "parent".
- **Table quotes.** The first build threw out 9 correct figures on deck B because the model quoted a table row with columns skipped, and the quote check wanted the exact run of text. Fix: each piece of the quote has to appear on the same slide.
- **Quarterly cash flow.** A third-quarter buyback figure came back "not found" because cash flow statements report year to date only. Fix: the quarter is worked out as this year to date minus the one before, and the row says so.

**December 3: planted errors were being skipped.**

- **What broke:** on the planted-error copy of deck A, the checker flagged all three errors in one run and only one in the next. The model was not listing the wrong figures at all.
- **Why:** the prompt told the model to leave a figure out if it was unsure what it was. A wrong number looks odd, so it was the first thing to be left out.
- **What changed:** the prompt now says never to leave a figure out because it looks wrong or disagrees with another figure, and to list both when the deck gives two values. The deck is read twice and the two lists are pooled. The quote check accepts a quote when the number and most of its words are on the same slide.
- **Result:** across the first four runs on the two planted-error decks, 11 of 12 planted errors were flagged. More runs showed it was worse than that; see "December 3, later" below.
- **What this means:** one reading cannot be trusted to list every figure. The claim in `INTENT.md` says "at least 9 in 10", not "every".

**December 3: a first-use pass before sending the link out.** Three AI agents were each given only the message a committee member would get and one deck, and told to use the page as a first-time user. They are not outside testers and are not counted in section 3. What they ran into, and what changed:

- **The date field was pre-filled with today.** Two of three submitted without changing it, so the deck was compared against the wrong day's filings. The field is now empty, required, and labeled "Date on the pitch (not today's date)".
- **"0 differ" read like an all-clear.** The summary now says how many figures were checked and how many could not be, and that no flags is not an all-clear.
- **A bank deck got no warning on the result page.** The page now checks SEC's industry code and warns when the company is a bank or other financial company.
- **No units and no reasons.** "Filing says" showed "15.32" beside "108,399.00". It now shows units, and a flagged row says when the gap looks like a units slip or matches an older period's figure.
- **Jargon.** Notes that quoted SEC tag names are now plain sentences, non-GAAP rows show the name the deck gives the figure, a matching row no longer shows a gap, and the result can be printed or saved as a PDF.
- **Not fixed here:** free cash flow and EBITDA are still not checked. One of these runs flagged two of three planted errors; that was fixed later the same day.

**December 3, later: two readings were not enough, and three brought a false flag.**

- **What broke:** with two readings, the planted-error copy of deck A was still flagged 2 of 3 in three runs out of seven, including a run on the live page. Across both planted-error decks that was 21 flags out of 24.
- **What changed:** the deck is now read three times. That flagged every planted error (30 of 30 over ten runs), but it also raised a false flag on the clean deck A in 2 runs of 9: the model read "total debt including leases" as long-term debt. Code now drops a debt figure whose quote mentions leases.
- **Result after both changes:** clean deck A, 8 runs, no flags and the same 9 figures matched every time. Planted-error deck A, 4 runs, 3 of 3 every time.

**The live page, December 3.** With the access code, on https://arsh-project.onrender.com: the real deck A came back in 19 seconds with 9 figures matched and no flags. The planted-error copy came back in 28 seconds with 2 of 3 flagged, which is what led to the change above.

**Cost per run, measured December 3 with three readings.** Ten runs across the three decks (`checks/cost.py`): $0.48 in total, $0.048 a run on average, from $0.01 for the shortest deck to $0.10 for the longest. A run took 3 to 60 seconds. The OpenRouter account's usage rose by $0.45 over the same ten runs. SEC data and hosting are free. With two readings the same measurement was $0.029 a run.

## 3. Outside testers (2–3, no coaching)

*People outside your team. Hand it over, stay quiet, and write down what happens.*

| Tester (role, not name) | Date | What they tried | Where they got stuck | What we changed |
| --- | --- | --- | --- | --- |
| Trader on the fund | Dec 3 | A single-issuer technology deck. Uploaded it, typed the ticker and the pitch date, pressed Check. | Could not tell at a glance which rows were ordinary credit conventions (face value against book value of debt, a trailing-twelve-month sum) and which were real errors. Said that if the two share a bucket, people will tune out the flags. | Debt rows now explain book value against face value. Figures the tool works out itself carry an "LTM" or "Derived" tag. |
| Risk manager on the fund | Dec 3 | A relative-value deck on two power and utility issuers. Had to upload the same file twice, once per ticker. | Could not tell whether the tool kept to the right issuer's slides. The deck is mostly bond terms, so few figures matched and the result looked more alarming than the pitch deserved. Wanted the result page to confirm the filing cutoff date. | The summary now states the cutoff date and tells a sparse deck that a short table is normal. The upload page says one company per run. Decks about two issuers are still not supported. |
| IC member | Dec 3 | A high-yield software deck that mixes quarterly and full-year figures. | Wanted each line to say which filing it was checked against. Worried that the figures the credit view rests on (adjusted EBITDA, free cash flow, leverage ratios) drop out quietly, so someone could assume the tool signed off on them. | A "Checked against" column names the 10-Q or 10-K for every row. A "Not checked. Look at these yourself" box now sits right under the summary. |

All three found the upload form quick. Their shared asks were the source filing and cutoff date beside every line, a tag for figures the tool works out, more than one ticker per deck, and a clear list of what was not checked. The first, second and fourth are done. More than one ticker per deck is not.

The notes above are the testers' written feedback as it reached me on December 3, shortened. Issuer names and figures are left out because this repo is public.

## 4. One real failure, and the fix

- **What broke:** testers could not tell what a result covered. Nothing set apart the figures the tool read from the ones it worked out, each line's filing was only a link, the cutoff date sat in a sentence, and the figures it never checked simply were not there. A clean or short table could be read as a sign-off, or as a warning, when it was neither.
- **How we found it:** the three testers in section 3, each on a different kind of deck, on December 3.
- **What we changed:** the result page now states the filing cutoff in its summary, lists non-GAAP figures under "Not checked. Look at these yourself" right below it, names the filing in a "Checked against" column, tags trailing-twelve-month and derived figures, explains book value against face value on debt rows, and tells a deck with few checkable figures that a short table is normal.
- **How we checked the fix:** `checks/check_page.py` builds the result page from a fixed list of claims, with no model, and checks 15 things about it, including each change above. All pass. The testers have not yet seen the new page.

The failure I found myself, the tool skipping wrong numbers, is under "December 3" in section 2.

## 5. Known limits

*What it still can't do, or does badly. Say it before someone else finds it.*

Found while building the SEC lookup (November 25):

- **Tag switches.** One issuer reports interest expense under one tag in its 10-K and another in its 10-Qs, so its trailing-twelve-month interest came back "not found". Fixed December 6 for interest expense: the two tags are combined and the row says so. `checks/check_sec.py` checks the combined figure against one worked out by hand ($20.1m for the year, plus $10.4m for nine months, minus $15.7m for the same nine months a year earlier). Other metrics are still never combined across tags, because their tags can mean different totals, so a switch in one of those would still come back "not found".
- **Current portion of debt.** If an issuer reports no current portion at a date, it is counted as zero and the figure's note says so. An issuer that files it under a tag the lookup does not know would be undercounted.
- **Banks.** The lookup finds a bank's net income but has nothing for deposits, loans or charge-offs, and "revenue" and "cash" mean little for a bank.
- **Capital spending** was dropped: issuers tag it too differently to trust one figure.
- **Not every run lists every figure.** The model that reads the deck can skip a figure on one run and list it on the next. Reading twice helps but does not remove it.
- **Two issuers in one deck.** The tool takes one ticker per run and cannot tell two issuers' figures apart. A tester had to upload a pair-trade deck twice.
- **Vendor definitions.** A pitch built on a data vendor's revenue ran 0.3% to 0.6% under the filings in all four periods checked, which is under the 1% line but systematic.

Found while restyling (December 8):

- **The new look, run with two decks (December 8).** The upload page, the result page, the Product Page and the slides were restyled on December 8. The words and the checks are the same. `checks/check_page.py` (15 of 15) and `checks/check_sec.py` pass. Then two real runs on a local copy of the restyled page, recorded for the demo video: the real healthcare pitch came back with 9 figures checked, 9 matching and 0 flags, and the copy with three planted errors came back with 10 checked, 3 differing and 7 matching, all three planted errors flagged. Cost was not measured for these two runs. The restyled page on the live host has been loaded but no deck has been sent through it there.
- **The sample result at the top of the Product Page is drawn, not captured.** It repeats four rows and the counts from the December 8 run on the planted-error copy. The screenshot under it is the real capture of that run.
