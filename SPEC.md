# Spec

Claude's detailed record. The owner reads [DECLARATION.md](DECLARATION.md) instead.
*Generated from `spec/engine.json` (sha256 `769bb7df59652b511c80013c6f690250cf675c0e35e266d262f0f92a67312b4a`), as of 2026-12-22. Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*

## Briefing

Milestone 2: The full job list, plus a table of which existing theories cover which jobs, with gaps declared. Status: closed 2026-12-22: the owner looked at it and approved merging.

- **READ FIRST, scope (owner, 2026-12-22):** we are choosing covers for the skeleton, not fleshing it out. Do not extend `core/`; it is a fit test only.
- **Direction (owner, 2026-12-21):** list every job the engine must do, fill each job with an established theory, and list the machine parts those theories need. No grand theory of our own.
- **Method:** jobs come from walking tiny examples by hand, in the owner's or everyday words. Theory words are flagged. Choosing happens only with the whole table in view.
- **Fill-in method (owner, 2026-12-22):** unopinionated, opinions declared, atomic. `core/` is the first use of it: type theory outside, first-order logic and weighted rules inside.
- **Milestone 2 closed (owner, 2026-12-22):** all 10 jobs written; every job has a provisional placeholder filler (not a final choice); 13 machine parts listed. The next milestone is not set yet.
- **Single source:** `spec/engine.json` holds everything below; `tools/spec/build.py` generates this file and DECLARATION.md, and `--check` tells whether they are current.
- **Next:** set by the owner. Working design: Q, R and S inside type theory, provisional.

## Index

| Store or service | Holds | How to reach |
|---|---|---|
| `spec/engine.json` | The single structured source for the declaration and this spec | repo; rebuild with `python3 tools/spec/build.py`, verify with `--check` |
| `core/` | The three-layer core in Agda (`Core.agda`), the rain example as tests (`Rain.agda`), and reading copies | repo; check with `cd core && agda Rain.agda` |
| GitHub `Builderbot2000/rationality`, `main` | Thesis, README, earlier work | `git` / `gh api` |
| PR 6, branch `claude/project-thread-ihdacj` | This spec, the declaration and `spec/engine.json` for the job-list direction | https://github.com/Builderbot2000/rationality/pull/6 |
| Project thread "Map the logic engine's slots to existing theories" | The walks and the owner's answers that this spec records | claude.ai project "Rationality" |
| Earlier work (not in the current picture) | `contract/` (pair contract in Agda, reading copies), `logchains/` and `tools/logchain/` (logchain records), `.claude/skills/formalize-logchain/`, MVP spec and education-engine Claude Docs | repo; Claude Docs links in SPEC.md at commit `3326271` |
| Agda | Possible checker for exact forms (machine part 5); used by earlier work | installed per session |
| Translation check | `tools/check-translations.sh`; must pass before commits that touch `.agda` | repo |
| CI | **Declared gap:** none | — |
| Production | Out of scope | — |

## Diagram

```mermaid
flowchart LR
  W[Words]
  ST[(Store: seen, common sense,<br/>commitments, each with faith)]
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
  ST --> J6
  J6 --> J7
  ST --> J7
  J7 --> J9
  J9 -- yes --> R
  J9 -- no --> J8
  J8 -- doesn't settle /<br/>several answers --> R2
  J8 --> J10
```

## Slots

Each job is a slot with a fixed input and output. A filler may be swapped as long as it meets them.

| Job | Takes in | Gives out | Round-1 candidates | Placeholder (provisional) |
|---|---|---|---|---|
| 1 Take in | Text or a file | Plain text | F | F |
| 2 Point and reasons | Plain text | Statements, each marked as a point or a reason, and which reasons back which point | G, H, I, J, Q | Q, applied by a language model |
| 3 Same meaning | Statements | Groups of statements that mean the same thing | K, L, O, R | R (each statement forces the other), over one shared word list |
| 4 Exact forms + rewrite log | Statements and groups | One exact form per group, plus the rewrite log | L, M, N, O, E, R | R, written by a language model |
| 5 Draw the map | Exact forms and the reason links | Dots and lines; a line *forces* only when the checker (machine part 5) proves it, otherwise it *lifts* | A, B, E, P, R, S | R proves *forces* and *clash*; S for every other line |
| 6 Add relevant store items | The map and the store | The map plus relevant store items as dots, with their faith, and *rival* and *clash* lines | A, B, C, P, S, T, U | T over S's rules; U only suggests unlinked items |
| 7 Starting faith from commitments | The map, the store and the commitment register | A starting faith on each dot and a strength on each *lifts* line, or a flag where neither the store nor a commitment gives one | A, C, P, S | S |
| 8 Faith travels until settled | The map with starting faiths | A settled faith on each dot, the same in any walking order; or "does not settle" / "several answers" | A, B, D, P, S | S |
| 9 Indisputable clash? | The map | Stop, and the two clashing items | A, B, D, P, S | S |
| 10 Degree of faith + journey | The settled map | Degree of faith in the point, and the journey: what raised it, what lowered it, which commitments it rests on | B, D, S, V, W | V over S's rules, for the degree's sources; amounts raised or lowered: gap |

