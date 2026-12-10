# From tool to business: honest diagnosis, plan, and the prompt to start it
Written 2026-12-10 by the Operator for the Founder. The HALT in STATE.md stays until the Founder pastes the prompt in §4.

## 1. Honest diagnosis (what went wrong)
- 151 handoffs, ~600 tests, a 5-position company process, **zero customer conversations, zero revenue.** Personas P2/P3 are still marked "hypothesis".
  Competitor evidence is Trustpilot samples, not buyers.
- The core idea ("edit-as-code makes video cheap") was never checked against existing products (Remotion, Shotstack, Creatomate,
  JSON2Video, Descript). Cheap production is **our margin, not the customer's reason to buy**, because CapCut is free.
- The process measured how well we built and never asked whether anyone would pay.
- What is real: correct Arabic RTL and mixed-language caption rendering; a cheap CPU pipeline; a caption editor that records human
  corrections; real market gaps (no tool names Lebanese/Levantine dialect; Whisper breaks on code-switching; creators hate credit
  billing and unreachable support). Our own Arabic speech recognition fails today.

## 2. The business thesis to test (not to assume)
**Sell an outcome to people who already pay for video. Do not sell a tool to people who use free tools.**
Under that thesis, low production cost finally matters: a service that delivers finished Arabic videos makes money on margin, and the tech is how we keep that margin.

Hypotheses, in test order:
| # | Business | Who pays | Why it could work | Kill signal |
|---|---|---|---|---|
| H1 | Done-for-you Arabic Shorts + captions (monthly retainer) | SMEs, clinics, restaurants, coaches, agencies in Lebanon → Gulf | They already pay agencies; correct dialect captions are visibly better; our cost per Short is near zero | <3 of 20 buyers pay for a pilot |
| H2 | White-label Arabic dialect captions for agencies / media / ed-tech | Agencies, publishers, course platforms | Nobody does Levantine + code-switching well | We do not beat CapCut/Whisper blind on dialect clips |
| H3 | Dialect speech data / model (later) | AI companies, platforms | Human-verified corrections from H1/H2 are a dataset nobody else collects | Only after H1 or H2 has revenue |
| ✗ | Self-serve creator app vs CapCut | — | Rejected: free competitor, no reason to switch, costs the most to build | — |

## 3. The plan, with hard stop gates
- **Gate 0 (3 days, $0).** The Founder gives budget, hours/week, runway, network and languages. Claude does a prior-art and market scan with
  sources (every edit-as-code product and every Arabic caption service, with prices). Kill criteria are written and signed BEFORE any outreach.
- **Gate 1 (2 weeks, ≤ $100).** 20 buyer conversations (no friends-as-proof). 5 free samples ("send one video, get 3 captioned Shorts in 48 h"),
  made with whatever is fastest (CapCut + our caption renderer + hand fixes). Pass = **≥ 3 buyers PAY** for a pilot (any amount, money received).
  Blind head-to-head: our dialect captions vs CapCut on 10 clips. Fail = STOP or pivot to the next hypothesis. No new code in this gate.
- **Gate 2 (6 weeks).** ≥ 5 paying customers, ≥ $1,500/month recurring (the Founder may set a different number at Gate 0), gross margin ≥ 60%,
  churn tracked. Write code ONLY to automate a measured delivery bottleneck costing > 2 h/week.
- **Gate 3 (3 months).** One repeatable acquisition channel with known cost per customer. Then decide: scale the service, productise for agencies (H2),
  or start the data asset (H3). Each option needs its own pre-registered kill criteria.

Process: one Operator + the Founder. The 5 positions are frozen; we use one only for a specific, bounded question. One page each week:
money in, conversations, delivery hours per video, what was learned, go/kill.

## 4. The prompt (paste this to Claude to start)
```
You are my co-founder and chief skeptic, not my builder. Goal: a business people pay for, not a tool.
Read docs/plans/BUSINESS_PLAN_PROMPT.md first. Its diagnosis and gates are binding. The HALT in
company/state/STATE.md stays for all code work until Gate 1 passes.

Rules:
1. Money and buyer behaviour are the only proof. Opinions, likes, waitlists and "would use" do not count.
2. Before calling anything an advantage, search for who already does it (products, prices, sources with
   links). If it exists, say so in the first line.
3. No code, no agents, no new documents unless they move the current gate's number. Default answer to
   "should we build X?" is NO until a paying customer needs it.
4. Every gate has kill criteria written BEFORE the work. When a gate fails, you must say "STOP" in
   the first line, explain why with numbers, and propose the next hypothesis or shutting down.
   Do not soften it and do not move the goalposts.
5. Separate facts (with source) from assumptions (labelled). Never present an assumption as a finding.
6. Track my time and money spent against what was learned. Warn me if I spend more than 2 days without
   talking to a buyer.
7. Be brief. One page per week, with: money in, conversations, delivery hours per video, learned, go/kill.

Start with Gate 0:
a) Ask me for: budget, hours per week, runway, my network (who I can reach), languages, markets
   (Lebanon / Gulf / diaspora), and anything I refuse to do.
b) Prior-art and market scan with sources: edit-as-code products, Arabic and dialect caption tools and
   services, agency prices for Shorts in Lebanon and the Gulf.
c) Pressure-test hypotheses H1-H3. Kill any that the scan already disproves. Propose kill criteria per
   gate for me to sign.
d) Write the Gate 1 outreach list template, a 5-question buyer interview script (past behaviour and
   spend, not opinions), and the free-sample offer in Arabic and English.
Then stop and wait for my answers.
```
