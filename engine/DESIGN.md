# Design of the built engine

What the engine in this folder was made to do, and what fills it. How to run it: [README.md](README.md).
*Generated from `spec/project.json` (sha256 `baffae1a5dea1342ea16954ba2956c401ff8722d608aeab410a9f0d542d90704`), as of 2026-12-26. Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*

> Built for the goal as it stood before 2026-12-28. What becomes of it under the [current design](../DECLARATION.md) is an open question.

## What it was made for

The engine, in the owner's words, "formalizes semantic content into proofs and runs those proofs against an existing universe of proven arguments and observed knowledge to form a rational verdict." The goal then was to **list every job that engine must do**, so that each job can be handed to an established theory someone else already built, and to list the machine parts those theories need in order to run. The owner does not develop a grand theory of their own.

- **What the engine is (owner, 2026-12-20 and 2026-12-22):** a machine that runs by fixed rules, operated by the user and an AI together. AI is a flexible joint for the parts that fixed rules cannot do (machine part 2). It never runs or replaces the engine. That joint must work with an AI subscription too.
- **Method:** jobs come from walking tiny examples by hand, in the owner's or everyday words. Theory words are flagged. Choosing happens only with the whole table in view.
- **Fill-in method (owner, 2026-12-22):** unopinionated, opinions declared, atomic, with type theory as the outer namespace that the other theories are defined inside.
- **Choose all jobs at once (owner, 2026-12-22):** each choice changes which theories still fit the other jobs, so never fix one job and move on. When two full covers compete, the one with the least for us to invent wins.

**Last milestone:** The built engine passes performance criteria in how it follows nuances that are added to an argument one at a time: the verdict changes shape as it should. (The owner calls this the second milestone, counted from the built engine.) Status: passed on 2026-12-26 at the second try, with all 16 types of remark: two fresh readers each got 16 of 16. The first try failed, with 12 and 15 of 16, and led to two mends (`tests/nuances/README.md`).

## The ten jobs

1. Take the words in.
2. Find the point and the reasons given for it.
3. Tell when two bits of wording mean the same thing.
4. Rewrite each statement in an exact form, and note which words became what.
5. Draw the map: each statement is a dot; each line between dots has a kind: *forces*, *lifts*, *rival* or *clash*.
6. Put the relevant items from the store onto the map, each with its own degree of faith.
7. Give each dot its starting faith from a declared commitment, and each *lifts* line its strength from an item in the store or a declared commitment; flag any that has none.
8. Let faith travel along the lines, both ways, until it settles. The answer must not depend on the order the lines are walked.
   - 8b. If it does not settle, or more than one answer is possible, say so instead of picking one.
9. If two dots held with indisputable faith clash, stop and report both.
10. Give the degree of faith in the point, and show the journey that produced it.

```mermaid
flowchart LR
  W[Words]
  ST[(Store: proven arguments, seen, common sense,<br/>commitments, each with faith)]
  R[Report both items]
  R2[Say so]
  J1[1 Take in]
  J2[2 Point and reasons]
  J3[3 Same meaning]
  J4[4 Exact forms + rewrite log]
  J5[5 Draw the map]
  J6[6 Add relevant store items]
  J7[7 Starting faith from commitments]
  J8[8 Faith travels until settled]
  J9{9 Indisputable clash?}
  J10[10 Degree of faith + journey]
  W --> J1
  J1 --> J2
  J2 --> J3
  J3 --> J4
  J4 --> J5
  J5 --> J6
  ST --> J3
  ST --> J6
  J6 --> J7
  ST --> J7
  J7 --> J8
  J9 -- yes --> R
  J8 --> J9
  J8 -- doesn't settle /<br/>several answers --> R2
  J9 -- no --> J10
```

### What goes in and out

Each job has a fixed input and output, so whatever fills it can be swapped.

