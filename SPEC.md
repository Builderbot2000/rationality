# Spec

Claude's detailed record. The owner reads [DECLARATION.md](DECLARATION.md) instead.
*Generated from `spec/engine.json` (sha256 `503c4dba4ee1bdda1516498a48ea5e4528f0091d5bd2b5e3637425911e18d44a`), as of 2026-12-26. Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*

## Briefing

Milestone 4: The built engine passes performance criteria in how it follows nuances that are added to an argument one at a time: the verdict changes shape as it should. (The owner calls this the second milestone, counted from the built engine.) Status: passed on 2026-12-26 at the second try, with all 16 types of remark: two fresh readers each got 16 of 16. The first try failed, with 12 and 15 of 16, and led to two mends (`tests/nuances/README.md`).

- **READ FIRST, scope (owner, 2026-12-25):** build the whole engine with the current picks and see how it comes out. This replaces the scope of 2026-12-22, which was to choose covers and not build. The 10 jobs stay fixed: do not reword or reorder them to suit a pick.
- **READ SECOND, what the engine is (owner, 2026-12-20 and 2026-12-22):** a machine that runs by fixed rules, operated by the user and an AI together. AI is a flexible joint for the parts that fixed rules cannot do (machine part 2). It never runs or replaces the engine. That joint must work with an AI subscription too.
- **Direction (owner, 2026-12-21):** list every job the engine must do, fill each job with an established theory, and list the machine parts those theories need. No grand theory of our own.
- **Method:** jobs come from walking tiny examples by hand, in the owner's or everyday words. Theory words are flagged. Choosing happens only with the whole table in view.
- **Fill-in method (owner, 2026-12-22):** unopinionated, opinions declared, atomic, with type theory as the outer namespace that the other theories are defined inside.
- **Choose all jobs at once (owner, 2026-12-22):** each choice changes which theories still fit the other jobs, so never fix one job and move on. When two full covers compete, the one with the least for us to invent wins.
- **Milestone 2 closed (owner, 2026-12-22):** all 10 jobs written, candidate theories matched to them, machine parts listed. The parts were cut from 14 to 5 later the same day, because most were the same part listed again. Milestone 3, the built engine in `engine/`, was merged on the owner's word on 2026-12-25; its README lists the choices made while building.
- **Single source:** `spec/engine.json` holds everything below; `tools/spec/build.py` generates this file and DECLARATION.md, and `--check` tells whether they are current.
- **Next:** the owner picks the next milestone. Test arguments and other material are for Claude to make: never ask the owner for them (owner, 2026-12-26). Known to be missing: long texts, a reading done by the owner's own AI app, sizes (only the direction of a change is checked), and time.

## Index

