# Spec

Claude's detailed record. The owner reads [DECLARATION.md](DECLARATION.md) instead.
*Generated from `spec/engine.json` (sha256 `5c34bbcc1b86fcefec7d73877647c27d9b21bf5fc1b336749b0671ab39f23d0d`), as of 2026-12-22. Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*

## Briefing

Milestone 2: The full job list, plus a table of which existing theories cover which jobs, with gaps declared. Status: closed 2026-12-22: the owner looked at it and approved merging.

- **READ FIRST, scope (owner, 2026-12-22):** we are choosing covers for the skeleton, not fleshing it out. Do not extend `core/`; it is a fit test only.
- **READ SECOND, what the engine is (owner, 2026-12-20 and 2026-12-22):** a machine that runs by fixed rules, operated by the user and an AI together. AI is a flexible joint for the parts that fixed rules cannot do (machine part 2). It proposes; it never runs or replaces the engine. That joint must work with an AI subscription too.
- **Direction (owner, 2026-12-21):** list every job the engine must do, fill each job with an established theory, and list the machine parts those theories need. No grand theory of our own.
- **Method:** jobs come from walking tiny examples by hand, in the owner's or everyday words. Theory words are flagged. Choosing happens only with the whole table in view.
- **Fill-in method (owner, 2026-12-22):** unopinionated, opinions declared, atomic, with type theory as the outer namespace that the other theories are defined inside. `core/` tried it on an earlier set (first-order logic and weighted rules) that has since been replaced.
- **Choose all jobs at once (owner, 2026-12-22):** each choice changes which theories still fit the other jobs, so never fix one job and move on. When two full covers compete, the one with the least for us to invent wins.
- **Milestone 2 closed (owner, 2026-12-22):** all 10 jobs written; every job has a provisional placeholder filler (not a final choice); 13 machine parts listed. Part 14, the shared controls, was added later the same day. The next milestone is not set yet.
- **Single source:** `spec/engine.json` holds everything below; `tools/spec/build.py` generates this file and DECLARATION.md, and `--check` tells whether they are current.
- **Next:** set by the owner. Working pick: X, R and Y, defined inside type theory (Agda), with the software listed under Machine parts, all provisional.

## Index

| Store or service | Holds | How to reach |
|---|---|---|
| `spec/engine.json` | The single structured source for the declaration and this spec | repo; rebuild with `python3 tools/spec/build.py`, verify with `--check` |
| `core/` | The three-layer core in Agda (`Core.agda`), the rain example as tests (`Rain.agda`), and reading copies | repo; check with `cd core && agda Rain.agda` |
| GitHub `Builderbot2000/rationality`, `main` | Thesis, README, earlier work | `git` / `gh api` |
| PR 6, branch `claude/project-thread-ihdacj` | This spec, the declaration and `spec/engine.json` for the job-list direction | https://github.com/Builderbot2000/rationality/pull/6 |
| Project thread "Map the logic engine's slots to existing theories" | The walks and the owner's answers that this spec records | claude.ai project "Rationality" |
| Earlier work (not in the current picture) | `contract/` (pair contract in Agda, reading copies), `logchains/` and `tools/logchain/` (logchain records), `.claude/skills/formalize-logchain/`, MVP spec and education-engine Claude Docs | repo; Claude Docs links in SPEC.md at commit `3326271` |
| Agda | Holds the rules: every theory is defined and every assumption declared in it (machine parts 5 and 11) | installed per session |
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
| 2 Point and reasons | Plain text | Statements, each marked as a point or a reason, and which reasons back which point | G, H, I, J, Q, X, Z | X with I's patterns as its templates, carried out by a language model |
| 3 Same meaning | Statements | Groups of statements that mean the same thing | K, L, O, R, Z | R (each statement forces the other), over one shared word list |
| 4 Exact forms + rewrite log | Statements and groups | One exact form per group, plus the rewrite log | L, M, N, O, E, R, Z | R, written by a language model |
| 5 Draw the map | Exact forms and the reason links | Dots and lines; a line *forces* only when the checker (machine part 5) proves it, otherwise it *lifts* | A, B, E, P, R, S, Y, X | X gives the lines, R proves each *forces* and *clash*; *lifts* is *forces* with a doubtful reason in it, *rival* is a clash with an unspoken reason |
| 6 Add relevant store items | The map and the store | The map plus relevant store items as dots, with their faith, and *rival* and *clash* lines | A, B, C, P, S, T, U, Y | Y: only items that take part in a proof count; U only suggests unlinked items |
| 7 Starting faith from commitments | The map, the store and the commitment register | A starting faith on each dot and a strength on each *lifts* line, or a flag where neither the store nor a commitment gives one | A, C, P, S, Y | Y |
| 8 Faith travels until settled | The map with starting faiths | A settled faith on each dot, the same in any walking order; or "does not settle" / "several answers" | A, B, D, P, S, Y | Y |
| 9 Indisputable clash? | The map | Stop, and the two clashing items | A, B, D, P, S, Y | Y |
| 10 Degree of faith + journey | The settled map | Degree of faith in the point, and the journey: what raised it, what lowered it, which commitments it rests on | B, D, S, V, W, Y | Y: the smallest sets of items that prove or disprove the point; amounts raised or lowered: gap |

