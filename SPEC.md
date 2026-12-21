# Spec

Claude's detailed record. The owner reads [DECLARATION.md](DECLARATION.md) instead.

## Briefing

*Rewritten 2026-12-21. Milestone 2 open.*

- **Direction changed (owner, 2026-12-21).** The goal is now to list every job the engine must do, match established theories to those jobs, and list what those theories need to run. Deriving atoms from a root argument, cutting slots top-down, and writing jobs in theories' vocabulary were each tried and dropped (they rebuild theories, lock in chunk sizes, or smuggle in assumptions). Jobs are found by walking tiny examples by hand. The 10 jobs are in [DECLARATION.md](DECLARATION.md).
- **Milestone 2:** the full job list plus the matching table below, with gaps declared. All 10 jobs have a first round of matching.
- Earlier work (pair contract, logchain records, milestone 1) stays in the repo and in git history. It is not part of the current picture unless the owner brings it back. Institution theory was adopted earlier as the logic theory; MMT and Hets were not adopted.

### Examples walked

1. "The road is wet. If it rained, the road is wet. So it rained." Store: a street cleaner went by; street cleaners make roads wet. (A rival explanation; the reasons only lift the point.)
2. "If it rained, the road is wet. It rained. So the road is wet." Store: someone saw it rain. (The reasons force the point.) Variant: someone saw the road dry. (A clash; doubt flows back onto the reasons; the journey loops, so it must settle.)

### Matching table, jobs 5 to 10 (round 1, 2026-12-21, from general knowledge; no choice made)

| Candidate (theory word, flagged) | Covers | Assumes | Needs from outside |
|---|---|---|---|
| A. Probability networks (Bayesian networks) | 5 lifts and rivals ("explaining away"), 6, 7, 8 (exact inference is order-independent; the fast loopy method may not settle), 9 partly | Faith is one number from 0 to 1; every dot needs a starting number | A strength for every line |
| B. Argument maps with attacks (structured argumentation) | 5 (strict and defeasible rules, attacks), 8 (grounded reading: always exactly one answer; other readings may give several, fitting 8b), 9, 10 | Answers are in, out or undecided; graded versions less settled | A rule for who wins a clash |
| C. Belief functions (Dempster–Shafer) | 6, 7 (can state "no starting faith") | One fixed combination rule, known to misbehave under strong clash | Mass assignments for evidence |
| D. Reason-tracking systems (truth maintenance) | 9 (names the clashing items), 10 | Beliefs are yes or no | A partner theory for degrees |
| E. Institution theory (adopted earlier) | 4 (what an exact form is), the *forces* line of 5 | Nothing about degrees | — |

### Matching table, jobs 1 to 4 (round 1, 2026-12-21, from general knowledge; no choice made)

| Candidate (theory word, flagged) | Covers | Assumes | Needs from outside |
|---|---|---|---|
| F. Plain text intake (engineering only) | 1 | Input arrives as text | File and format readers |
| G. Toulmin's argument layout | 2 (claim, grounds, warrant; its "qualifier" is a degree of faith, its "rebuttal" a clash) | Every argument has the same few parts | Someone to label the parts |
| H. Rhetorical Structure Theory | 2 (which sentence supports which) | A text is a tree of relations | Labelled examples or a labeller |
| I. Argumentation schemes (Walton) | 2, and feeds 5: each common pattern comes with standard questions that point to rivals | A fixed catalogue of patterns | The catalogue |
| J. Argument mining (a field of language processing) | 2 by machine | Statistical, can be wrong | Trained models, training data |
| K. Coreference and paraphrase detection (language processing) | 3 | Sameness is a judgment and can be wrong | Trained models |
| L. Discourse Representation Theory | 3 ("it" across sentences) and 4 | Meaning is built up sentence by sentence into one box of facts | A grammar for the language |
| M. Montague-style semantics | 4 (grammar rules map words to exact forms) | Meaning is built from the parts and grammar; covers fragments of a language | A full grammar and lexicon |
| N. Controlled natural language (e.g. Attempto Controlled English) | 4 exactly, by restricting what the writer may say | The writer accepts a restricted English | The rule set, a parser |
| O. Machine translation into logic with language models | 3 and 4 broadly | Can be wrong without saying so | A model and a checker |
| E. Institution theory (adopted earlier) | Defines what the exact form in 4 is | — | — |

### Machine parts (engineering), round 1, 2026-12-21

Words side:
1. Text and file readers (job 1).
2. A program that applies the chosen rulebook for jobs 2 to 4: a parser (L, M, N) or a trained model (J, K, O).
3. An accuracy bench: hand-checked examples that measure how often the reading is right. Owner, 2026-12-21: readings follow an established rulebook and count as settled; their accuracy is an engineering problem, not faith on the map.
4. A rewrite log: which words became which exact form (job 4).
5. A checker for exact forms and *forces* lines (institution theory; e.g. a proof checker).

Map and faith side:
6. A map store: dots, lines and line kinds (job 5).
7. The knowledge store: things seen, general knowledge and commitments, each with its faith (jobs 6, 7).
8. A finder that pulls the items relevant to a new map out of the store (job 6).
9. A commitment register: each declared starting faith and who declared it; flags dots with none (job 7).
10. A travel solver for the chosen theory: exact inference (A), an argument-map solver (B) or a reason tracker (D) (job 8).
11. An order test: walks the map in different orders and checks the answers agree; reports when it doesn't settle (jobs 8, 8b).
12. A clash reporter for indisputable items (job 9).
13. A journey trace: what raised and lowered faith, and which commitments it rests on (job 10).

