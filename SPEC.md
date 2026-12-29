# Spec

The detailed record. For the one-screen picture, read [DECLARATION.md](DECLARATION.md).
*Generated from `spec/project.json` (sha256 `9eead3b0f44126f73b4adbd86455a9d07f344dcae2b5948521355e78df632615`), as of 2026-12-29. Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*

## Briefing

- **Where things stand:** the common language is designed in theory. Its four theories were replaced on 2026-12-29, and the owner accepted the new set as interim, until a fault is found that makes it unworkable. Nothing has been built for the language.
- **What exists in code:** the Dialectical Engine in `engine/`, built on 2026-12-25 for the earlier goal. It works and passed its last test on 2026-12-26. The owner has since called its rationale erroneous, because it insists on statements a person can read as its basic units. It is not marked legacy, because the owner has not said what should become of it.
- **Next:** the owner decides what the new design means for that engine, its ten jobs, and the plans for the other two engines.
- **Do not:** build any of the three until then, treat the section "Worked out by Claude, not agreed" as settled, or ask the owner to supply test material. If you find a fault that makes the interim theories unworkable, tell the owner.

## Index

| Store | Holds | How to reach |
|---|---|---|
| `spec/project.json` | The single structured source of the declaration, this spec and the engine design | `python3 tools/spec/build.py` rebuilds the three files, `--check` tells whether they are current |
| `Thesis of Fundamental Reason.md` | The owner's framework for good reason, which everything else answers to | repo |
| `engine/` | The built engine. `engine/README.md`: how to run it, its choices and limits. `engine/DESIGN.md`: its ten jobs, theories, software and decisions | `python -m engine --help` |
| `tests/` | The engine's tests; how often a reading is right (`readings/`); whether the answer follows a nuance (`nuances/`); the sample chain (`samples/`) | `python -m pytest tests/engine` |
| `examples/` | Worked arguments the engine can load | `python -m engine load examples/wet-road.json` |
| `legacy/` | The pair contract and the first logchain format, both replaced. Do not build on them. Trial Agda code removed on 2026-12-22 is in commit `f6e1fb0`, folder `core/` | `legacy/README.md` |
| Project files, `archive/` | Earlier notes, research scripts and trial code, with a README that says what each was for | claude.ai project "Rationality" |
| Write-ups (Claude Docs, private to the owner) | [Common language](https://claude.ai/artifact/DkoLcduPzQ1u329Zo5dkaq) · [Search for the neuron-based design](https://claude.ai/artifact/ProuL6pURzr4yCGvYcBq7z) · Visual Engine: [cover](https://claude.ai/artifact/2LKrvMXMpyHSUbjPzCNZBF), [plan](https://claude.ai/artifact/Bva6kNoUFrCQoxSFraFgvr) · Sampling Engine: [cover](https://claude.ai/artifact/5iXoCeVBQZU8HQkWkeuETw), [plan](https://claude.ai/artifact/SJYNnYUhWJ13yu7TWtsd2F) · [Cognitive science of learning](https://claude.ai/artifact/7TkToQ2EDpnjfnAy4RBCJF) · [Engine results](https://claude.ai/artifact/1ob23ZyCuwAknH1S5NAAyj) · [Wet road by hand](https://claude.ai/artifact/GHGnvu1sQNv8KGQ9D5JSMK) · [Theories for the ten jobs](https://claude.ai/artifact/SwWnLJ3VQamBsw8fvY5bGi) | claude.ai |
| CI and production | `.github/workflows/checks.yml` checks the reading copies, the generated documents and the engine on every pull request and every push to `main`. It has no Agda, so it skips the tests that need it. Production is out of scope | — |

## Diagram

```mermaid
flowchart LR
  Q[Question] --> A1[Agent: the owner]
  Q --> A2[Agent: a model]
  Q --> A3[Agent: another model]
  A1 --> G1[Own graph,<br/>own forward pass]
  A2 --> G2[Own graph,<br/>own forward pass]
  A3 --> G3[Own graph,<br/>own forward pass]
  G1 --> F[(Federation)]
  G2 --> F
  G3 --> F
  F -- forward pass --> V[Verdict zone,<br/>with a degree of faith]
  V --> W[Ordinary language]
  O[Outcome] -. backward pass changes weights .-> F
```

## Why the design is this way

Confirmed by the owner on 2026-12-29.

- **Why graphs are merged:** to control drift in meaning. In ordinary language a word can slide from one sense to another unnoticed, and logic needs meanings that stay put. When several agents draw their graphs separately and the graphs are merged, a claim is held in place by its connections in all of them. Two senses of one word then do not become one node: "law" among legislators and decrees stays apart from "law" among regularities and measurements.
- **Why agents, sources, rules and claims are all nodes:** so that nothing that shapes a verdict stands outside the graph. All of them can be merged, given faith and blamed by the same operations. They are one kind of thing in different roles.

## Theories that cover the design

**Interim: accepted by the owner on 2026-12-29, until a fault is found that makes it unworkable.** Chosen together by Claude from 21 theories, with least for us to invent counting first. It replaces the set agreed on 2026-12-28, which the owner called defunct: that set took it for granted that everyone's claims already mean the same thing, so nothing in it could guide a merge. With it comes a change to matching: closeness still only suggests a match, and two claims become one only if each follows from the other and their places in the graphs agree. Reasons, and what was turned down: [the common language](https://claude.ai/artifact/DkoLcduPzQ1u329Zo5dkaq).

| Problem | Theory | What it gives |
|---|---|---|
| Getting reasoning out of words | [Inference anchoring theory](https://aclanthology.org/2024.lrec-main.652.pdf), built on the [Argument Interchange Format](https://arg-tech.org/wp-content/uploads/2011/09/aif-spec.pdf) | What to look for in a text: claims, the rules between them, clashes, and who said what. Rules and clashes are nodes too |
| Writing it down, folding a part, putting a verdict back into words | Type theory, as in Lean, with the topos from the Thesis | Badly formed graphs are rejected. A named part folds and opens without changing anything. [Grammars built on type theory](https://aclanthology.org/P10-4012.pdf) turn one form into several languages |
| Gluing graphs | Type theory, as in Lean, with the topos from the Thesis | Once it is known what matches, there is [one definite way to join](https://people.cs.ksu.edu/~hitzler/resources/publications/cat_merge.pdf), and each agent's graph can be read back out |
| Telling one claim from two | [Shortest description](https://arxiv.org/abs/math/0406077) | Two claims are one if a single node plus a note of the differences is shorter than two nodes. A short note is a disagreement; a note longer than a second node is a second meaning |
| Showing where two chains part, which is what teaches the owner | [Shortest description](https://arxiv.org/abs/math/0406077) | The note of differences is that place |
| Adding up faith | [Theory of hints](https://arxiv.org/abs/1303.1512): the theory of evidence with every source as its own node | Faith may include "I don't know", so it is a range. A source counts once, however many agents use it |
| Both passes, and circles | The same | A circle folds into one node, and [one operation runs both ways](https://arxiv.org/abs/1304.2374) |
| The verdict zone | The same | A question is the set of its possible answers. Faith can sit on several together |
| Sharing out blame | The same | A rule's range [stands for a record of cases](https://www.utc.fr/~tdenoeux/dokuwiki/_media/en/revues/ijar2006.pdf), and an outcome adds a case to it |
| The cut-off | The same | Correlation is how much faith can still get through the rules between a node and the verdict |

What the theories leave over:

- Still ours to work out: how to write a node's connections down so that their length can be compared, how to learn what amount of sharing is usual, and how a half-certain case adds to a rule's record.
- Left for the owner to declare: how much wider a verdict may get in exchange for a shorter walk, and how much AI models overlap, since they largely learn from the same texts.
- Not covered by anything: a drift in meaning that every agent shares stays hidden, because their graphs then agree.

## Worked out by Claude, not agreed

The owner has neither agreed nor objected (2026-12-28: "record for now"). The details of matching, weights and the cut-off were revised on 2026-12-29 to fit the interim theories. Of these, the owner has accepted only that place counts in matching.

- **What decides a match:** closeness in wording only says where to look. Then two tests. *Does each claim follow from the other?* Both ways: they may be one node. One way: apart, joined by a rule. Each rules out the other: apart, joined by a "so not" rule. Neither: no link. *Do their places agree?* This guards against drift, by shortest description. Place alone is not enough, because a claim, its opposite and its near neighbours can sit in the same place. Both tests are evidence on a rule node that stays on the merge, so an early merge weighs little and can be undone. The reader who judges the first test sees neither who drew the claims nor their faith.
- **Merging:** a step one agent draws in one go is the folded version of another's longer path, not a second reason. If A matches B and B matches C but A does not match C, B stays apart, so the order of merging makes no difference. A source used by several agents is one node. Merging never changes anyone's faith.
- **What the language rejects:** an agent pointing at an agent, a claim pointing straight at a claim, a rule that points at nothing, and faith that comes from neither an agent nor something the owner declared.
- **Weights as ranges:** each case tells a rule "it held", "it failed" or "can't tell", counting only what the rest of the graph says about the rule and never its own weight. The first two are added to its record and the third changes nothing. A range and a record are the same thing: 80 to 95% is worth about six cases, 0 to 100% is worth none. So the range someone gives a new rule already says how firm it starts.
- **The cut-off with ranges:** a branch below the cut-off is skipped, and the verdict is widened by what could have come through it. Counting a skipped branch as "I don't know", as written here on 2026-12-28, was wrong: a skipped objection could have moved the verdict outside its range.
- **Flat contradictions:** the theory of evidence gives odd answers when fully trusted sources contradict each other. So no weight reaches 100%, and the size of the clash is shown beside the verdict.
- **"Lossless" translation** holds only inside the language. Getting into it from a mind or a text loses something, so each step keeps its original words. In [one study](https://arxiv.org/abs/2604.25031) meaning survived a round trip 45 to 61% of the time, and 83 to 85% after repair.
- **The machine's chain is written and audited before it sees the owner's.** Otherwise the machine bends towards the owner.
- **Borrowing:** the [Argument Interchange Format](https://en.wikipedia.org/wiki/Argument_Interchange_Format) for the joints, and [Paperproof](https://github.com/Paper-Proof/paperproof) as the nearest existing picture of a Lean proof. No existing tool was found that does what the goal asks, so the language is ours to make, out of borrowed theories (Claude, inferred 2026-12-29). In the written form of [reasoning-map](https://github.com/simoncelinder/reasoning-map), the nearest one found, nothing works out a verdict, sources and rules are not nodes, and a map holds one chain.

## Open questions

1. What becomes of the built engine and its ten jobs.
2. What becomes of the plans for the Sampling Engine and the Visual Engine. Both were written for the earlier goal, and nothing of either is built.
3. Whether the design may rely on an AI subscription. The owner ruled it out on 2026-12-27, when the design needed a network that could be opened. That need is gone, but the ruling has not been withdrawn.
4. Whether separate readers would draw the same graph from the same text. A trial was offered and not started.

## How we got here

| Date | Step | What became of it |
|---|---|---|
| 2026-12-17 | Thesis of Fundamental Reason finished. Plain text is not the primitive; a graph is | Stands |
| 2026-12-18 | A contract that any pair of ontology and epistemology must meet, in Agda | Replaced 21 Dec; `legacy/contract/` |
| 2026-12-20 | The sample chain stored in a first record format. The product is the process, not the sample | Format replaced 21 Dec; `legacy/logchains/` |
| 2026-12-20 | What takes in judgement is kept apart from what runs closed and by fixed rules | Stands |
| 2026-12-21 | Our own terms turned out to be known theories under new names: borrow, do not invent | Stands |
| 2026-12-21 | Slots reduced to seven, then deduced from nothing | Dropped the same day; it would have rebuilt a whole theory |
| 2026-12-21 | List the jobs in everyday words and let existing theories fill them: the ten jobs. Faith is a range | The jobs define the built engine; their future is open |
| 2026-12-22 | Theories limit each other, so they are chosen together, inside type theory. Least for us to invent counts first | Stands |
| 2026-12-25 | Stop simulating by hand and build the whole engine | Built, merged in PR 10; its future is open |
| 2026-12-26 | The engine follows nuances added one at a time: 16 of 16 with two fresh readers | Passed, merged in PR 12 |
| 2026-12-27 | Engines named Dialectical, Sampling and Visual. Covers and plans written for the last two | Never built; their future is open |
| 2026-12-27 | Faiths should be trained on outcomes and reused, with the same faiths doing the weighing | Lives on as the backward pass |
| 2026-12-27 | The neuron as the data primitive, in a network of our own | Set aside 28 Dec |
| 2026-12-28 | A common language, a graph, agents and a federation. The goal was first put as educating the owner, and later the same day as mainly providing the common language | **Current** |
| 2026-12-29 | The four theories of 28 Dec (evidence, information, type theory, overlay model) called defunct by the owner after the goal changed. A new set chosen together | **Interim**, accepted by the owner the same day |
| 2026-12-29 | Visual reference for the interface: the viewer of [reasoning-map](https://github.com/simoncelinder/reasoning-map). Boxes open level by level, down to the evidence for and against, and an arrow shows how much a link matters apart from how sure it is | **Current**, as a reference and not a limit |

## Earlier designs, and what is worth keeping

**The neuron as the primitive (27 to 28 Dec).** Set aside. Training a network ourselves adds nothing over an ordinary forecasting model, and it loses reasoning that a person can audit.

Worth keeping: Units of meaning fixed by people in advance are the trap that felled symbolic AI. If training ever returns, a first area of knowledge was estimated at $240 to $1,200 and each further one at $50 to $510; the low ends are guesses. No one was found who had built the whole design.

**Sampling Engine as the research arm of the Dialectical Engine (27 Dec).** On hold. Written for the earlier goal; on 28 Dec the owner described it as each agent's own sources.

Worth keeping: A question goes in, never a claim to back: "we don't know the statement until we see the sources". It finds and hands over, and never reasons. The best matches of a search are not a sample. Five repeats of one report at 60 to 80% push the built engine to 98.9 to 100% if they are entered as separate reports.

**Visual Engine as a page over the built engine (27 Dec).** On hold. Written for the earlier goal; on 28 Dec the owner described it as something like a Lean render.

Worth keeping: The reasoning chain is the primary thing, and every sentence or number about it is a tooltip over it. Parts of an argument fold into holons that open and close at every depth. "Against" is a chain for the negation. The loop of asking, fetching and reasoning is shown in motion.

**Withdrawn drafts.** Parts of earlier drafts of the common language, dropped on 2026-12-28 after the owner's objections and not to be brought back as the design: numbered lines, "holds" as nodes, claims passing on routes instead of faith flowing from node to node, ProbLog, belief propagation, and a threshold on influence instead of correlation.