## Matching table

A to P: round 1, 2026-12-21, from general knowledge. Q to W: added 2026-12-22 from published sources; `core/` tries R and S inside type theory. X to Z: added 2026-12-22 from published sources when all jobs were chosen together. X, R and Y are the working pick since 2026-12-22, still provisional. Theory names are theory words, flagged. "Assumes" is the baggage a candidate brings.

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

## Machine parts

| # | Side | Part | Jobs | Software (provisional) |
|---|---|---|---|---|
| 1 | words | Text and file readers | 1 | MarkItDown (Docling if layouts get complex) |
| 2 | words | A program that applies the chosen rulebook for jobs 2 to 4: a parser (L, M, N) or a trained model (J, K, O; X in the working pick) | 2, 3, 4 | The user's own AI app, connected to the engine through MCP (an open standard for plugging tools into AI apps). It only proposes; the user can also enter everything by hand |
| 3 | words | An accuracy bench: hand-checked examples that measure how often the reading is right | 2, 3, 4 | promptfoo, scored by fixed rules |
| 4 | words | A rewrite log | 4 | SQLite |
| 5 | words | A checker for exact forms and *forces* lines (E; e.g. a proof checker) | 4, 5 | Agda holds the rules; Z3 applies them quickly and is compared with Agda on small maps |
| 6 | map | A map store: dots, lines, line kinds | 5 | SQLite |
| 7 | map | The knowledge store: things seen, general knowledge, commitments, each with its faith | 6, 7 | SQLite |
| 8 | map | A finder that pulls relevant store items for a map | 6 | SQLite's built-in word search |
| 9 | map | A commitment register: each declared starting faith and who declared it; flags dots with none | 7 | SQLite |
| 10 | map | A travel solver for the chosen theory: a counting program (Y), exact inference (A), an argument-map solver (B) or a reason tracker (D) | 8 | Ganak, following the definition written in Agda (PySDD when run straight on Windows) |
| 11 | map | An order test: walks the map in different orders, checks the answers agree, reports when it does not settle | 8 | Agda for a proof about the theory (partly tried, see gaps); Hypothesis to test the running program |
| 12 | map | A clash reporter for indisputable items | 9 | Z3 |
| 13 | map | A journey trace | 10 | Z3 |
| 14 | both | The controls that the user and the AI share: both see the map and change it through the same fixed operations | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | An MCP Apps panel (a page the engine shows inside the AI app) |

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
- The jobs must be chosen together, as a set cover problem, because each choice changes what is available for the others. (owner, 2026-12-22)
- When two full covers compete, the least for us to invent counts first (decision card). (owner, 2026-12-22)
- By that rule the working pick is X for reading, R for exact statements and Y for faith. It replaces Q, R and S. It came first out of 350 combinations scored on: things to invent, half-done jobs, number of pieces, how little it has been tried. The scores are judgements from reading. With 1 in 10 changed at random it still came first 57% of the time. The method and tables are in the project file `research/joint-cover.py`. Open to the owner's override. **Provisional placeholder:** still open to change. (Claude, inferred, 2026-12-22)
- Assumptions of the working pick, all borrowed: the five listed under Y, the one under X, and R's true-or-false. "No idea" is an item with no number, which can learn from evidence; the owner's earlier reading, any number from 0 to 1, stays available item by item but never learns. Finiteness for R and no "because not", which were ours, are no longer needed. (Claude, inferred, 2026-12-22)
- Theory is settled enough to choose the engineering the same way, all parts at once, because the two go hand in hand. (owner, 2026-12-22)
- Software for the 13 machine parts, chosen together with the least for us to build first: seven tools, listed per part. All are open source and had a release in 2026. Ours to write: the reading instructions, the store's tables, and the small step that feeds the counter and handles ranges. In 300 random toy maps Ganak and Z3 each gave the same faith as Y's definition. Tables and script: project file `research/engineering-cover.py`. Open to the owner's override. **Provisional placeholder:** still open to change. Parts 2, 3, 8 and the store's add-on were re-chosen later the same day; see the last entry. (Claude, inferred, 2026-12-22)
- The engine must be able to work as an AI workflow on an AI subscription too. Read as: inside an AI app paid for by a monthly plan, as well as by paying per use. (owner, 2026-12-22)
- **Replaced, see the entries below.** Software re-chosen for subscriptions, with the engine as a folder of instructions that the AI app carries out. The owner rejected this: it put the AI in charge of the machine. It also left out Agda, which was never compared in either software round. (Claude, inferred, 2026-12-22)
- Set the boundary between what counts as interface and what is closed off to internal deterministic runs. (Recorded here on 2026-12-22 because this file did not carry it.) (owner, 2026-12-20)
- The engine is a machine that the user and an AI operate together. AI, by subscription or not, serves only the parts that cannot work by fixed rules. It is a flexible joint, never a replacement for the engine. (owner, 2026-12-22)
- Software chosen again under those rules, all parts at once: MCP for the joint, Agda for the rules, and MarkItDown, SQLite, Z3, Ganak, Hypothesis and promptfoo. AI does one of the 13 parts, part 2 (jobs 2 to 4), and only proposes. Agda returns because the owner's method defines the theories inside type theory. Ours to write: the reading instructions, the connection to the AI app, the store's tables, the theories' rules in Agda, and the step that feeds the counter. Of 30,720 combinations 1,728 cover every part within the rules. With 1 in 10 judgements changed at random Agda stayed in the best set 92% of the time. Script and output: project file `research/engineering-cover-3.py`. Open to the owner's override. **Provisional placeholder:** still open to change. (Claude, inferred, 2026-12-22)
- Fit test: the outer form in `core/Core.agda` takes Y unchanged, on statements without "all" and "some". Agda computed the wet-road example (70 to 90%, then no support after the street cleaner) and proved, for every such map, that the order of known facts never changes what is proved. Scratch file `research/agda-fit-test.agda`; `core/` itself was not touched. (Claude, inferred, 2026-12-22)
- Add the controls that the user and the AI share as machine part 14. (owner, 2026-12-22)
- All 14 parts chosen again together. An MCP Apps panel fills part 14 and no other choice changed. It wins because it uses the connection that part 2 already needs, so only the page itself is ours to write. Next best: the same page served on its own, Datasette, a marimo notebook, or Argdown files, each with one more thing to write. Of 184,320 combinations 6,912 cover every part within the rules. With 1 in 10 judgements changed at random the panel stayed in the best set 85% of the time. Script and output: project file `research/engineering-cover-4.py`. Open to the owner's override. **Provisional placeholder:** still open to change. (Claude, inferred, 2026-12-22)

