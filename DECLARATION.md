# Declaration

The owner's picture of the project on one screen. Detail lives in [SPEC.md](SPEC.md).
*As of 2026-12-20 (milestone 1 opened). Derived from: the Thesis, PR 1 (pair contract), PR 2 (sample chain), the MVP spec doc and the education-engine doc.*

## Thesis

Build a reasoning engine that practises *good reason* as the Thesis of Fundamental Reason defines it: every commitment is declared, nothing enters undeclared, and a claim counts as established only once it is shown. The engine records an argument as claims joined by grounds, checks the strict steps formally, and labels everything else honestly as open. It depends only on the **pair contract**, never on one particular logic. The same graph also drives an **education engine** that teaches an argument by having the learner derive it. The product is the **process**: formalizing any logchain into a record, then evaluating it. The *Holonic Practical Reasoning* chain is only the first test case. Turning prose into formal state always takes judgment, so that judgment is kept in one marked, reviewable step (stage A, recorded as the `formalize-logchain` skill).

## Nouns (agreed readings)

| Term | Reading |
|---|---|
| Logchain | An argument written as a chain of numbered points (the owner's term, 2026-12-20). The sample is the Holonic Practical Reasoning chain. |
| Record | A logchain stored in the spec's shared schema: its sentences, atomic claims (nodes), derivations and chunks, in one file. It must rebuild its source byte for byte. |
| Posit | Anything placed in the framework by explicit declaration. Commitments are normative posits, beliefs are descriptive ones. |
| Pair | An ontology with a compatible epistemology. Current interim pair: dependent type theory modelled by a topos. |
| Pair contract | `contract/Contract.agda`: the clauses any pair must meet. A pair conforms when its **adapter** inhabits the `Pair` record and Agda accepts it. |
| Framework | A body of declared assumptions. Frameworks extend one another and always have a shared part. |
| Node | One claim, each asserting one thing. |
| Derivation | A step from premises to one conclusion; formally, a ground. Kinds: strict, defeasible, analogical, motivational. |
| Chunk | A sub-argument folded into one node. |
| Supplied premise | A premise the source leaves unsaid, added by reconstruction and always flagged as such. |
| Status | Established, refuted or **open**. Decision claims are also supported, conditional or undetermined. |
| Formal layer / learner layer | Verdicts on the graph / a learner's memory of it. The learner layer reads the formal layer and never writes it. |
| Reading copy | The plain-language `.md` beside each `.agda` file. The Agda is the authority. |

## Flows

1. **Assess an argument:** ingest prose → split into nodes → reconstruct derivations → *owner reviews* → formalize strict steps → Agda checks → assess (support, gaps, cycles, consistency, disclaimers, independence) → record → map and report.
2. **Learn an argument** (later): the engine shows premises, the learner derives the conclusion; review follows derivations, and a change to the formal layer brings dependent steps back up.

## Bounds

- Nothing enters undeclared. Classical axioms (excluded middle, choice) only by named declaration.
- Agda safe mode, no outside library.
- Open stays open: unchecked steps, gaps and steps needing an extension are never presented as fact.
- Dev only. Regenerates freely.
