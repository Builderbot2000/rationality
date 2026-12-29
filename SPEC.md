# Spec

The detailed record. For the one-screen picture, read [DECLARATION.md](DECLARATION.md).
*Generated from `spec/project.json` (sha256 `92418c6607a73a4df0cd49d9cf236b30ea09173f81bb064bd65b5bcbf56ae897`), as of 2026-12-29. Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*

## Briefing

- **Where things stand:** the common language is designed in theory, and its four theories are agreed as a working cover. Nothing has been built for it.
- **What exists in code:** the Dialectical Engine in `engine/`, built on 2026-12-25 for the earlier goal. It works and passed its last test on 2026-12-26. The owner has since called its rationale erroneous, because it insists on statements a person can read as its basic units. It is not marked legacy, because the owner has not said what should become of it.
- **Next:** the owner decides what the new design means for that engine, its ten jobs, and the plans for the other two engines.
- **Do not:** build any of the three until then, treat the section "Worked out by Claude, not agreed" as settled, or ask the owner to supply test material.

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

Agreed by the owner on 2026-12-28 as the working cover.

| Problem | Theory | What it gives |
|---|---|---|
| Adding up faith | [Theory of evidence](https://en.wikipedia.org/wiki/Dempster%E2%80%93Shafer_theory) | Faith may include "I don't know", so it is a range. The order of adding makes no difference |
| Circles | [Passes on a folded graph](https://arxiv.org/abs/1304.2374), same theory | A circle folds into one node. The same operation then runs both ways and nothing counts twice |
| Sharing out blame | [Learning from cases](https://arxiv.org/abs/1303.5421), same theory | A rule with many cases behind it moves little, a new one moves a lot |
| The verdict zone | Theory of evidence | A question is the set of its possible answers. Faith can sit on several together |
| The cut-off | [Information theory](https://en.wikipedia.org/wiki/Data_processing_inequality) | Passing things on can only lose information, so a whole branch can be skipped safely |
| The written language | Type theory, as in Lean | Badly formed graphs are rejected. What a claim says stays free |
| Teaching the owner | [Overlay model](https://dspace.mit.edu/entities/publication/24e30a29-24ff-41f6-a2d1-f5c8175fd4ed), from tutoring software | The owner's graph is laid over the federation, and the gaps are the lessons |

What the theories leave over:

- The methods for blame and for the cut-off were made for single numbers and need adapting to ranges.
- Left for the owner to declare: how firm a new rule starts, where the cut-off sits, and how much AI models overlap, since they largely learn from the same texts.

## Worked out by Claude, not agreed

The owner has neither agreed nor objected (2026-12-28: "record for now").

- **What decides a match:** whether each claim follows from the other. Both ways: one node. One way: apart, joined by a rule. Each rules out the other: apart, joined by a "so not" rule. Neither: no link. The reader who judges sees neither who drew the claims nor their faith.
- **Merging:** a step one agent draws in one go is the folded version of another's longer path, not a second reason. If A matches B and B matches C but A does not match C, B stays apart, so the order of merging makes no difference. A source used by several agents is one node. Merging never changes anyone's faith.
- **What the language rejects:** an agent pointing at an agent, a claim pointing straight at a claim, a rule that points at nothing, and faith that comes from neither an agent nor something the owner declared.
- **Weights as ranges:** each case tells a rule "it held", "it failed" or "can't tell". The first two narrow its range by a [known formula](https://arxiv.org/abs/cs/0606029). The third changes nothing.
- **The cut-off with ranges:** a branch is skipped only if it is below the line at every number in its range. What is skipped counts as "I don't know", so a shorter walk gives a wider verdict.
- **Flat contradictions:** the theory of evidence gives odd answers when fully trusted sources contradict each other. So no weight reaches 100%, and the size of the clash is shown beside the verdict.
- **"Lossless" translation** holds only inside the language. Getting into it from a mind or a text loses something, so each step keeps its original words. In [one study](https://arxiv.org/abs/2604.25031) meaning survived a round trip 45 to 61% of the time, and 83 to 85% after repair.
- **The machine's chain is written and audited before it sees the owner's.** Otherwise the machine bends towards the owner.
- **Borrowing:** the [Argument Interchange Format](https://en.wikipedia.org/wiki/Argument_Interchange_Format) for the joints, and [Paperproof](https://github.com/Paper-Proof/paperproof) as the nearest existing picture of a Lean proof.

## Open questions

1. What becomes of the built engine and its ten jobs.
2. What becomes of the plans for the Sampling Engine and the Visual Engine. Both were written for the earlier goal, and nothing of either is built.
3. Whether the design may rely on an AI subscription. The owner ruled it out on 2026-12-27, when the design needed a network that could be opened. That need is gone, but the ruling has not been withdrawn.
4. Whether separate readers would draw the same graph from the same text. A trial was offered and not started.
5. Whether the rule for matching claims should rest on their connections. The rule worked out so far, that each claim follows from the other, looks at the claims themselves, while merging is meant to hold a claim in place by its connections. Nothing is settled.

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

## Earlier designs, and what is worth keeping

**The neuron as the primitive (27 to 28 Dec).** Set aside. Training a network ourselves adds nothing over an ordinary forecasting model, and it loses reasoning that a person can audit.

Worth keeping: Units of meaning fixed by people in advance are the trap that felled symbolic AI. If training ever returns, a first area of knowledge was estimated at $240 to $1,200 and each further one at $50 to $510; the low ends are guesses. No one was found who had built the whole design.

**Sampling Engine as the research arm of the Dialectical Engine (27 Dec).** On hold. Written for the earlier goal; on 28 Dec the owner described it as each agent's own sources.

Worth keeping: A question goes in, never a claim to back: "we don't know the statement until we see the sources". It finds and hands over, and never reasons. The best matches of a search are not a sample. Five repeats of one report at 60 to 80% push the built engine to 98.9 to 100% if they are entered as separate reports.

**Visual Engine as a page over the built engine (27 Dec).** On hold. Written for the earlier goal; on 28 Dec the owner described it as something like a Lean render.

Worth keeping: The reasoning chain is the primary thing, and every sentence or number about it is a tooltip over it. Parts of an argument fold into holons that open and close at every depth. "Against" is a chain for the negation. The loop of asking, fetching and reasoning is shown in motion.

**Withdrawn drafts.** Parts of earlier drafts of the common language, dropped on 2026-12-28 after the owner's objections and not to be brought back as the design: numbered lines, "holds" as nodes, claims passing on routes instead of faith flowing from node to node, ProbLog, belief propagation, and a threshold on influence instead of correlation.