### Declared gaps

- A and B disagree about what faith is (a number, or in/out/undecided). Left for the choosing step.
- A needs a starting number on every dot; job 7 wants missing ones flagged. Left for the choosing step.
- Where line strengths come from (candidate A needs a number on every line): not yet asked.

## Index

| Store or service | Holds | How to reach |
|---|---|---|
| GitHub `Builderbot2000/rationality`, `main` | Thesis, README | `git` / `gh api` |
| PR 1, branch `claude/project-thread-9s7zbj` | `contract/Contract.agda`, `Trivial.agda`, reading copies, `CLAUDE.md`, `tools/check-translations.sh` | https://github.com/Builderbot2000/rationality/pull/1 |
| PR 2, branch `claude/project-thread-ipy9z5` | `tests/samples/holonic-practical-reasoning-chain.md` (92 points) | https://github.com/Builderbot2000/rationality/pull/2 |
| Claude Doc: MVP spec | S1–S20, shared schema, report layout, 4 open decisions | https://claude.ai/artifact/8fq8wkQtfRyQNeqdkuCcXM |
| Claude Doc: education engine | Cognitive-science findings; primitives (node, derivation, chunk, learner state; exercise "Derive") | https://claude.ai/artifact/7TkToQ2EDpnjfnAy4RBCJF |
| Project files (claude.ai project) | Copies of `Contract.agda`/`.md`; the uploaded chain | `/mnt/project-files/` |
| Precedents survey | Carnap, Popper/Bartley, Dingler, Myrdal, ATMS, little theories | Project thread "Find precedents for Thesis of Fundamental Reason" (chat only; not yet consolidated) |
| Agda | Checker. Tested on 2.6.3 only | installed per session |
| Logchain records | `logchains/<id>/record.json`, the single store (S1 generated; nodes and derivations hand-edited); `review.md` generated; format in `logchains/README.md` | this branch, `claude/project-thread-ebrrpt` (PR 3) |
| Stage A skill | The formalize-logchain procedure | `.claude/skills/formalize-logchain/SKILL.md` |
| Logchain tools | `tools/logchain/ingest.py`, `render.py`, `check.py`, `review.py` (Python 3, standard library only) | run from `tools/logchain/` |
| CI | — | **Declared gap:** none yet (spec S20) |
| Record store (nanopublication-format files) | — | **Declared gap:** not built (spec S18) |
| Production | — | Out of scope |

## Diagram source

GitHub renders this block. *As of 2026-12-20, from the MVP spec doc rev 12 and Contract.agda sha256 `1dad76fd…`.*

```mermaid
flowchart LR
  T[Thesis posits] --> BF[Base framework]
  SRC[Source prose] --> N[Nodes]
  N --> D[Derivations]
  D --> R{Owner review}
  R --> FS[Strict steps<br/>formal claim + ground]
  R --> NS[Other steps<br/>labelled needs extension]
  BF --> FS
  C[Pair contract] --> A[Adapter: minimal logic]
  A --> CHK[Agda checker]
  FS --> CHK
  CHK --> FL[Formal layer:<br/>established / refuted / open]
  NS --> FL
  FL --> AS[Assessment report]
  FL --> MAP[Static map]
  FL -. read only .-> LL[Learner layer]
```

## Settled decisions

- Verdict is a degree of faith; the store can be uncertain and holds common sense; starting faith traces back to declared commitments; clash is weighed like a rival unless both sides are indisputable; forcing, lifting, rivals and clashes are one journey on a map; the answer must not depend on walking order (owner, 2026-12-21).
- Readings (jobs 2 to 4) follow an established rulebook and count as settled; how accurate they are is an engineering problem (owner, 2026-12-21).
- Milestone 2 named and the declaration rewritten for the new direction (owner, 2026-12-21).

- The product is the formalize-and-evaluate process; the sample chain is a test case (2026-12-20).
- Stage A is recorded as a skill, `formalize-logchain`, proposed to the owner 2026-12-20 (saved in the repo at `.claude/skills/formalize-logchain/SKILL.md`). Next milestone: the evaluation engine (stage C and beyond), after the skill.

- S5 review of the reconstruction delegated to Claude's judgment; the owner prefers not to read long review pages (2026-12-20). Future reviews should be short summaries of what changed or what is doubtful.

- First milestone: the sample logchain stored in our data format, checked for full retention (2026-12-20).
- "Logchain" names a chain of numbered reasoning points (2026-12-20).

- Reasoning engine and education engine are one system: one graph, separate state layers (2026-12-18).
- Every `.agda` file has a reading copy kept in step by hash (2026-12-18, rule in `CLAUDE.md` on PR 1).
- Soundness (contract clause 9) is cited, not proved (2026-12-18).
- Interim pair: intuitionistic dependent type theory with a topos model (Thesis, 2026-12-17).

## Open

- Whether the terminology table should become claims.

- MVP decisions: slice first (rec. Part VI, points 53–65); first adapter logic (rec. intuitionistic first-order); depth of owner review (rec. part by part); extension E2 inside or after MVP (rec. after).
- Contract extensions E1–E3 (degrees of support, defeasible grounds, obligation) not formalized.
- Contract untested on Agda 2.8.
- Precedents survey not folded into the Thesis's Terms column.
- Whether Thesis needs to answer Bartley's fideism objection.
