# PitchCheck

<!-- This file is your Product Page. Replace everything in [brackets] with your own words.
     Your page updates about a minute after you commit. Never put an API key here: this page is public. -->

PitchCheck checks the numbers in a bond pitch against the issuer's SEC filings before a student fund's investment committee votes on it.

**Status, December 3:** the full version is online. It reads a deck, lists the figures it claims and compares each with the issuer's SEC filings. It needs an access code. No outside tester has used it yet.

[See it work](#see-it-work) · [Try it](https://arsh-project.onrender.com) · [Code](https://github.com/gen-ai-lab-f26/arsh-project)

## Who it's for

**The person:** Members of the investment committee (IC) of the fixed income fund in NYU Stern's student-managed investment fund (MPSIF). Every member writes bond pitches and reviews the others' before the vote.

**Today:** A member builds a deck from company filings, data terminals and broker quotes and uploads it to the fund's shared drive. Nobody checks the numbers before the IC votes.

**With PitchCheck:** Paste the pitch in. A table comes back with every number, whether it matches the filing, and a link to the filing. The reviewer reads only the flagged rows.

## See it work

![PitchCheck's result for a pitch with three planted errors: three rows marked Differs, each with the pitch's number, the filing's number and a likely reason](demo.png)

The screenshot shows my own pitch with three errors I planted to test the tool. They are synthetic.

[Watch the 90-second demo video](demo.mp4). It runs the real pitch first, then the copy with planted errors. · [Slides (PDF)](slides.pdf) · [Demo plan](https://github.com/gen-ai-lab-f26/arsh-project/blob/main/DEMO.md)

## How it works

All five steps run today, except that step 4's accept-or-dismiss buttons are not built: the writer reads the flagged rows on the page.

1. A bond pitch goes in as a .pptx or .pdf file.
2. The AI reads the pitch and lists the numbers it claims. It never supplies a financial figure.
3. Code pulls the issuer's reported figures from SEC's structured data and does the arithmetic, such as trailing twelve months. Prices, spreads and ratings are labeled "not in filings", not guessed.
4. The writer confirms the issuer and the pitch date, then accepts each flag or dismisses it with a reason. PitchCheck never edits the pitch.
5. A table of every number with its status and filing link comes out.

## Evidence

Baseline: a plain AI chat with the deck's text pasted in and no tools. The full log is in [TEST_LOG.md](https://github.com/gen-ai-lab-f26/arsh-project/blob/main/TEST_LOG.md).

| Check | Baseline | PitchCheck |
| --- | --- | --- |
| 1. A clean real pitch gets no false flags, and its figures are confirmed against the latest filing | Fail: it could not see the latest filing | Pass: 9 figures confirmed, 0 flags |
| 2. A clean real pitch with charts and tables | Fail: confirmed nothing | Pass: 27 figures confirmed, 0 flags |
| 3. Three planted errors in deck 2 (synthetic) | Caught 2 of 3 | Pass: 3 of 3 |
| 4. A units slip, a stale figure and a wrong total planted in deck 1 (synthetic) | Caught 2 of 3 | Pass: 3 of 3 in nine runs of nine, after two rounds of fixes |
| 5. Meant to break it: a bank | Fail: confirmed nothing | Fail: found only net income; it is not built for banks and says so |

### Outside testers

[What two or three people outside your team did when you handed it over without coaching, and where they got stuck.]

### What broke, and what we changed

[One real failure, how you found it, and the fix.]

## What it costs

**Per run:** $0.048, measured by running it ten times across three real decks on December 3 and dividing the total ($0.48) by ten.

**At 50 users:** about $10 a month. That is $0.048 a run × 4 runs a month × 50 users, plus $0 for hosting on a free tier.

## Our call

**[Ready for real users / Needs another round / Stop here]**

[Two or three sentences on why, pointing to your evidence.]

## Build log

### Ideation & build studio · November 24

**Idea.** A fact-checker for the bond pitches my fund's IC votes on. Nobody checks the numbers in a pitch today.

**Repo setup.** Made this repo from the class template, turned on the Product Page, and wrote the product brief in [INTENT.md](https://github.com/gen-ai-lab-f26/arsh-project/blob/main/INTENT.md).

**What I started.** Before writing the claim, I read three real pitches and checked two of them by hand against SEC data:

- Whole slides are prices, spreads and ratings, which filings cannot confirm.
- Most filing figures matched. One trailing-twelve-month revenue figure was 0.6% off, and one EBITDA figure differed because the data vendor defines it differently from the filing.
- Two of the three decks state a number two different ways, such as a position size or a spread.

So the first claim covered two checks: figures against filings, and the deck against itself.

**November 25.** I built the SEC lookup and the deck reader, then ran the baseline on two decks. A plain chat found the numbers stated two different ways, including the position size, but said it could not see filings newer than its training data. So I cut the deck-against-itself check and kept the one a chat cannot do.

**What I learned in class.** [Add.]

### Build studio · December 1

**What changed (December 3).** A check with planted errors found a real failure: the tool flagged all three errors in one run and only one in the next, because the prompt told the model to leave out anything it was unsure of, and a wrong number looks unsure. The prompt now says never to skip a figure that looks wrong, and the deck is read three times. Two readings still missed one planted error in some runs; three flagged all of them in ten runs out of ten. Three readings also raised one false flag on a clean deck, fixed with a rule in code. I measured the cost: 4.8 cents a run. A first-use pass of the page led to an empty date field, units on every figure, a warning for banks and a reason beside each flag.

**What outside testers found.** [No outside tester has used it yet.]

### Final demo · December 8

[What shipped, and what you would do next.]

## Who did what

Arsh Jain: everything (solo).

Models and tools used: Claude Code as the coding agent, for the repo setup, the pitch sizing and the first draft of the brief. [Add the model the product runs on once it is chosen.]
