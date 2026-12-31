# Spec

The detailed record. For the one-screen picture, read [DECLARATION.md](DECLARATION.md).
*Generated from `spec/project.json` (sha256 `270fed3222bb8c4ba062d4b5f1f8e46153c06434e191f13eb4afdc026f93cebc`), as of 2026-12-31. Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*

## Briefing

- **Where things stand:** the common language is built, in `language/`. The owner asked for it on 2026-12-29 and left the open problems to Claude to settle. How each was settled is under "Settled while building the language", and the owner has not reviewed those choices yet. The four interim theories hold: neither building nor the test with separate readers showed a fault that makes them unworkable.
- **What it does:** reads and checks a graph, merges the graphs of several agents, gives a verdict, joins several chains into one and tells what is left standing, shows where two agents part, and learns from an outcome. It uses no AI. A person or an AI still has to write the graphs and judge which claims say the same and how the chains bear on each other.
- **A page to walk through a chain** is in `visual/`, since 2026-12-30. Parts open and close, a player builds the answer up step by step, two chains are laid over each other to show where they part, and an outcome can be run backwards. It only draws what the language works out. How it looks is Claude's choice, not reviewed by the owner.
- **From a question to a verdict with sources** is in `sampling/`, since 2026-12-30. Several AI agents each search, read and draw alone, fresh readers check that every quote says what it is quoted for, and the merged verdict can be followed back to the exact words of its sources. In the first full run ([report](sampling/examples/later-start/report.md)) three agents quoted 29 sources 206 times. It used about 2.3 million tokens. All agents are copies of one model, and their ranges have not been tested against outcomes.
- **What else exists in code:** the Dialectical Engine in `engine/`, built on 2026-12-25 for the earlier goal. It works and passed its last test on 2026-12-26. The owner has since called its rationale erroneous, because it insists on statements a person can read as its basic units. It is not marked legacy, because the owner has not said what should become of it. The language does not use it.
- **Next:** open. On 2026-12-30 separate AI readers drew the same text: with the first guide they found the same claims but joined them differently. With the guide of today, two AI models drew 9 of 12 steps of one text the same, and 4 of 6 or 7 of a harder one ([results](tests/language/readers/README.md)). The smallest model did much worse. Between a person and a machine, which is its first use, it was tried once, on 2026-12-30, on a private question of the owner's. The two chains shared a question and no claim, so laying them side by side named no step on which they part. The owner then said what was missing: the two should become one richer chain. Since then a reader draws steps between the chains (`align`, `join`, `together` in `language/`). In a first try on the same two chains, 34 such steps joined them. The try was Claude's own, and Claude knew whose chain was whose. A clean test on fresh chains found that it works in part. Its gaps were mended, and on the same chains a new reader, who did not know whose they were, then drew 38 steps and 7 claims, among them a better answer than the three given ones. A second clean test, on new chains, found that by its own measure 8 of 16 weak spots lost weight, 4 in each chain, and 8 of 11 strong ones kept theirs. The better answer still came out behind the one it corrects. That was mended too, and the mend was checked only on the chains of the two tests, by Claude. Whether it made anything clearer is for the owner to say.
- **Do not:** build on `engine/` or go back to the plans of 27 December for the Sampling and Visual Engines (`sampling/` and `visual/` were made afresh, for the language), treat Claude's choices as the owner's, or ask the owner to supply test material. If you find a fault that makes the interim theories unworkable, tell the owner.

## Index