## Matching table

A to P: round 1, 2026-12-21, from general knowledge. Q to W: added 2026-12-22 from published sources; `core/` tries R and S inside type theory. Q, R and S are the working design since 2026-12-22, still provisional. Theory names are theory words, flagged. "Assumes" is the baggage a candidate brings.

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

## Machine parts

| # | Side | Part | Jobs |
|---|---|---|---|
| 1 | words | Text and file readers | 1 |
| 2 | words | A program that applies the chosen rulebook for jobs 2 to 4: a parser (L, M, N) or a trained model (J, K, O) | 2, 3, 4 |
| 3 | words | An accuracy bench: hand-checked examples that measure how often the reading is right | 2, 3, 4 |
| 4 | words | A rewrite log | 4 |
| 5 | words | A checker for exact forms and *forces* lines (E; e.g. a proof checker) | 4, 5 |
| 6 | map | A map store: dots, lines, line kinds | 5 |
| 7 | map | The knowledge store: things seen, general knowledge, commitments, each with its faith | 6, 7 |
| 8 | map | A finder that pulls relevant store items for a map | 6 |
| 9 | map | A commitment register: each declared starting faith and who declared it; flags dots with none | 7 |
| 10 | map | A travel solver for the chosen theory: exact inference (A), an argument-map solver (B) or a reason tracker (D) | 8 |
| 11 | map | An order test: walks the map in different orders, checks the answers agree, reports when it does not settle | 8 |
| 12 | map | A clash reporter for indisputable items | 9 |
| 13 | map | A journey trace | 10 |

## Examples walked

1. "The road is wet. If it rained, the road is wet. So it rained." Store: A street cleaner went by. Street cleaners make roads wet. The reasons only lift the point; the cleaner is a rival.
2. "If it rained, the road is wet. It rained. So the road is wet." Store: Someone saw it rain. The reasons force the point. Variant: Someone saw the road dry: a clash; doubt flows back onto the reasons; the journey loops, so it must settle.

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
- Under that method the map needs one building block, a rule with reasons, a point and a ground. Starting faith, *forces*, *lifts*, *rival*, *clash*, "no idea" and "indisputable" are all kinds of rule (`core/Core.agda`). Open to the owner's override. (Claude, inferred, 2026-12-22)
- Q, R and S, defined inside type theory (`core/`), are the new working design, and its six declared opinions are accepted: two values, finite worlds, nothing from nothing, no "because not", independence, and learning by discarding worlds. They replace the earlier placeholders (I, L, P, D). **Provisional placeholder:** still open to change. (owner, 2026-12-22)
- Keep to scope: this work chooses covers for the skeleton and does not flesh it out. (owner, 2026-12-22)
- Where the six opinions come from. Borrowed with the covers: two values (R), nothing from nothing (S), independence (S), learning by discarding worlds (ordinary probability); finiteness is borrowed for S. Ours: finiteness for R, and no "because not" (S allows it; keeping it out is what lets T and V apply cleanly, but then job 8b can report only a wide range or "impossible", never several separate answers). (Claude, inferred, 2026-12-22)

## Declared gaps

- Precise theory choices for every slot: only provisional placeholders so far (owner, 2026-12-21).
- Candidates A to P are from general knowledge, not a literature survey.
- "Ought" sentences: R treats "ought" as just another word.
- `core/` covers jobs 5, 7, 8 and 9, and the degree of faith in 10, on one toy map. It does not read words, find store items or print the journey, and nothing yet checks that every clash between statements was drawn as a rule.
- Job 10: no published cover found for how much each item raised or lowered a *range*. Fallback: remove the item and run again.
- Job 6: a store item whose link was never written, and which search misses, is left out silently.
