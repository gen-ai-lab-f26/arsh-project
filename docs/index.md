<section class="hero">
<div class="hero-copy">
<p class="eyebrow">PitchCheck · Final project</p>
<h1>Check the numbers before the committee votes.</h1>
<p class="lede">PitchCheck checks the numbers in a bond pitch against the issuer's SEC filings before a student fund's investment committee votes on it.</p>
<p class="actions"><a href="https://arsh-project.onrender.com">Try it</a><a href="#see-it-work">See it work</a><a href="https://github.com/gen-ai-lab-f26/arsh-project">Code</a></p>
<p class="status"><strong>Status, December 3:</strong> the full version is online. It reads a deck, lists the figures it claims and compares each with the issuer's SEC filings. It needs an access code. Three fund members have tested it.</p>
</div>
<figure class="report">
<div class="report-bar"><span>Result</span><span class="mono">Sample · run of December 3</span></div>
<div class="report-body">
<p class="report-title">Test copy of my pitch <span class="mono">3 planted errors</span></p>
<p class="report-meta mono">PITCHCHECK RESULT <span>Filings to 2026-11-20</span> <span>10-Q filed 2026-11-04</span></p>
<div class="strip">
<div><span class="k">Checked</span><b>10</b><span class="s">Figures tied to a filing</span></div>
<div><span class="k">Differ</span><b class="neg">3</b><span class="s">More than 1% off</span></div>
<div><span class="k">Match</span><b>7</b><span class="s">Within 1% or rounding</span></div>
<div><span class="k">Not checked</span><b>6</b><span class="s">Non-GAAP, listed</span></div>
</div>
<table class="rows">
<thead><tr><th>Status</th><th>Figure</th><th class="n">Pitch</th><th class="n">Filing</th><th class="n">Gap</th></tr></thead>
<tbody>
<tr class="bad"><td>Differs</td><td>Cash from operations<span class="sub">Year to date, 2026-09-30</span></td><td class="n">$10.6bn</td><td class="n">$15.32bn</td><td class="n">−30.8%</td></tr>
<tr class="bad"><td>Differs</td><td>Long-term debt<span class="sub">At 2026-09-30</span></td><td class="n">$67.0bn</td><td class="n">$60.68bn</td><td class="n">+10.4%</td></tr>
<tr class="bad"><td>Differs</td><td>Q3 revenue<span class="sub">Looks like a units slip</span></td><td class="n">$108.4m</td><td class="n">$108,399m</td><td class="n">−99.9%</td></tr>
<tr><td>Matches</td><td>Cash from operations<span class="sub">Nine months, a year earlier</span></td><td class="n">$7.2bn</td><td class="n">$7.25bn</td><td class="n"></td></tr>
</tbody>
</table>
</div>
<figcaption>From a December 3 run on my own pitch with three errors I planted, redrawn here. The full result is in the screenshot below.</figcaption>
</figure>
</section>

## Who it's for

**The person:** Members of the investment committee (IC) of the fixed income fund in NYU Stern's student-managed investment fund (MPSIF). Every member writes bond pitches and reviews the others' before the vote.

**Today:** A member builds a deck from company filings, data terminals and broker quotes and uploads it to the fund's shared drive. Nobody checks the numbers before the IC votes.

**With PitchCheck:** Paste the pitch in. A table comes back with every number, whether it matches the filing, and a link to the filing. The reviewer reads only the flagged rows.

## See it work

<div class="shot">
<div class="frame">
<div class="bar"><i></i><i></i><i></i><span>PitchCheck result</span></div>
<img src="demo.png" alt="PitchCheck's result for a pitch with three planted errors: three rows marked Differs, each with the pitch's number, the filing's number and a likely reason">
</div>
<p class="cap">The screenshot shows my own pitch with three errors I planted to test the tool. They are synthetic.</p>
</div>

<div class="video">
<div class="frame"><video controls preload="metadata" playsinline poster="demo-poster.jpg" src="demo.mp4"></video></div>
<p class="cap">The 90-second demo. It runs the real pitch first, then the copy with planted errors. The screenshot and the video were recorded on December 3; the result page has been reworked and restyled since.</p>
</div>

