# INTENT.md: one-page product brief

**Product:** PitchCheck · **Team:** Arsh Jain (solo) · **Product Page:** https://gen-ai-lab-f26.github.io/arsh-project/ · **Live:** https://arsh-project.onrender.com

## 1. Who is it for?

- **The person:** Members of the investment committee (IC) of the fixed income fund in NYU Stern's student-managed investment fund (MPSIF). About 10 people. Every member writes bond pitches and votes on the others'.
- **How you'll reach them to test:** I am the fund's portfolio manager. I sent the IC the link on December 3, and three members each ran a deck on their own and wrote up what they found.

## 2. Their workflow today, and with your product

- **Today (before):** A member builds a deck from company filings, data terminals and broker quotes and uploads it to the fund's shared drive. Nobody checks the numbers before the IC votes.
- **With your product (after):** Upload the deck, name the company and the pitch date. In about a minute a table comes back: each revenue, income, cash flow, cash and debt figure in the deck, whether it matches the company's SEC filing, the filing's value and a link to the filing. The writer reads the flagged rows.

## 3. Your core claim

On a real bond pitch for a US company, PitchCheck flags at least 9 in 10 of the reported figures that are more than 1% away from the issuer's filings as of the pitch date, raises no more than one false flag per pitch, and takes about a minute.

## 4. Why not just use a plain AI chat?

- A plain chat cannot see a filing newer than its training data. On every deck in the baseline it said so and checked no latest-quarter figure.
- Here the filing figures come from SEC's own data, pulled by code, and code does the arithmetic and sets each status. The model only lists what the deck says. It never supplies a financial figure.
- Every row links to its filing. Prices, spreads and ratings are left out, not guessed.
- Of 6 errors I planted, a plain chat caught the 4 that the deck contradicts elsewhere. PitchCheck now flags all 6, including the 2 the deck gives no way to spot: 30 of 30 across its last ten runs, after two rounds of fixes.

## 5. Where a person checks the AI

The writer confirms the company and the pitch date before the run. PitchCheck never edits the pitch. Each flag shows the pitch's number beside the filing's number, the quote it came from and the filing link, and the writer decides what to change.

## 6. What one run costs

- **Cost per run:** `$0.048`
- **How you measured it:** Ten runs across three real decks on December 3: $0.48 in total, from $0.01 to $0.10 a run. OpenRouter's usage page rose by $0.45 over the same runs.
- **Monthly cost for 50 users:** $0.048 a run × 4 runs a month × 50 users = $9.50, plus $0 hosting, so about $10 a month. A member writes two pitches a month and checks only their own; I assume each is checked twice, on the draft and after fixes. Render's free tier is enough for 200 short runs a month; it sleeps when idle and takes about a minute to wake.

## 7. Your first 50 users

- **Who:** the 10 members of the fixed income IC, then the other 30 or so students in MPSIF's other funds, then about 10 analysts from student-managed funds at other schools. It reads any pitch about a US company, but it has only been tested on bond pitches.
- **Where:** the IC's group chat and weekly meeting. For the other funds, I ask each portfolio manager to post it to their analysts.
- **What I'll say:** "Before your pitch goes to the committee, upload the deck here. In about a minute it checks your revenue, cash flow and debt numbers against the company's latest 10-Q and links each one to the filing. A chatbot can't do that for last quarter. It's free and your deck isn't stored."

## 8. Not building (yet)

- Prices, yields, spreads, ratings and bond terms. Filings' structured data does not hold them.
- Banks, sovereigns, structured products, and private or non-US issuers.
- Ratios and non-GAAP measures such as leverage, EBITDA and free cash flow. They are labeled, not checked.
- Numbers a deck states two different ways. A plain chat already catches these.

## 9. Riskiest assumption

That real pitches contain filing figures that are wrong. In the decks checked so far, every in-scope figure matched or was within 1%, so every catch in testing is an error I planted. If that holds across the IC's decks, the value is the confirmation and the filing links, not the catches. Evidence and limits are in `TEST_LOG.md`.