| Store | Holds | How to reach |
|---|---|---|
| `spec/project.json` | The single structured source of the declaration, this spec and the engine design | `python3 tools/spec/build.py` rebuilds the three files, `--check` tells whether they are current |
| `Thesis of Fundamental Reason.md` | The owner's framework for good reason, which everything else answers to | repo |
| `language/` | The common language. `language/README.md`: how it is written, how to run it, its limits. `language/reading.md`: how to turn a text into it. `language/examples/`: four worked examples | `python -m language --help` |
| `sampling/` | From a question to a merged verdict with sources. `sampling/README.md`: how to run it, its steps, what it borrows from the literature, its limits. `sampling/briefs/`: the jobs that AI agents are given, in words. `sampling/examples/`: the first full run | `python -m sampling --help` |
| `visual/` | The page on which a chain in the common language can be walked through. `visual/README.md`: how to make one, what each mark means, why it looks as it does, its limits. `visual/vendor/`: the layout program, which is not ours | `python -m visual --help` |
| `engine/` | The built engine. `engine/README.md`: how to run it, its choices and limits. `engine/DESIGN.md`: its ten jobs, theories, software and decisions | `python -m engine --help` |
| `tests/` | The language's tests (`language/`), with the graphs drawn by separate readers (`language/readers/`), and a test against real outcomes that is prepared but not run (`language/outcomes/`). The tests of the sourced chains (`sampling/`). The page's tests (`visual/`). The engine's tests; how often a reading is right (`readings/`); whether the answer follows a nuance (`nuances/`); the sample chain (`samples/`) | `python -m pytest tests/language`, `python -m pytest tests/sampling`, `python -m pytest tests/visual`, `python -m pytest tests/engine` |
| `examples/` | Worked arguments the engine can load | `python -m engine load examples/wet-road.json` |
| `legacy/` | The pair contract and the first logchain format, both replaced. Do not build on them. Trial Agda code removed on 2026-12-22 is in commit `f6e1fb0`, folder `core/` | `legacy/README.md` |
| Project files, `archive/` | Earlier notes, research scripts and trial code, with a README that says what each was for | claude.ai project "Rationality" |
| Write-ups (Claude Docs, private to the owner) | [Common language](https://claude.ai/artifact/DkoLcduPzQ1u329Zo5dkaq) · [Four chains to walk through](https://claude.ai/artifact/NRiw3E3NcHHmbmKUzsfKYR) · [A chain with sources to walk through](https://claude.ai/artifact/Xj1RmTznaArKY1XGfSfYPb) · [Search for the neuron-based design](https://claude.ai/artifact/ProuL6pURzr4yCGvYcBq7z) · Visual Engine: [cover](https://claude.ai/artifact/2LKrvMXMpyHSUbjPzCNZBF), [plan](https://claude.ai/artifact/Bva6kNoUFrCQoxSFraFgvr) · Sampling Engine: [cover](https://claude.ai/artifact/5iXoCeVBQZU8HQkWkeuETw), [plan](https://claude.ai/artifact/SJYNnYUhWJ13yu7TWtsd2F) · [Cognitive science of learning](https://claude.ai/artifact/7TkToQ2EDpnjfnAy4RBCJF) · [Engine results](https://claude.ai/artifact/1ob23ZyCuwAknH1S5NAAyj) · [Wet road by hand](https://claude.ai/artifact/GHGnvu1sQNv8KGQ9D5JSMK) · [Theories for the ten jobs](https://claude.ai/artifact/SwWnLJ3VQamBsw8fvY5bGi) | claude.ai |
| CI and production | `.github/workflows/checks.yml` checks the reading copies, the generated documents, the language, the sourced chains, the page and the engine on every pull request and every push to `main`. It has no Agda, so it skips the tests that need it. Production is out of scope | — |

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

- How a node's connections are written down and compared, what amount of sharing is usual, and how a half-certain case adds to a record: worked out while building. See the next section.
- For the owner to declare, each with a start value so that nothing waits for it: how much wider a verdict may get in exchange for a shorter walk (0, so nothing is skipped), and how much AI models overlap (nothing beyond the first point of the next section, until someone writes that they stand on one source).
- Not covered by anything: a drift in meaning that every agent shares stays hidden, because their graphs then agree.

## Settled while building the language

By Claude on 2026-12-29, after the owner asked for the language to be built and for Claude to work out the open problems. The owner has not reviewed these. Where they differ from "Worked out by Claude, not agreed" below, these are what the code does.

- **Agents who agree do not add up.** Added up as separate evidence, five agents who trust one report would make it nearly certain. So agents who look at the same node share one draw, which is the cautious way of combining in the theory of evidence. Faith adds up only across separate sources and rules. Agents who stand on a common source, such as AI models trained on the same texts, can be written as such and then fail together.
- **How connections are written and compared:** what a node bears on and what it rests on. A shared connection saves description in proportion to its rarity, and an unshared one costs some, as in [NALA](https://arxiv.org/pdf/2404.11968) and record linkage. What is usual is counted around the nodes that are certainly the same for all: the answers to the question, and sources given in the same words. Both are estimated the usual way for shortest descriptions (Krichevsky and Trofimov).
- **What does not count against a match:** a different source for the same claim, an agent who drew nothing further there, one step where the other has several, an objection aimed at a step instead of its claim, and a neighbour that says nearly the same or is still waiting for its own match. The last three came out of the test with separate readers: without them, 1 of 14 pairs that a fresh judge called the same became one, and with them all 14. If agents share no more than chance would give, place says nothing and there is no match.
- **A match is a weight, not a cut.** The graphs lie side by side, joined by match nodes. A match works as far as the reader's range and the bits saved allow. So a merge can grow stronger or be undone, its order makes no difference, and each agent's graph can be read back out exactly.
- **A step drawn in one go beside a longer way:** the agent's faith in the short step is spread evenly over the steps of the longer way, so it counts once and the longer way stays open to objections.
- **An objection to a rule or a source sets it aside** and does not call it false. It stops counting if it is itself set aside.
- **One outcome is one case, shared out.** Each rule and source gets the part of the case in which the outcome itself shows that it held or failed, and never more than one case, however many steps used it. "Can't tell" adds nothing. This changes the earlier idea of leaving out a rule's own weight: with that, one outcome blamed every step in full, more than twice over in a first version of the wet road example. A record is still not fed by what the graph only makes likely.
- **An agent's record uses Brier's score.** With plain counting of hits, agents would do best by exaggerating.
- **How far an agent counts at the start:** 90 to 99%, written into the federation, where it can be changed. No rule, source or agent is ever quite certain: the narrowest range is worth a hundred cases.
- **The cut-off** is stated as the points by which a verdict may widen. The weakest branches are skipped first, and the shown range always contains the full answer.
- **Exact, or by a million random cases:** a verdict is worked out exactly where possible. Graphs by three separate readers hung together too much for that, so it then draws random cases, always the same ones, and says how far the numbers may be off.
- **What a reader writes down from a text** is only what the text itself joins, with the words that join it. Letting readers complete an argument made each complete it differently. The rules for this are borrowed from research that marks arguments in texts ([reading.md](language/reading.md) names them).
- **Harder things to write** needed three small additions. `must` marks what should be, which never becomes one with what is. `not` before a reason takes it in as not holding, which also gives "the more, the more" as two rules with one weight. `open` marks what is only considered. Degrees are claims for each level, and a trade-off is "the more, the less" with a step on each side, so neither needed a new part.
- **A cause and a frequency are told apart.** With `so`, a rule that fails says nothing for the opposite: rain that did not wet the road once does not make it dry. With `tells`, it does: if something followed a sign in 5 of 100 cases, the next case is unlikely too. Without this, a rule that kept failing never counted against its claim, however many outcomes came in. It was found while preparing the test against real outcomes. [Evidential calibration](https://www.lgi2a.univ-artois.fr/~pichon/pdf/sc_afterreviews_v1.pdf) treats the second kind the same way.
- **Where a claim was read is part of its place.** Claims that a text states without joining them to anything have hardly any connections. Two claims read in the same passage of the same source share a rare one.
- **A contradiction costs the claims it is about, and nothing else.** Found in two steps on 2026-12-30 and 31. First, whoever reported two studies that disagree was blamed for it, so the more an agent read, the less they counted. Then the same showed between agents: a finding nobody disputed faded because its agent was contradicted elsewhere. Now what contradicts itself is left out and made up for, separately for every way in which the agents may count. This agrees with what the theory of evidence calls [contextual discounting](https://arxiv.org/pdf/1312.5515): how far a source is trusted depends on what it speaks about. How far an agent counts changes only with outcomes.
- **Two chains that share no claim are joined by steps between them.** Found on 2026-12-30: matching only sees claims that say the same, and two minds seldom say the same. So a reader who sees all chains, but not whose they are or how sure they are, draws what a claim of one means for a claim or a step of another. These are ordinary rules, so nothing new was needed in the language, and the reader may bring in no facts. The reader may write a claim only to say what shows when the chains are taken together, or what is wrong with a step. A claim that says more than its reasons show can be replaced by the part they do show: the reasons, with every objection to them, then lead to that part. This was added after a second clean test on the same day, in which the corrected answer had to start from nothing while the one it corrected kept all its reasons. The first was added after a clean test on 2026-12-31: the best answer was none of the given ones but the first without its second half, and the weakest steps were truisms and likenesses that no claim in either chain spoke against. The federation then decides what is strong and what is weak, with the same faith as everywhere: a claim stands if more speaks for it than against it, and a step stands unless it is set aside in most cases. An objection to a step is told as the condition under which the step does not carry. That answers are weighed by their reasons, and not by counting which agent ended where, follows work on [merging the arguments of several agents](https://www.cril.univ-artois.fr/~coste/Articles/coste-etal-aaai05-fusion.pdf), on [reasoning over several chains at once](https://arxiv.org/pdf/2304.13007) and on [joining the arguments of several AI models](https://arxiv.org/html/2508.02584v1).
- **What rests on somebody's word alone counts for less,** 60 to 95 in 100, claim by claim and in every chain alike. At first a whole chain without sources started lower. The second clean test showed that this cut a person's best claim like the worst, while a machine's own unsourced claims kept their full weight. A person's firm words and a machine's ranges are not on one scale: the first say how firmly something is held, the second how often it can be relied on. The numbers are Claude's choice and stand in the file, where they can be changed.

## Worked out by Claude, not agreed

The owner has neither agreed nor objected (2026-12-28: "record for now"). The details of matching, weights and the cut-off were revised on 2026-12-29 to fit the interim theories. Of these, the owner has accepted only that place counts in matching. On 2026-12-29 the owner left the open problems to Claude, and the section above says what was changed in building.

- **What decides a match:** closeness in wording only says where to look. Then two tests. *Does each claim follow from the other?* Both ways: they may be one node. One way: apart, joined by a rule. Each rules out the other: apart, joined by a "so not" rule. Neither: no link. *Do their places agree?* This guards against drift, by shortest description. Place alone is not enough, because a claim, its opposite and its near neighbours can sit in the same place. Both tests are evidence on a rule node that stays on the merge, so an early merge weighs little and can be undone. The reader who judges the first test sees neither who drew the claims nor their faith.
- **Merging:** a step one agent draws in one go is the folded version of another's longer path, not a second reason. If A matches B and B matches C but A does not match C, B stays apart, so the order of merging makes no difference. A source used by several agents is one node. Merging never changes anyone's faith.
- **What the language rejects:** an agent pointing at an agent, a claim pointing straight at a claim, a rule that points at nothing, and faith that comes from neither an agent nor something the owner declared.
- **Weights as ranges:** each case tells a rule "it held", "it failed" or "can't tell", counting only what the rest of the graph says about the rule and never its own weight. The first two are added to its record and the third changes nothing. A range and a record are the same thing: 80 to 95% is worth about six cases, 0 to 100% is worth none. So the range someone gives a new rule already says how firm it starts.
- **The cut-off with ranges:** a branch below the cut-off is skipped, and the verdict is widened by what could have come through it. Counting a skipped branch as "I don't know", as written here on 2026-12-28, was wrong: a skipped objection could have moved the verdict outside its range.
- **Flat contradictions:** the theory of evidence gives odd answers when fully trusted sources contradict each other. So no weight reaches 100%, and the size of the clash is shown beside the verdict.
- **"Lossless" translation** holds only inside the language. Getting into it from a mind or a text loses something, so each step keeps its original words. Out of it, `python -m language words` tells a graph in ordinary words, and fresh readers drew two graphs again from that with every claim and step the same and one range missing. In [one study](https://arxiv.org/abs/2604.25031) meaning survived a round trip 45 to 61% of the time, and 83 to 85% after repair.
- **The machine's chain is written and audited before it sees the owner's.** Otherwise the machine bends towards the owner.
- **Borrowing:** the [Argument Interchange Format](https://en.wikipedia.org/wiki/Argument_Interchange_Format) for the joints, and [Paperproof](https://github.com/Paper-Proof/paperproof) as the nearest existing picture of a Lean proof. No existing tool was found that does what the goal asks, so the language is ours to make, out of borrowed theories (owner, 2026-12-29). In the written form of [reasoning-map](https://github.com/simoncelinder/reasoning-map), the nearest one found, nothing works out a verdict, sources and rules are not nodes, and a map holds one chain.

## Open questions

1. What becomes of the built engine and its ten jobs.
2. Whether the ranges that AI agents put on sources and steps are any good. Only outcomes can show that, and none have been taken in yet for chains with sources. A test on 141 real questions is prepared and was not run ([plan](tests/language/outcomes/README.md)): a safety filter stopped both AI readers before they drew anything, and no outcome was opened.
3. Whether the design may rely on an AI subscription. The owner ruled it out on 2026-12-27, when the design needed a network that could be opened. That need is gone, but the ruling has not been withdrawn. The chains with sources run on the Claude app the owner already has, at no new cost, which is Claude's reading of the go-ahead of 2026-12-30.
4. Whether a person and a machine would draw graphs of one text that can be compared. Two AI models of one company do: on two fresh texts they shared 57 to 75% of their steps. When a person's own reasoning and a machine's sourced chain on one question were compared for the first time, on 2026-12-30, no claim of one said the same as a claim of the other: they reached the question by different steps. Steps drawn between the two chains join them all the same. Whether separate readers would draw the same steps between them is untested, and so is whether a person learns more from the joined chain.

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
| 2026-12-29 | The owner asked for the language to be built, with the open problems left to Claude | **Current**: built in `language/`, choices not yet reviewed by the owner |
| 2026-12-30 | Separate AI readers drew Parts I and II of the sample chain | **Done.** Matching by place was far too strict and was mended; [results](tests/language/readers/README.md) |
| 2026-12-30 | The owner asked for the founding goal to be finished all the way, with care not to solve again what is solved. First part: translation into and out of the language | **Done** for AI readers: a stricter guide, new forms, and graphs told in ordinary words; [results](tests/language/readers/README.md) |
| 2026-12-30 | Second part: a page to walk through a chain, after a look at what is known about showing reasoning | **Current**: built in `visual/`, not yet reviewed by the owner |
| 2026-12-30 | Third part: machine chains with sources, after a look at what is known about AI research, quoting and overlapping studies | **Current**: built in `sampling/`, one full run done, not yet reviewed by the owner |
| 2026-12-30 | Fifth part: a test of verdicts against real outcomes, after a look at what is known about testing forecasts | **Set aside**, not run: a safety filter stopped the AI readers. Preparing it showed that a rule's failures never counted for the opposite, which led to `tells`; [plan](tests/language/outcomes/README.md) |
| 2026-12-31 | Fourth part: joining two chains into one, after the owner said that this is what aligning is for | **Current**: built in `language/`, mended after each of two clean tests, not yet reviewed by the owner |

## Earlier designs, and what is worth keeping

**The neuron as the primitive (27 to 28 Dec).** Set aside. Training a network ourselves adds nothing over an ordinary forecasting model, and it loses reasoning that a person can audit.

Worth keeping: Units of meaning fixed by people in advance are the trap that felled symbolic AI. If training ever returns, a first area of knowledge was estimated at $240 to $1,200 and each further one at $50 to $510; the low ends are guesses. No one was found who had built the whole design.

**Sampling Engine as the research arm of the Dialectical Engine (27 Dec).** Written for the earlier goal and never built. On 28 Dec the owner described it as each agent's own sources, and on 30 Dec `sampling/` was made for the common language instead.

Worth keeping: A question goes in, never a claim to back: "we don't know the statement until we see the sources". It finds and hands over, and never reasons. The best matches of a search are not a sample. Five repeats of one report at 60 to 80% push the built engine to 98.9 to 100% if they are entered as separate reports.

**Visual Engine as a page over the built engine (27 Dec).** Written for the earlier goal and never built. On 28 Dec the owner described it as something like a Lean render, and on 30 Dec the page in `visual/` was made for the common language instead.

Worth keeping: The reasoning chain is the primary thing, and every sentence or number about it is a tooltip over it. Parts of an argument fold into holons that open and close at every depth. "Against" is a chain for the negation. The loop of asking, fetching and reasoning is shown in motion.

**Withdrawn drafts.** Parts of earlier drafts of the common language, dropped on 2026-12-28 after the owner's objections and not to be brought back as the design: numbered lines, "holds" as nodes, claims passing on routes instead of faith flowing from node to node, ProbLog, belief propagation, and a threshold on influence instead of correlation.