| Store or service | Holds | How to reach |
|---|---|---|
| `spec/engine.json` | The single structured source for the declaration and this spec | repo; rebuild with `python3 tools/spec/build.py`, verify with `--check` |
| `engine/` | The built engine. `engine/README.md` says how to start it, which file does which job, the choices made while building, and its limits | repo; `python -m engine --help`; tests with `python -m pytest tests/engine` |
| `tests/readings/` | The accuracy bench: texts with their right answers, the readings made so far, and the results | repo; `python tests/readings/score.py tests/readings/recorded/*.json` |
| `tests/nuances/` | Arguments that grow one remark at a time, with the expected change of the answer after each, the runs made so far, and the results | repo; `python tests/nuances/score.py` |
| `examples/` | Worked arguments as files of operations: the wet road, the same argument reversed, and a piece of the owner's sample chain | `python -m engine load examples/wet-road.json` |
| Trial Agda code (not in the repo's current files) | A fit test of an earlier set of theories, since replaced; removed on 2026-12-22 | commit `f6e1fb0`, folder `core/`; project files `research/core-trial/` and `research/agda-fit-test.agda` |
| GitHub `Builderbot2000/rationality`, `main` | The current design, the Thesis, the sample chain and `legacy/` | `git` / `gh api` |
| PRs 6 and 7 (merged into `main`) | How this spec, the declaration and `spec/engine.json` came about | https://github.com/Builderbot2000/rationality/pull/6 and https://github.com/Builderbot2000/rationality/pull/7 |
| Project thread "Map the logic engine's slots to existing theories" | The walks and the owner's answers that this spec records | claude.ai project "Rationality" |
| **Legacy** (not in the current design; do not build on it) | `legacy/`: the pair contract, the first logchain format, its tools and its skill. Also the Claude Docs and project files marked LEGACY | repo, start at `legacy/README.md` |
| Education engine research (future feature, far off) | Cognitive science findings for a later education engine | https://claude.ai/artifact/7TkToQ2EDpnjfnAy4RBCJF |
| Agda | Checks `engine/rules/` and `legacy/contract/`, and recounts small maps | installed per session |
| Translation check | `tools/check-translations.sh`; must pass before commits that touch `.agda` | repo |
| CI | **Declared gap:** none | — |
| Production | Out of scope | — |

## Diagram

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

## Slots

Each job is a slot with a fixed input and output. A filler may be swapped as long as it meets them.

| Job | Takes in | Gives out | Candidates |
|---|---|---|---|
| 1 Take in | Text or a file | Plain text | F |
| 2 Point and reasons | Plain text | Statements, each marked as a point or a reason, and which reasons back which point | G, H, I, J, Q, X, Z |
| 3 Same meaning | Statements, both from the text and from the store | Groups of statements that mean the same thing | K, L, O, R, Z |
| 4 Exact forms + rewrite log | Statements and groups | One exact form per group, plus the rewrite log | L, M, N, O, E, R, Z |
| 5 Draw the map | Exact forms and the reason links | Dots and lines; a line *forces* only when the checker (machine part 5) proves it, otherwise it *lifts* | A, B, E, P, R, S, Y, X, AA |
| 6 Add relevant store items | The map and the store | The map plus relevant store items as dots, with their faith, and *rival* and *clash* lines | A, B, C, P, S, T, U, Y, AA |
| 7 Starting faith from commitments | The map, the store and the commitment register | A starting faith on each dot, traced to a declared commitment, and a strength on each *lifts* line; or a flag where there is none | A, C, P, S, Y, AA |
| 8 Faith travels until settled | The map with starting faiths | A settled faith on each dot, the same in any walking order; or "does not settle" / "several answers" | A, B, D, P, S, Y, AA |
| 9 Indisputable clash? | The map after faith has travelled | Stop, and the two clashing items | A, B, D, P, S, Y, AA |
| 10 Degree of faith + journey | The settled map | Degree of faith in the point, and the journey: what raised it, what lowered it, which commitments it rests on | B, D, S, V, W, Y |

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

## Matching table

A to P: round 1, 2026-12-21, from general knowledge. Q to W: added 2026-12-22 from published sources. X to Z: added 2026-12-22 from published sources when all jobs were chosen together. X, R and Y are the working pick since 2026-12-22, still provisional. AA: scored in the joint choice of 2026-12-22, listed here after the re-examination the same day. Theory names are theory words, flagged. "Assumes" is the baggage a candidate brings.

| Id | Candidate | Covers | Assumes | Needs from outside |
|---|---|---|---|---|
| A | Probability networks (Bayesian networks) | 5 lifts and rivals ("explaining away"), 6, 7, 8 (exact inference is order-independent; the fast loopy method may not settle), 9 partly | Faith is one number from 0 to 1; every dot needs a starting number | A strength for every line |
| B | Argument maps with attacks (structured argumentation) | 5 (strict and defeasible rules, attacks), 8 (grounded reading: always exactly one answer; other readings may give several, fitting 8b), 9, 10 | Answers are in, out or undecided; graded versions less settled | A rule for who wins a clash |
| C | Belief functions (Dempster–Shafer) | 6, 7 (can state "no starting faith") | One fixed combination rule, known to misbehave under strong clash | Mass assignments for evidence |
| D | Reason-tracking systems (truth maintenance) | 9 (names the clashing items), 10 | Beliefs are yes or no | A partner theory for degrees |
| E | Institution theory (adopted earlier) | 4 (what an exact form is), the *forces* line of 5 | Nothing about degrees | — |
| F | Plain text intake (engineering only) | 1 | Input arrives as text | File and format readers |
| G | Toulmin's argument layout | 2 (claim, grounds, warrant; "qualifier" is a degree of faith, "rebuttal" a clash) | Every argument has the same few parts | Someone to label the parts |
| H | Rhetorical Structure Theory | 2 (which sentence supports which) | A text is a tree of relations | Labelled examples or a labeller |
| I | Argumentation schemes (Walton) | 2, and feeds 6: each pattern's standard questions point to rivals | A fixed catalogue of patterns | The catalogue |
| J | Argument mining (language processing) | 2 by machine | Statistical, can be wrong | Trained models, training data |
| K | Coreference and paraphrase detection (language processing) | 3 | Sameness is a judgment and can be wrong | Trained models |
| L | Discourse Representation Theory | 3 ("it" across sentences) and 4 | Meaning is built up sentence by sentence into one box of facts | A grammar for the language |
| M | Montague-style semantics | 4 (grammar rules map words to exact forms) | Meaning is built from parts and grammar; covers fragments of a language | A full grammar and lexicon |
| N | Controlled natural language (e.g. Attempto Controlled English) | 4 exactly, by restricting what the writer may say | The writer accepts a restricted English | The rule set, a parser |
| O | Translation into logic with language models | 3 and 4 broadly | Can be wrong without saying so | A model and a checker |
| P | Ranges of probabilities (imprecise probability; credal networks) | 5 lifts and rivals, 6, 7 ("no idea" is the whole range 0 to 1), 8 (the exact answer is a lower and upper bound, the same in any order), 9 | Faith is a range of probabilities; one rule for updating ranges | A range for every line, or the whole range where none is declared; exact answers are costly to compute on large maps |
| Q | Support/attack labels (argument structure annotation) | 2 (points, reasons, and which backs or opposes which) | Every sentence that matters is a point or a reason | A language model or a person to label; an accuracy bench |
| R | First-order logic | 3 (same meaning: each forces the other), 4 (exact forms), the *forces* and *clash* lines of 5 | In a given world a statement holds or it does not | A shared word list, an automatic prover |
| S | Weighted rules with ranges (probabilistic answer set programming, credal semantics) | 5 to 10; circles of reasons allowed | Rules are independent unless a rule joins them; nothing holds unless a rule reaches it | A range for every rule; a solver (current ones suit small maps) |
| T | Relevance tracing (the relevant ground program of probabilistic logic programming) | 6: walk the rules backwards from the point and from what was seen; whatever is not reached cannot change the answer (published theorem, for programs without circular "because not") | The links between items are already written as rules | S; items must share one word list |
| U | Search by meaning (premise retrieval) | 6, only to suggest store items whose link is not yet written | Statistical, can miss items without saying so | A trained model; an accuracy bench |
| V | Provenance (provenance semirings) | 10: one record of which items were used and how they combined; the journey is read off it | No standard treatment of "because not" | S; a printer for "because" trees |
| W | Support graphs for probability networks | 10: how strongly each item raised or lowered the point | Single numbers, yes/no statements, a map without circles | Extending to ranges (no published cover found) |
| X | Argument reconstruction (premise-and-conclusion analysis; theory of dialectical structures) | 2 (reasons, point, and the unspoken reasons), and the lines of 5: an argument *clashes* with another when its point contradicts one of the other's reasons | Every argument can be rewritten so that its reasons force its point (disputed among philosophers) | A language model to do the rewriting; I's patterns as templates, so that working back from an effect to a cause carries the reason "no other explanation is as good"; R to check that the reasons force the point |
| Y | Probabilistic argumentation (assumption-based reasoning; Haenni, Kohlas, Lehmann) | 5 to 10. R alone, ordinary probability (A) and ranges of probabilities (P) are special settings of it; it is also closely tied to C and D | Each uncertain item either holds or fails; finitely many uncertain items; items unrelated unless linked (a default); combinations that contradict what is known are thrown out; faith is the chance that what is held *proves* the point, not that it is true | Reasons that truly prove things (X or R); a range for each uncertain item, or none ("no idea"); a program for the counting (a projected weighted model counter such as Ganak) |
| Z | Type theory with records (enthymemes and topoi) | 2, 3 and 4 together | Meaning is a typed record of a situation | Y or another theory for faith; no software found |
| AA | Logical credal networks | 5 to 9: a range on any statement, and a range on "this, given that", which is a *lifts* line with its own strength; circles of reasons allowed | A statement is unrelated to those it is not linked to, given the ones it is directly linked to | R; a journey for job 10 (none published that we found); a faster method, since the exact one is limited to about 11 statements |

## Current picks

What currently fills the skeleton. Everything here is provisional, can be swapped, and is not part of the skeleton. Where a pick works differently from a job, the job is right.

### Theories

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

Where the picks work differently from the jobs:

- Jobs 3 and 4: R can only tell that two statements mean the same once both are in exact form, so job 3 leans on job 4.
- Jobs 5 and 7: in the pick only *forces* and *clash* are basic. A *lifts* line has no strength of its own; the doubt sits in one of its reasons.
- Job 8: nothing travels in Y. It counts combinations, which gives one answer in any order.
- Job 9: Y finds any group of items that cannot all hold, which may be more than two.

Open points:

- Faith theory: Y's first place is a close call. The ranking gave Y full marks on jobs 5 and 7, though it works differently from both. With half marks there, logical credal networks (AA) comes first. Y stays the pick because AA's exact method ran past 24 hours at 12 statements in its own paper. Script: project file `research/reexamination/check.py`.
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

### Software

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
- Z3 and Ganak came first with or without the assumptions above (script: project file `research/review-check.py`). Ganak was replaced by dd on 2026-12-26, once real maps showed what it could not do. The scores themselves are Claude's judgements from reading.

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

## Settled decisions

- Common sense can be in the store. (owner, 2026-12-21)
- The verdict is a degree of faith. (owner, 2026-12-21)
- The store can be uncertain. (owner, 2026-12-21)
- Starting faith traces back to declared commitments (the Thesis's "normative"). (owner, 2026-12-21)
- A clash is a rival to be weighed, unless both sides are held with indisputable faith. (owner, 2026-12-21)
- Forcing, lifting, rivals and clashes are one journey of faith on a map. (owner, 2026-12-21)
- The answer must not depend on the order the map is walked; sequential versus parallel is then only a speed choice. (owner, 2026-12-21)
- Readings (jobs 2 to 4) follow an established rulebook and count as settled; their accuracy is an engineering problem. (owner, 2026-12-21)
- Theories in the table may be swapped out; slots have fixed inputs and outputs. (owner, 2026-12-21)
- Milestone 2 named; the declaration rewritten. (owner, 2026-12-21)
- The cold reader's source is structured data (`spec/engine.json`); markdown files are generated views. (owner, 2026-12-21)
- A line the checker cannot prove is drawn as *lifts*, never *forces* (from the Thesis: nothing counts as established until shown). (owner, 2026-12-21)
- A *lifts* line's strength comes from a store item or a declared commitment, and is flagged otherwise (job 7's rule applied to lines). (owner, 2026-12-21)
- A degree of faith is a range, such as "between 0.3 and 0.8" (decision card). Candidates A (single number) and B (in/out/undecided) drop to supporting roles. **Provisional placeholder:** precise theory choices are not yet decided. (owner, 2026-12-21)
- Where no store item or commitment gives a starting faith or a line strength, it is the whole range 0 to 1, and the journey trace still flags it. (Claude, inferred, 2026-12-21)
- Ranges of probabilities (P) fill jobs 5 to 9 (decision card). Institution theory (E) keeps the *forces* line; plain text intake (F) fills job 1. **Provisional placeholder:** precise theory choices are not yet decided. (owner, 2026-12-21)
- Jobs 2 to 4 use established rulebooks applied by a language model, with accuracy measured on a bench (decision card). **Provisional placeholder:** precise theory choices are not yet decided. (owner, 2026-12-21)
- Job 2's rulebook is argumentation schemes (I), because their standard questions feed rivals into job 6. Jobs 3 and 4 use Discourse Representation Theory (L), which handles "it" across sentences and yields forms institution theory (E) can host. Open to the owner's override. **Provisional placeholder:** precise theory choices are not yet decided. (Claude, inferred, 2026-12-21)
- Job 10 pairs a reason tracker (D) with P: D records what rests on what, P supplies the ranges. Open to the owner's override. **Provisional placeholder:** precise theory choices are not yet decided. (Claude, inferred, 2026-12-21)
- Institution theory was adopted as the logic theory; MMT and Hets were not. (owner, earlier)
- All theory fill-ins are temporary placeholders; the precise choices are not decided yet. (owner, 2026-12-21)
- Milestone 2 closed; PR 6 merged. (owner, 2026-12-22)
- General method for the fill-in: stay as unopinionated as possible, declare any opinionated structure in public, and keep things as atomic as possible, so that no independent entities are just instances of one another. Type theory is the outer namespace and candidate theories are defined inside it. (owner, 2026-12-22)
- Under that method the map needs one building block, a rule with reasons, a point and a ground. Starting faith, *forces*, *lifts*, *rival*, *clash*, "no idea" and "indisputable" are all kinds of rule (trial code, since removed). Open to the owner's override. (Claude, inferred, 2026-12-22)
- Q, R and S, defined inside type theory (trial code, since removed), are the new working design, and its six declared opinions are accepted: two values, finite worlds, nothing from nothing, no "because not", independence, and learning by discarding worlds. They replace the earlier placeholders (I, L, P, D). **Provisional placeholder:** still open to change. (owner, 2026-12-22)
- Keep to scope: this work chooses covers for the skeleton and does not flesh it out. (owner, 2026-12-22)
- Where the six opinions come from. Borrowed with the covers: two values (R), nothing from nothing (S), independence (S), learning by discarding worlds (ordinary probability); finiteness is borrowed for S. Ours: finiteness for R, and no "because not" (S allows it; keeping it out is what lets T and V apply cleanly, but then job 8b can report only a wide range or "impossible", never several separate answers). (Claude, inferred, 2026-12-22)
- The jobs must be chosen together, as a set cover problem, because each choice changes what is available for the others. (owner, 2026-12-22)
- When two full covers compete, the least for us to invent counts first (decision card). (owner, 2026-12-22)
- By that rule the working pick is X for reading, R for exact statements and Y for faith. It replaces Q, R and S. It came first out of 350 combinations scored on: things to invent, half-done jobs, number of pieces, how little it has been tried. The scores are judgements from reading. With 1 in 10 changed at random it still came first 57% of the time. The method and tables are in the project file `research/joint-cover.py`. Open to the owner's override. **Provisional placeholder:** still open to change. (Claude, inferred, 2026-12-22)
- Assumptions of the working pick, all borrowed: the five listed under Y, the one under X, and R's true-or-false. Finiteness for R and no "because not", which were ours, are no longer needed. (Claude, inferred, 2026-12-22)
- Theory is settled enough to choose the engineering the same way, all parts at once, because the two go hand in hand. (owner, 2026-12-22)
- Software for the 13 machine parts, chosen together with the least for us to build first: seven tools, listed per part. All are open source and had a release in 2026. Ours to write: the reading instructions, the store's tables, and the small step that feeds the counter and handles ranges. In 300 random toy maps Ganak and Z3 each gave the same faith as Y's definition. Tables and script: project file `legacy/research/engineering-cover.py`. Open to the owner's override. **Provisional placeholder:** still open to change. Parts 2, 3, 8 and the store's add-on were re-chosen later the same day; see the last entry. (Claude, inferred, 2026-12-22)
- The engine must be able to work as an AI workflow on an AI subscription too. Read as: inside an AI app paid for by a monthly plan, as well as by paying per use. (owner, 2026-12-22)
- **Replaced, see the entries below.** Software re-chosen for subscriptions, with the engine as a folder of instructions that the AI app carries out. The owner rejected this: it put the AI in charge of the machine. It also left out Agda, which was never compared in either software round. (Claude, inferred, 2026-12-22)
- Set the boundary between what counts as interface and what is closed off to internal deterministic runs. (Recorded here on 2026-12-22 because this file did not carry it.) (owner, 2026-12-20)
- The engine is a machine that the user and an AI operate together. AI, by subscription or not, serves only the parts that cannot work by fixed rules. It is a flexible joint, never a replacement for the engine. (owner, 2026-12-22)
- Software chosen again under those rules, all parts at once: MCP for the joint, Agda for the rules, and MarkItDown, SQLite, Z3, Ganak, Hypothesis and promptfoo. AI does one of the 13 parts, part 2 (jobs 2 to 4), and only proposes. Agda returns because the owner's method defines the theories inside type theory. Ours to write: the reading instructions, the connection to the AI app, the store's tables, the theories' rules in Agda, and the step that feeds the counter. Of 30,720 combinations 1,728 cover every part within the rules. With 1 in 10 judgements changed at random Agda stayed in the best set 92% of the time. Script and output: project file `research/engineering-cover-3.py`. Open to the owner's override. **Provisional placeholder:** still open to change. (Claude, inferred, 2026-12-22)
- Fit test: the outer form in the trial code (since removed) takes Y unchanged, on statements without "all" and "some". Agda computed the wet-road example (70 to 90%, then no support after the street cleaner) and proved, for every such map, that the order of known facts never changes what is proved. Scratch file `research/agda-fit-test.agda`. (Claude, inferred, 2026-12-22)
- Add the controls that the user and the AI share as machine part 14. (owner, 2026-12-22)
- All 14 parts chosen again together. An MCP Apps panel fills part 14 and no other choice changed. It wins because it uses the connection that part 2 already needs, so only the page itself is ours to write. Next best: the same page served on its own, Datasette, a marimo notebook, or Argdown files, each with one more thing to write. Of 184,320 combinations 6,912 cover every part within the rules. With 1 in 10 judgements changed at random the panel stayed in the best set 85% of the time. Script and output: project file `research/engineering-cover-4.py`. Open to the owner's override. **Provisional placeholder:** still open to change. (Claude, inferred, 2026-12-22)
- The 10 jobs stay as agreed. Where a theory pick works differently from a job, the pick is at fault, not the job. (owner, 2026-12-22)
- Trim to what was actually decided: machine parts cut to 5, with two tests kept apart; theory and software picks in their own list with Claude's assumptions beside them; trial Agda code removed; "no idea" is again the whole range 0 to 1; who accepts the AI's readings is undecided; the store also holds proven arguments. Entries above that speak of 13 or 14 parts use the old numbering. (owner, 2026-12-22)
- The MCP Apps panel no longer fills the shared controls, because the user could not operate the machine without an AI app open. That pick is open again. (Claude, inferred, 2026-12-22)
- Three open points are engineering details outside the present scope: what fills the shared controls, who accepts the AI's readings, and whether evidence can narrow "no idea". They stay noted under Current picks and are not to be raised while choosing covers. (owner, 2026-12-22)
- Replaced work is kept, not deleted, and explicitly marked as legacy. (owner, 2026-12-22)
- The scrollable map (from an everyday question down to the formal conclusion) is a future idea, kept in storage for now. (owner, 2026-12-22)
- What happens to the store when an observation contradicts it is an engineering detail, yet to be resolved. (owner, 2026-12-22)
- The education engine is a future feature, far off. (owner, 2026-12-22)
- Job 7 is restored for dots: starting faith comes from a declared commitment, so a store item's faith must trace to one too, or be flagged. Claude had widened this to store items on 2026-12-21 (commit `5f22092`) without telling the owner, who had approved only the rule for line strengths. That rule stays. (owner, 2026-12-22)
- Three corrections around the jobs, with no other job wording changed: several reasons can share one line; the clash check (job 9) comes after faith has travelled (job 8), as in the job list; "same meaning" (job 3) also compares the text with the store. (owner, 2026-12-22)
- Reasons that the reading step adds are marked as added. Institution theory stays out of the current picks. The faith pick stays, recorded as a close call. (owner, 2026-12-22)
- The wet-road argument is the sample to run, and parts will be appended to it later. (owner, 2026-12-25)
- Stop simulating by hand: build the whole thing and see how it comes out. (owner, 2026-12-25)
- Choices needed to build it, each open to the owner's override: an item with no commitment behind it has no number and does not count; a commitment can back a whole kind of item; who said something is the item's source, not part of the statement; an argument kept in the store is proved again each time; a reading is recorded once it passes the fixed checks; the store does not change when an observation contradicts it. Reasons: `engine/README.md`. (Claude, inferred, 2026-12-25)
- Claude's subagents may be used as the reader. (owner, 2026-12-25)
- Found necessary by the subagents' readings, and open to the owner's override: what a writer grants against the point is recorded as speaking against it, and takes something from the point only if it proves the opposite; what a reading puts in no step counts for nothing; a better reading can replace an earlier one. (Claude, inferred, 2026-12-25)
- The built engine may be merged into `main` (PR 10). (owner, 2026-12-25)
- Second milestone: an engine that passes performance criteria in assessing nuances added to an argument step by step, starting with factors that make the argument more complex, to see if it still captures the change of shape in its verdict. (owner, 2026-12-25)
- Found necessary by the first arguments that grew, and open to the owner's override: an item can be spoken against as an item, so an exception sets back one reason and is no evidence for the opposite (part of the faith theory already picked, left out of the first build); how much a drawback weighs is for the user to declare; one source that says the same thing twice counts once. (Claude, inferred, 2026-12-25)
- Pass mark for milestone 4: 9 in 10 remarks right, on an argument the owner writes, with the owner saying which way each remark should move the answer. (owner, 2026-12-26)
- The nuances used in the test must be distinct, and "fundamentally representative of different types of nuancing circumstance". (owner, 2026-12-26)
- 16 types of remark, put together from published lists (Dancy, ASPIC+, and others named in `tests/nuances/README.md`). A remark that the point holds only in part is a ground against it that counts only in part. (Claude, inferred, 2026-12-26)
- Claude writes the test argument too ("make it yourself"), and never gives the owner homework: the owner gives instructions, and says so when they want to supply material. (owner, 2026-12-26)
- dd (decision diagrams) replaces Ganak and the plain count for faith, after the first pass test got no answer beyond 22 uncertain items. It gives the same answers, has no such fixed limit, and needs no separate way for Windows. (Claude, inferred, 2026-12-26)

## Declared gaps

- Precise theory choices for every slot: only provisional placeholders so far (owner, 2026-12-21).
- Candidates A to P are from general knowledge, not a literature survey.
- Engineering detail, unresolved: what happens to the store when an observation contradicts it (owner, 2026-12-22). The engine leaves the store as it is and weighs both sides.
- Future ideas in storage, not to be planned now: the endlessly scrollable map from an everyday question to the formal conclusion; the education engine (owner, 2026-12-22).
- The accuracy bench covers 18 short texts with answers written by Claude. Long texts, the owner's own AI app, and a check of the answers by someone else are missing.
- Nuances: nothing can be half true, the engine has no clock, and when a ground against the point meets the reasons for it, facts that nobody disputed lose faith too. Seven arguments that grew have been tried, all written by Claude, and only the direction of each change was checked. Some sizes are plainly too small: with one reader, "the school is no longer free to set its hours" took off 0.1 points.