| Job | Takes in | Gives out |
|---|---|---|
| 1 Take in | Text or a file | Plain text |
| 2 Point and reasons | Plain text | Statements, each marked as a point or a reason, and which reasons back which point |
| 3 Same meaning | Statements, both from the text and from the store | Groups of statements that mean the same thing |
| 4 Exact forms + rewrite log | Statements and groups | One exact form per group, plus the rewrite log |
| 5 Draw the map | Exact forms and the reason links | Dots and lines; a line *forces* only when the checker (machine part 5) proves it, otherwise it *lifts* |
| 6 Add relevant store items | The map and the store | The map plus relevant store items as dots, with their faith, and *rival* and *clash* lines |
| 7 Starting faith from commitments | The map, the store and the commitment register | A starting faith on each dot, traced to a declared commitment, and a strength on each *lifts* line; or a flag where there is none |
| 8 Faith travels until settled | The map with starting faiths | A settled faith on each dot, the same in any walking order; or "does not settle" / "several answers" |
| 9 Indisputable clash? | The map after faith has travelled | Stop, and the two clashing items |
| 10 Degree of faith + journey | The settled map | Degree of faith in the point, and the journey: what raised it, what lowered it, which commitments it rests on |

### Words used

| Term | Reading |
|---|---|
| Job | One thing the engine must be able to do. Written only in the owner's words or everyday words. |
| Slot | A job with a fixed input and output. Any theory that takes in the same and gives out the same can fill it, and can be swapped later. |
| Theory word | A word that belongs to one particular theory. It is flagged, and its assumptions enter only when that theory is matched to a job. |
| Verdict | A **degree of faith** in the point, given as a range, such as "between 0.3 and 0.8"; not a yes or no. |
| Store | What the engine already holds: proven arguments, things seen, general knowledge (common sense), and declared commitments. Items in it can be uncertain. |
| Commitment | Something someone openly declares they will go by (the Thesis's "normative"). Every starting faith traces back to one. |
| Dot / line | A statement on the map / a relationship between statements. Several reasons can share one line to the same point. |
| Forces / lifts | If all the reasons on the line are true, the point must be / the reasons on the line together make the point more believable. |
| Rival / clash | The two could both be true and share the credit / they cannot both be true. |

## Machine parts

| # | Part | Jobs |
|---|---|---|
| 1 | A way in for text | 1 |
| 2 | The AI joint: for reading work that fixed rules cannot do | 2, 3, 4 |
| 3 | The controls that the user and the AI share to operate the machine | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 |
| 4 | One store. It keeps what the noun Store lists, the map, the rewrite log, and who declared each commitment (the commitment register). Finding relevant items and spotting a dot with no starting faith are look-ups in it | 3, 4, 5, 6, 7 |
| 5 | One rule-runner: applies the chosen theories' rules by fixed steps. It is asked whether a line *forces*, what the faith is, whether indisputable items clash, and what the answer rests on | 4, 5, 8, 9, 10 |

Tests run on the machine (not parts of it):

- Accuracy bench: hand-checked examples that measure how often the reading is right (jobs 2, 3, 4)
- Order test: checks that the answer is the same in any order, and that not settling is reported (job 8)

## Theories

What currently fills the skeleton. Everything here is provisional, can be swapped, and is not part of the skeleton. Where a pick works differently from a job, the job is right.

All theories are defined inside type theory (owner, 2026-12-22).

| Job | Pick |
|---|---|
| 1 Take in | F |
| 2 Point and reasons | X with I's patterns as its templates, carried out by a language model; every reason it adds is marked as added, so it is never shown as the writer's own |
| 3 Same meaning | R (each statement forces the other), over one shared word list |
| 4 Exact forms + rewrite log | R, written by a language model |
| 5 Draw the map | X gives the lines, R proves each *forces* and *clash*; *lifts* is *forces* with a doubtful reason in it, *rival* is a clash with an unspoken reason |
| 6 Add relevant store items | Y: only items that take part in a proof count; U only suggests unlinked items |
| 7 Starting faith from commitments | Y |
| 8 Faith travels until settled | Y |
| 9 Indisputable clash? | Y |
| 10 Degree of faith + journey | Y: the smallest sets of items that prove or disprove the point; amounts raised or lowered: gap |

The letters stand for:

| Id | Theory | Assumes | Needs from outside |
|---|---|---|---|
| E | Institution theory (adopted earlier) | Nothing about degrees | — |
| F | Plain text intake (engineering only) | Input arrives as text | File and format readers |
| I | Argumentation schemes (Walton) | A fixed catalogue of patterns | The catalogue |
| R | First-order logic | In a given world a statement holds or it does not | A shared word list, an automatic prover |
| U | Search by meaning (premise retrieval) | Statistical, can miss items without saying so | A trained model; an accuracy bench |
| X | Argument reconstruction (premise-and-conclusion analysis; theory of dialectical structures) | Every argument can be rewritten so that its reasons force its point (disputed among philosophers) | A language model to do the rewriting; I's patterns as templates, so that working back from an effect to a cause carries the reason "no other explanation is as good"; R to check that the reasons force the point |
| Y | Probabilistic argumentation (assumption-based reasoning; Haenni, Kohlas, Lehmann) | Each uncertain item either holds or fails; finitely many uncertain items; items unrelated unless linked (a default); combinations that contradict what is known are thrown out; faith is the chance that what is held *proves* the point, not that it is true | Reasons that truly prove things (X or R); a range for each uncertain item, or none ("no idea"); a program for the counting (a projected weighted model counter such as Ganak) |
| AA | Logical credal networks | A statement is unrelated to those it is not linked to, given the ones it is directly linked to | R; a journey for job 10 (none published that we found); a faster method, since the exact one is limited to about 11 statements |

All 27 candidates that were compared, and what each covers, are in `spec/project.json`.

Where the picks work differently from the jobs:

- Jobs 3 and 4: R can only tell that two statements mean the same once both are in exact form, so job 3 leans on job 4.
- Jobs 5 and 7: in the pick only *forces* and *clash* are basic. A *lifts* line has no strength of its own; the doubt sits in one of its reasons.
- Job 8: nothing travels in Y. It counts combinations, which gives one answer in any order.
- Job 9: Y finds any group of items that cannot all hold, which may be more than two.

Open points:

- Faith theory: Y's first place is a close call. The ranking gave Y full marks on jobs 5 and 7, though it works differently from both. With half marks there, logical credal networks (AA) comes first. Y stays the pick because AA's exact method ran past 24 hours at 12 statements in its own paper. Script: project file `archive/research/reexamination/check.py`.
- Institution theory (E), adopted earlier by the owner, is not in the current picks: R already does its part here.
- "Ought" sentences: R treats "ought" as just another word.
- Job 10: no published cover found for how much each item raised or lowered a *range*. The engine uses the fallback: remove the item and count again.
- Job 6: a store item whose link was never written, and which search misses, is left out silently.
- Every cover with exact statements: keeping one word list as the store grows. Published methods keep names consistent within one text; none was found for a growing store.
- X: a language model has to guess the unspoken reasons. Published tests judged faithfulness to the text mostly with other models.
- X's published automatic method fills in a general "if these reasons, then this point" for working back from effect to cause. With that, a rival (the street cleaner) no longer lowers faith. The version that names rivals is one of I's published patterns and must be the one used.
- Y: exact *ranges* need up to twice the runs for every item that has one. The engine needs this only for items that can move the answer both ways, and first puts together items that act as one. A published shortcut may fit (credal sentential decision diagrams, arXiv 2008.08524); not checked.
- Y: what happens when an item is itself spoken against is settled by grounded semantics (Dung), applied to each possible situation, as in published probabilistic argumentation.
- The working pick has run on the wet-road argument, on one piece of the owner's sample chain (points 2, 3, 6, 7, 8 and 9), on 18 short texts and on seven arguments that grew by one remark at a time. No reading by the owner's own AI app has been tried.
- "No idea" is the whole range 0 to 1 (owner's decision card, 2026-12-21). Y can hold that in two ways: as any number from 0 to 1, or as no number at all. The engine uses the second for an item with no commitment behind it, because with the first a bare claim raised the answer. A commitment declared as 0 to 100% still means any number.
- Long arguments: every further reason lowers the low end. In the piece of the owner's chain, seven reasons, five at 80 to 100% and two at 70 to 90%, left the point at 16 to 100%.

## Software

| For | Pick |
|---|---|
| Part 1, way in for text | MarkItDown |
| Part 2, AI joint | The user's own AI app, connected through MCP (an open standard for plugging tools into AI apps) |
| Part 3, shared controls | A page of our own, served to this computer only, and a command line. An MCP Apps panel scored best but opens only inside an AI app, so the user could not operate the machine without one |
| Part 4, store | SQLite, with its built-in word search |
| Part 5, rule-runner | Agda holds the rules; Z3 (logic, clashes, journey) and dd (faith, with decision diagrams) apply them quickly. A small search of our own finds the lowest chance inside the ranges (NumPy) |
| Accuracy bench | A small script of our own, scored by fixed rules (`tests/readings/`). promptfoo was the earlier pick; it calls AI models itself, while here the readers were Claude subagents that work through the engine's own connection |
| Order test | Hypothesis |

Claude's assumptions behind these picks, not decided by the owner:

- The engine runs on one person's own computer. SQLite and MarkItDown win only with this and the next two; without them SQLite ties with PostgreSQL, and MarkItDown with Docling and Apache Tika.
- It should install on Windows without extra steps. The part of dd used here is plain Python. Not tried on Windows.
- It is mostly written in one programming language and needs no server.
- Agda already written in this project counts in Agda's favour. Without that, Agda ties with Lean and Rocq.
- After the owner's rule (least for us to invent or build), ties are broken by orders Claude chose. Theories: half-done jobs, number of pieces, how little tried. Software: extra setup, number of tools, how little tried.
- Z3 and Ganak came first with or without the assumptions above (script: project file `archive/research/review-check.py`). Ganak was replaced by dd on 2026-12-26, once real maps showed what it could not do. The scores themselves are Claude's judgements from reading.

Open points:

- Z3 can run out of time on statements with "all" and "some". A time-out must be reported, never read as "not proven".
- Subscription: reading long texts and running the accuracy bench use up the plan's limits. How much has not been measured.
- The AI company can change the model behind a subscription, so the accuracy bench has to be run again when it does.
- Agda does not check the answers of Z3 or dd. On maps of up to 10 items Agda recounts dd's part and compares, taking the proofs Z3 found as given; on large maps the two are trusted. Lean, the closest rival to Agda, has published checkers for both kinds of answer.
- Word search misses an item that uses different words for the same thing.
- In a scratch test Agda proved that the order of known facts never changes what is proved. The order of uncertain items is tested on random cases, not proved.
- Who accepts the AI's readings is undecided. The engine records a reading once it passes the fixed checks, and logs who made every change.

## Examples walked

1. "The road is wet. If it rained, the road is wet. So it rained." Store: A street cleaner went by. Street cleaners make roads wet. The reasons only lift the point; the cleaner is a rival. In the engine: 70 to 100% before the cleaner, 0 to 100% after.
2. "If it rained, the road is wet. It rained. So the road is wet." Store: Someone saw it rain. The reasons force the point. In the engine: 72 to 100%. Variant: Someone saw the road dry: a clash; doubt flows back onto the reasons; the journey loops, so it must settle. In the engine: 20.4 to 93.1%.

## Other decisions that stand

- Readings (jobs 2 to 4) follow an established rulebook and count as settled; their accuracy is an engineering problem. (owner, 2026-12-21)
- The cold reader's source is structured data (now `spec/project.json`); markdown files are generated views. (owner, 2026-12-21)
- A degree of faith is a range, such as "between 0.3 and 0.8" (decision card). Candidates A (single number) and B (in/out/undecided) drop to supporting roles. **Provisional placeholder:** precise theory choices are not yet decided. (owner, 2026-12-21)
- By that rule the working pick is X for reading, R for exact statements and Y for faith. It replaces Q, R and S. It came first out of 350 combinations scored on: things to invent, half-done jobs, number of pieces, how little it has been tried. The scores are judgements from reading. With 1 in 10 changed at random it still came first 57% of the time. The method and tables are in the project file `archive/research/joint-cover.py`. Open to the owner's override. **Provisional placeholder:** still open to change. (Claude, inferred, 2026-12-22)
- **Open again.** The engine must be able to work as an AI workflow on an AI subscription too. Read as: inside an AI app paid for by a monthly plan, as well as by paying per use. (owner, 2026-12-22) *The owner ruled a subscription out on 2026-12-27 for the neuron design, which was then set aside. Not yet said whether it is allowed again.*
- Trim to what was actually decided: machine parts cut to 5, with two tests kept apart; theory and software picks in their own list with Claude's assumptions beside them; trial Agda code removed; "no idea" is again the whole range 0 to 1; who accepts the AI's readings is undecided; the store also holds proven arguments. Entries above that speak of 13 or 14 parts use the old numbering. (owner, 2026-12-22)
- Replaced work is kept, not deleted, and explicitly marked as legacy. (owner, 2026-12-22)
- The scrollable map (from an everyday question down to the formal conclusion) is a future idea, kept in storage for now. (owner, 2026-12-22)
- What happens to the store when an observation contradicts it is an engineering detail, yet to be resolved. (owner, 2026-12-22)
- Job 7 is restored for dots: starting faith comes from a declared commitment, so a store item's faith must trace to one too, or be flagged. Claude had widened this to store items on 2026-12-21 (commit `5f22092`) without telling the owner, who had approved only the rule for line strengths. That rule stays. (owner, 2026-12-22)
- Three corrections around the jobs, with no other job wording changed: several reasons can share one line; the clash check (job 9) comes after faith has travelled (job 8), as in the job list; "same meaning" (job 3) also compares the text with the store. (owner, 2026-12-22)
- Reasons that the reading step adds are marked as added. Institution theory stays out of the current picks. The faith pick stays, recorded as a close call. (owner, 2026-12-22)
- The wet-road argument is the sample to run, and parts will be appended to it later. (owner, 2026-12-25)
- Claude's subagents may be used as the reader. (owner, 2026-12-25)
- Pass mark for milestone 4: 9 in 10 remarks right, on an argument the owner writes, with the owner saying which way each remark should move the answer. (owner, 2026-12-26) *The owner later told Claude to write the argument (2026-12-26).*
- The nuances used in the test must be distinct, and "fundamentally representative of different types of nuancing circumstance". (owner, 2026-12-26)
- 16 types of remark, put together from published lists (Dancy, ASPIC+, and others named in `tests/nuances/README.md`). A remark that the point holds only in part is a ground against it that counts only in part. (Claude, inferred, 2026-12-26)
- Claude writes the test argument too ("make it yourself"), and never gives the owner homework: the owner gives instructions, and says so when they want to supply material. (owner, 2026-12-26)
- dd (decision diagrams) replaces Ganak and the plain count for faith, after the first pass test got no answer beyond 22 uncertain items. It gives the same answers, has no such fixed limit, and needs no separate way for Windows. (Claude, inferred, 2026-12-26)

23 more stand and are already said above or in [README.md](README.md), and 23 are finished or were replaced. All of them are in `spec/project.json`, with what replaced them where something did.

## Declared gaps

- Precise theory choices for every slot: only provisional placeholders so far (owner, 2026-12-21).
- Candidates A to P are from general knowledge, not a literature survey.
- Engineering detail, unresolved: what happens to the store when an observation contradicts it (owner, 2026-12-22). The engine leaves the store as it is and weighs both sides.
- Future idea in storage, not to be planned now: the endlessly scrollable map from an everyday question to the formal conclusion (owner, 2026-12-22).
- The accuracy bench covers 18 short texts with answers written by Claude. Long texts, the owner's own AI app, and a check of the answers by someone else are missing.
- Nuances: nothing can be half true, the engine has no clock, and when a ground against the point meets the reasons for it, facts that nobody disputed lose faith too. Seven arguments that grew have been tried, all written by Claude, and only the direction of each change was checked. Some sizes are plainly too small: with one reader, "the school is no longer free to set its hours" took off 0.1 points.
