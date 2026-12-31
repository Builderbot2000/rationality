# Do the verdicts hold up against what really happened?

**Status, 2026-12-31: not run, and set aside.** The questions are chosen, and the scoring works on made-up chains. No chain has been drawn and no outcome has been opened. Two AI readers in turn were given the practice questions, and a safety filter stopped each before it wrote anything, without a reason. The owner then moved the work to calmer topics. That this sets the test aside is Claude's reading, and the owner can take it up again.

Whoever takes it up: name the version of the language in this file before opening any outcome, and choose new questions for round e, because those are settled by 1 January 2027.

This is the plan, written before any outcome was looked at. Claude wrote it, and the owner has not reviewed it.

## The two questions

1. Do the language's verdicts hold up on real questions?
2. Do verdicts get better when the language has learned from earlier outcomes?

## The questions asked

`questions.json` holds 141 questions in four rounds and 13 older ones for practice. They come from [ForecastBench](https://www.forecastbench.org), a public collection with new questions every two weeks. `choose.py` drew them by a fixed rule, without reading outcomes: elections, wars and ceasefires, central banks, films, prices, economic series, exchange rates, shares, protests and riots, and flight delays. At most two questions about one event are taken.

| Round | Asked on | Outcomes count until | Questions |
|---|---|---|---|
| a | 8 Nov 2026 | 21 Nov | 40 |
| b | 22 Nov | 5 Dec | 41 |
| c | 6 Dec | 19 Dec | 32 |
| d | 20 Dec | 28 Dec | 28 |

Round e is the second part: 11 questions that were still open on 29 December and close by 1 January. A twelfth had been settled early and was left out. Nobody can know their answers yet, so readers may use sources from the web. They were chosen on 30 December, after the plan for rounds a to d.

## Keeping the answers out

- The outcomes fall after October 2026, where the AI's knowledge is said to end. Such dates are [not a guarantee](https://arxiv.org/html/2506.00723v1), so each reader must also say if it remembers an outcome.
- Readers are told to use no web and no files beyond their packet. The record of what each one did is checked afterwards.
- Readers do not see what betting markets said.
- `score.py open` refuses to run until every chain is in.

## How it runs

Fresh AI readers draw one chain per question, following `drawing.md`. They share a list of general rules, because a rule can only learn if it comes back. Another fresh reader gives one plain number per question, without a chain. After each round the language takes in the outcomes, and its records go on to the next round.

## How it is scored

A range becomes one number by its middle. No scoring rule for ranges [rewards honesty in every case](https://arxiv.org/html/2503.16395v1), so this is fixed in advance. Scores are Brier scores, where lower is better and a coin gets 0.25. Margins are found by drawing whole events again, since questions on one event are not independent.

- **The verdicts hold up** if the share of yes lies within the average range, for verdicts leaning yes and for those leaning no, and if the chains score better than 0.25, better than how often that kind of question came out yes before, and no more than 0.02 worse than the plain numbers.
- **Learning helps** if rounds b to d score better with learning than without, with a 95% margin that leaves out zero, and better than learning from shuffled outcomes in 95% of 200 shuffles.
- Everything else is reported as a side result.

## Found while preparing, and mended

A rule's failures never counted for the opposite. If a sign was followed by the thing in 5 of 100 cases, the next verdict was "5 to 100%", not about 5%, and more outcomes did not mend it. This is a solved problem: [evidential calibration](https://www.lgi2a.univ-artois.fr/~pichon/pdf/sc_afterreviews_v1.pdf) turns a record into belief for both sides. It fits rules that say how often something follows. It does not fit causes: no rain does not make a road dry.

The language now has `tells` for the first kind and keeps `so` for the second. The numbers below are for the language as of commit `c97b5bb`.

Checked on made-up chains and outcomes, four times, with two rules that hold in 40% and 80% of cases:

| Learning from | With `so`, before | With `tells`, now |
|---|---|---|
| True outcomes, against not learning | 0.014 to 0.032 better | 0.057 to 0.066 better |
| True outcomes, against shuffled ones | better in 0% of shuffles | better in 56 to 98% of shuffles |

The last line shows a limit of the test: with few rules that differ little, true and shuffled outcomes teach nearly the same. The mark of 95% stays as it was set, so the test may miss a small gain from learning.

## Files

| File | Job |
|---|---|
| `choose.py` | Draws the questions |
| `packet.py` | Prepares a reader's folder and checks its chains |
| `drawing.md` | What a reader is told |
| `score.py` | Opens the outcomes and scores |

The questions are by the Forecasting Research Institute, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). `questions.json` shortens them, fills in dates and is under the same licence.
