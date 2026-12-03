# Demo plan: Tuesday, December 8, 5:00 PM, KMC 2-90

Five minutes, then two to three minutes of questions. Slides are for the first minute and the last two. The middle is the live product.

## Before class

1. Open https://arsh-project.onrender.com at 4:45 PM. The free server sleeps after 15 idle minutes and takes about a minute to wake, so load it early and reload it at 4:58.
2. Run one deck through it so you know the model key and SEC are answering. https://arsh-project.onrender.com/healthz/sec should say `"sec":"ok"`.
3. Put the two demo files on the desktop: the real pitch, and the copy with three planted errors.
4. Open three tabs: the slides, the live page, and the backup video (`docs/demo.mp4` on the Product Page).
5. Laptop charged, Wi-Fi on, notifications off.

## Run of show

| Time | What | Say |
| --- | --- | --- |
| 0:00 | Slide 1, cover | I run the fixed income fund in Stern's student-managed investment fund. PitchCheck checks a bond pitch's numbers against the company's SEC filings before we vote. |
| 0:15 | Slide 2, the problem | Ten of us write pitches and vote on each other's. The numbers come from filings, a data vendor and a broker screen, and nobody ties them back to the 10-Q. A plain chatbot told me every time that it cannot see last quarter's filing. |
| 0:55 | Slide 3, how it works | The model only lists what the deck says, with the quote. Code pulls the filing figure, does the arithmetic and sets the verdict. The model never supplies a number. |
| 1:25 | Live, run 1: the real pitch | Upload, ticker, the date on the pitch, Check. While it runs: it takes up to a minute and costs about 5 cents. Then: every figure is tied to a filing, nothing is flagged. Click one filing link. |
| 2:25 | Live, run 2: the planted-error copy | These three errors are mine, planted to test it, not a member's. Three red rows: a units slip, a stale cash flow figure, a wrong debt total. Read out the reason it gives for one. |
| 3:15 | Slide 5, evidence | Same model with the deck pasted in and no tools: it never confirmed a latest-quarter figure, and caught four of six planted errors. PitchCheck flags all six, 30 of 30 over its last ten runs. It fails on banks, and says so. |
| 3:45 | Slide 6, what broke | It was skipping the wrong numbers. My prompt said to leave out anything it was unsure of, and a wrong number looks unsure. I changed the prompt and it now reads the deck three times. Then the testers: three fund members ran three decks and could not tell what a result had and had not checked, so the result page now names the filing behind every line and lists what was not checked. |
| 4:15 | Slide 7, cost and first 50 | 4.8 cents a run, measured over ten runs. About $10 a month for 50 users. The first 50 are my committee, the rest of the fund through the other portfolio managers, then other schools' funds. |
| 4:40 | Slide 8, the honest call | Needs another round. It is safe as a second pair of eyes. It is not safe to treat a clean result as proof: it took three rounds of fixes to catch every planted error, every catch so far is one I planted, and it does not do banks. |

## If something breaks

- **The page is slow to wake:** keep talking through slide 3. It usually answers within a minute.
- **A run fails or hangs past a minute:** say so, switch to the backup video, and carry on from 3:15.
- **Run 2 flags two errors, not three:** say that this is the failure from testing showing up again, and that it is why the claim says nine in ten and not every.

## Likely questions

- **Why not just paste it into ChatGPT?** It cannot see a filing newer than its training data, and it supplies numbers from memory. Here the numbers come from SEC and the model supplies none.
- **Has it caught a real error?** Not yet. In the real decks checked, every in-scope figure was within 1% of the filing. That is the riskiest assumption in the brief.
- **What does it miss?** Prices, spreads, ratings, ratios, non-GAAP measures like EBITDA, banks, and numbers inside pictures.
- **Where is the human?** Confirming the company and the pitch date before the run, and deciding what to do with every flag after it. The tool never edits the deck.
- **What would you build next?** Catch every planted error on every run, add EBITDA with a stated definition, and warn earlier when the deck is about a bank.