[Watch the 90-second demo video](demo.mp4) · [Slides (PDF)](slides.pdf) · [Demo plan](https://github.com/gen-ai-lab-f26/arsh-project/blob/main/DEMO.md)
{: .links}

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
| 1. A clean real pitch gets no false flags, and its figures are confirmed against the latest filing | <span class="pill fail">Fail</span> It could not see the latest filing | <span class="pill pass">Pass</span> 9 figures confirmed, 0 flags |
| 2. A clean real pitch with charts and tables | <span class="pill fail">Fail</span> Confirmed nothing | <span class="pill pass">Pass</span> 27 figures confirmed, 0 flags |
| 3. Three planted errors in deck 2 (synthetic) | <span class="pill part">Partial</span> Caught 2 of 3 | <span class="pill pass">Pass</span> 3 of 3 |
| 4. A units slip, a stale figure and a wrong total planted in deck 1 (synthetic) | <span class="pill part">Partial</span> Caught 2 of 3 | <span class="pill pass">Pass</span> 3 of 3 in nine runs of nine, after two rounds of fixes |
| 5. Meant to break it: a bank | <span class="pill fail">Fail</span> Confirmed nothing | <span class="pill fail">Fail</span> Found only net income; it is not built for banks and says so |

### Outside testers

Three fund members each ran a different kind of deck on December 3: a single-issuer technology deck, a relative-value deck on two power and utility issuers, and a high-yield software deck. All three found the upload quick. They got stuck on what the result meant: which filing each line was checked against, which figures the tool had worked out itself, and which figures it had never checked. The tester with the two-issuer deck had to upload it twice, once per ticker.

### What broke, and what we changed

**From the testers:** a clean or short result could be read as a sign-off, or as a warning, when it was neither. The result page now states the filing cutoff date, names the filing beside every figure, tags figures it works out, and lists what it did not check in a box under the summary.

**From my own checks:** on a deck with three planted errors, the tool flagged all three in one run and one in the next. The prompt told the model to leave out anything it was unsure of, and a wrong number looks unsure. The prompt was changed and the deck is now read three times.

## What it costs

<div class="stats">
<div class="stat"><b>$0.048</b><span><strong>Per run</strong>, measured by running it ten times across three real decks on December 3 and dividing the total ($0.48) by ten.</span></div>
<div class="stat"><b>About $10</b><span><strong>A month at 50 users.</strong> That is $0.048 a run × 4 runs a month × 50 users, plus $0 for hosting on a free tier.</span></div>
</div>

## Our call

<div class="verdict">
<p class="label">Is it ready for real users?</p>
<p class="word">Needs another round</p>
<p>It does one thing a plain chat cannot: it confirms a deck's reported figures against the latest filing in about a minute, with a link for each, for about 5 cents. But every error it has caught is one I planted, it took three rounds of fixes to catch all of those, and it does not handle banks or decks about two issuers. It is safe as a second pair of eyes before a vote. A clean result is not proof that a deck is right.</p>
</div>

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

### Build studio · December 1

**What changed (December 3).** A check with planted errors found a real failure: the tool flagged all three errors in one run and only one in the next, because the prompt told the model to leave out anything it was unsure of, and a wrong number looks unsure. The prompt now says never to skip a figure that looks wrong, and the deck is read three times. Two readings still missed one planted error in some runs; three flagged all of them in ten runs out of ten. Three readings also raised one false flag on a clean deck, fixed with a rule in code. I measured the cost: 4.8 cents a run. A first-use pass of the page led to an empty date field, units on every figure, a warning for banks and a reason beside each flag.

**What outside testers found.** Three fund members ran three different decks. The upload was easy; reading the result was not. They could not tell which filing a line was checked against or what had been left unchecked, so I rebuilt the result page around those two questions. One tester's deck covered two issuers, which the tool still cannot handle in one run.

### Final demo · December 8

**What ships.** A live page that reads a .pptx or .pdf pitch, lists its revenue, income, cash flow, cash and debt figures, and checks each against the issuer's SEC filings as of the pitch date. Each row shows the deck's quote, the filing's number, the filing it came from and, when it differs, a likely reason.

**What I would do next.** Handle decks about two issuers, check EBITDA and leverage against a stated definition, cover banks, and run it on every deck in the fund's drive to find out whether real pitches contain errors it can catch.

## Who did what

Arsh Jain: everything (solo).

Models and tools used: Claude Code as the coding agent, for the repo setup, the pitch sizing and the first draft of the brief. The product runs on Google's Gemini 3.8 Flash through OpenRouter. Claude Sonnet 5.5, DeepSeek V4 Flash, GLM-5.3-Flash and MiMo-V2.6-Pro were tried in testing.
