# Spec

Claude's detailed record. The owner reads [DECLARATION.md](DECLARATION.md) instead.
*Rewritten 2026-12-21 for the job-list direction. The previous spec (pair contract, logchain records, milestone 1) is in git history at commit `3326271`.*

## Briefing

*Rewritten 2026-12-21. Milestone 2 delivered, awaiting the owner's look.*

- **Direction (owner, 2026-12-21):** list every job the engine must do, fill each job with an established theory, and list the machine parts those theories need. No grand theory of our own.
- **Method:** jobs come from walking tiny examples by hand, in the owner's or everyday words. Theory words are flagged. Choosing happens only with the whole table in view.
- **Milestone 2 (job list, theory table, declared gaps):** all 10 jobs written, every job has round-1 candidates, 13 machine parts listed. It closes when the owner says they have looked at all of it.
- **Design rule (owner, 2026-12-21):** any theory in the table may be swapped out later. So each job is a slot with a fixed input and output (below), and a filler only has to meet that.
- **Next:** the choosing step, after milestone 2 closes.

## Index

| Store or service | Holds | How to reach |
|---|---|---|
| GitHub `Builderbot2000/rationality`, `main` | Thesis, README, earlier work | `git` / `gh api` |
| PR 6, branch `claude/project-thread-ihdacj` | This spec and the declaration for the job-list direction | https://github.com/Builderbot2000/rationality/pull/6 |
| Project thread "Map the logic engine's slots to existing theories" | The walks and the owner's answers that this spec records | claude.ai project "Rationality" |
| Earlier work (not in the current picture) | `contract/` (pair contract in Agda, reading copies), `logchains/` and `tools/logchain/` (logchain records), `.claude/skills/formalize-logchain/`, MVP spec and education-engine Claude Docs | repo and git history; Claude Docs links in commit `3326271`'s SPEC.md |
| Agda | Possible checker for exact forms (machine part 5); used by earlier work | installed per session |
| Translation check | `tools/check-translations.sh`; must pass before commits that touch `.agda` | repo |
| CI | — | **Declared gap:** none |
| Production | — | Out of scope |

## Diagram source

*As of 2026-12-21, derived from the job list below.* GitHub renders this block.

```mermaid
flowchart LR
  W[Words] --> J1[1 Take in]
  J1 --> J2[2 Point and reasons]
  J2 --> J3[3 Same meaning]
  J3 --> J4[4 Exact forms + rewrite log]
  J4 --> J5[5 Draw the map]
  ST[(Store: seen, common sense,<br/>commitments, each with faith)] --> J6[6 Add relevant store items]
  J5 --> J6
  J6 --> J7[7 Starting faith from commitments]
  ST --> J7
  J7 --> J9{9 Indisputable clash?}
  J9 -- yes --> R[Report both items]
  J9 -- no --> J8[8 Faith travels until settled<br/>order must not matter]
  J8 -- doesn't settle /<br/>several answers --> R2[Say so]
  J8 --> J10[10 Degree of faith + journey]
```

## Slots

Each job is a slot: a fixed input and output in everyday words, with the candidate fillers from the matching table. A filler may be swapped as long as it meets the slot's input and output.

| Job | Takes in | Gives out | Round-1 candidates |
|---|---|---|---|
| 1 Take the words in | Text or a file | Plain text | F |
| 2 Point and reasons | Plain text | Statements, each marked as a point or a reason, and which reasons back which point | G, H, I, J |
| 3 Same meaning | Statements | Groups of statements that mean the same thing | K, L, O |
| 4 Exact forms | Statements and groups | One exact form per group, plus the rewrite log | L, M, N, O; E defines the form |
| 5 Draw the map | Exact forms and the reason links | Dots and lines; each line *forces* (checked by machine part 5) or *lifts* | A, B, E |
| 6 Add store items | The map and the store | The map plus relevant store items as dots, with their faith, and *rival* and *clash* lines | A, B, C |
| 7 Starting faith | The map and the commitment register | A starting faith on each dot, or a flag where no commitment gives one | A, C |
| 8 Travel | The map with starting faiths | A settled faith on each dot, the same in any walking order; or "does not settle" / "several answers" | A, B, D |
| 9 Indisputable clash | The map | Stop, and the two clashing items | A (partly), B, D |
| 10 Verdict | The settled map | Degree of faith in the point, and the journey: what raised it, what lowered it, which commitments it rests on | B, D |

## Matching table (round 1, 2026-12-21, from general knowledge; no choice made)

Theory names are theory words, flagged. "Assumes" is the baggage a candidate brings.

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

## Machine parts (round 1, 2026-12-21)

Words side:
1. Text and file readers (job 1).
2. A program that applies the chosen rulebook for jobs 2 to 4: a parser (L, M, N) or a trained model (J, K, O).
3. An accuracy bench: hand-checked examples that measure how often the reading is right.
4. A rewrite log (job 4).
5. A checker for exact forms and *forces* lines (E; e.g. a proof checker).

Map and faith side:
6. A map store: dots, lines, line kinds (job 5).
7. The knowledge store: things seen, general knowledge, commitments, each with its faith (jobs 6, 7).
8. A finder that pulls relevant store items for a map (job 6).
9. A commitment register: each declared starting faith and who declared it; flags dots with none (job 7).
10. A travel solver for the chosen theory: exact inference (A), an argument-map solver (B) or a reason tracker (D) (job 8).
11. An order test: walks the map in different orders, checks the answers agree, reports when it does not settle (jobs 8, 8b).
12. A clash reporter for indisputable items (job 9).
13. A journey trace (job 10).

## Examples walked

1. "The road is wet. If it rained, the road is wet. So it rained." Store: a street cleaner went by; street cleaners make roads wet. The reasons only lift the point; the cleaner is a rival.
2. "If it rained, the road is wet. It rained. So the road is wet." Store: someone saw it rain. The reasons force the point. Variant: someone saw the road dry. That is a clash; doubt flows back onto the reasons; the journey loops, so it must settle.

## Settled decisions (owner, 2026-12-21)

- Common sense can be in the store.
- The verdict is a degree of faith.
- The store can be uncertain.
- Starting faith traces back to declared commitments (the Thesis's "normative").
- A clash is a rival to be weighed, unless both sides are held with indisputable faith.
- Forcing, lifting, rivals and clashes are one journey of faith on a map.
- The answer must not depend on the order the map is walked; sequential versus parallel is then only a speed choice.
- Readings (jobs 2 to 4) follow an established rulebook and count as settled; their accuracy is an engineering problem.
- Theories in the table may be swapped out; slots have fixed inputs and outputs.
- Milestone 2 named; the declaration rewritten. Institution theory was adopted earlier as the logic theory; MMT and Hets were not.

## Declared gaps

- A and B disagree about what faith is (a number, or in/out/undecided). Left for the choosing step.
- A needs a starting number on every dot; job 7 wants missing ones flagged. Left for the choosing step.
- Where line strengths come from (A needs a number on every line): not yet asked.
- Who decides whether a line *forces* or *lifts* when the checker cannot prove it either way: not yet walked.
- The matching table is from general knowledge, not a literature survey.
