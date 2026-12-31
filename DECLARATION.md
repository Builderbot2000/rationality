# Declaration

The owner's picture of the project on one screen. Detail lives in [SPEC.md](SPEC.md).
*Generated from `spec/project.json` (sha256 `270fed3222bb8c4ba062d4b5f1f8e46153c06434e191f13eb4afdc026f93cebc`), as of 2026-12-31. Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*

## Thesis

The goal is to provide a **common language for chains of reasoning**, shared by the owner, AI models and written literature, so that reasoning from any of them can be written down, compared and joined in one form.

A chain in the language can be run forwards, to reach a verdict, and backwards, to find what was to blame when the verdict proves wrong.

What the language makes possible follows from it. First among these is educating the owner's own reasoning, by aligning it with chains that a machine has worked through and that can be audited, with far more computing power and far more sources behind them than one person has. Keeping weights up to date and mixing opinions are things the design does, not goals.

**What aligning is for (owner, 2026-12-30):** two chains are joined into one that is richer than either, by keeping the strong parts of each and neutralizing the weak parts of each. Truth gets better through many perspectives. So a comparison ends in a joint chain, not in a list of faults or in who was right.

## Nouns (agreed readings)

| Term | Reading |
|---|---|
| Common language | A way of writing reasoning down as a graph, as the Lean language does for proofs. It fixes how the parts join, never what they may say. |
| Claim | Something said, in any words. |
| Agent | A person or a model. It puts degrees of faith on claims and rules. |
| Rule | Joins reasons to what they bear on, or sets a condition that changes how much something counts. |
| Weight | Nothing separate: it is what a rule projects. |
| Degree of faith | How far something is believed, given as a range. "No idea" is the whole range from 0 to 1. |
| Commitment | Something someone openly declares they will go by. |
| Federation | The graph made by merging the graphs of all agents. It is the lasting thing, and it keeps growing. |
| Verdict | A zone of outer nodes of the federation that answer the question, with a degree of faith, put back into ordinary language. |
| Cut-off | A threshold of correlation. Parts of the federation below it are not walked, so a walk stays short. |
| Cover | A set of existing theories or tools that together fill everything a design needs. |
| Dialectical Engine | The engine that does the reasoning. The one in `engine/` was built before this design. |
| Sampling Engine | Each agent's own collection of sources. The owner reading from a bookshelf counts as one. A first version, in which AI agents search, read and draw, is in [sampling/](sampling/README.md). |
| Visual Engine | A picture of the reasoning that a person can walk through, something like the way Lean proofs are drawn. The viewer of [reasoning-map](https://github.com/simoncelinder/reasoning-map) is the owner's visual reference, not a limit. A first version is in [visual/](visual/README.md). |

## Flows

How a question runs. The diagram is in [SPEC.md](SPEC.md#diagram).

1. A question in ordinary language goes to every agent.
2. Each agent draws its own graph alone and runs its own forward pass. No agent sees or rates another.
3. The graphs merge into a federation. Closeness in meaning only suggests that two claims match; it does not decide it. Claims become one node if each follows from the other and their places in the graphs agree.
4. The federation marks the verdict zone and runs its own forward pass, which combines the agents in reasons and in verdict.
5. Everything is saved, and the verdict is put back into ordinary language.
6. When the outcome is known, the same pass runs in the other direction on the same federation, puts the blame on agents or rules, and changes the weights.

## Bounds

- **Theory first** for whatever comes next. The common language itself is being built since the owner asked for it on 2026-12-29.
- Borrow established theories. No grand theory of our own.
- Stay as unopinionated as possible, declare every opinion, and keep things atomic: nothing separate that is only a case of something else.
- No fixed vocabulary of concepts. Symbols are the language between minds, not what a mind is made of.
- Problems are solved inside the design, not by replacing a part of it.
- Replaced work is kept and marked as legacy, not deleted.