## Declared gaps

- Precise theory choices for every slot: only provisional placeholders so far (owner, 2026-12-21).
- Candidates A to P are from general knowledge, not a literature survey.
- "Ought" sentences: R treats "ought" as just another word.
- `core/` is a fit test of the replaced set (R and S) on one toy map. It does not test the working pick.
- Job 10: no published cover found for how much each item raised or lowered a *range*. Fallback: remove the item and run again.
- Job 6: a store item whose link was never written, and which search misses, is left out silently.
- Every cover with exact statements: keeping one word list as the store grows. Published methods keep names consistent within one text; none was found for a growing store.
- X: a language model has to guess the unspoken reasons. Published tests judged faithfulness to the text mostly with other models.
- X's published automatic method fills in a general "if these reasons, then this point" for working back from effect to cause. With that, a rival (the street cleaner) no longer lowers faith. The version that names rivals is one of I's published patterns and must be the one used.
- Y: single numbers can be counted with maintained software, but exact *ranges* need up to twice the runs for every item that has one. A published shortcut may fit (credal sentential decision diagrams, arXiv 2008.08524); not checked.
- Nothing in the working pick has been tried on real text.
- Z3 can run out of time on statements with "all" and "some". A time-out must be reported, never read as "not proven".
- Subscription: reading long texts and running the accuracy bench use up the plan's limits. How much has not been measured.
- The AI company can change the model behind a subscription, so the accuracy bench has to be run again when it does.
- Ganak has no ready-made Windows install. The engine runs on the user's own computer, so on Windows it needs Linux inside Windows, or PySDD with more work on our side.
- Agda does not check the answers of Z3 or Ganak. On small maps Agda can work the answer out itself and compare; on large maps the two are trusted. Lean, the closest rival to Agda, has published checkers for both kinds of answer, but the rules already written in Agda would have to be redone.
- Part 14: the panel opens only inside an AI app. Working the engine by hand with no AI app open would need the same page served on its own, which is one more thing to write.
- Part 14: the standard's own guide shows panels from a server on the user's computer in Claude Desktop. ChatGPT supports panels too, but an open report (August to October 2026) says they fail in its desktop app, and ChatGPT on the web cannot reach a server on the user's computer. Nothing was tried by us.
- Job 6: word search misses an item that uses different words for the same thing. The AI or the user can propose the missing link.
- The proof that order never matters covers known facts. For the order of uncertain items it is not written yet.
