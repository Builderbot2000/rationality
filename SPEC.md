# Spec

Claude's detailed record. The owner reads [DECLARATION.md](DECLARATION.md) instead.

## Briefing

*Rewritten 2026-12-20, when Eliga was adopted. No milestone has closed yet.*

- Thesis written and merged on `main`. Pair contract written in Agda and checked with Agda 2.6.3 (PR 1, open). Sample chain stored (PR 2, open).
- MVP planned as 20 specs (S1–S20) in the MVP spec doc. Its four decisions are unanswered.
- **Nothing runs end to end yet.** There is no happy path: no record format in files, no real adapter, no checker run on any part of the chain.
- **Next milestone (proposed, not agreed):** a thin happy path on a few points of Part VI: nodes and derivations in files → a minimal logic adapter checks one strict step → status labels → a generated map. Every later spec widens this path.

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

- Reasoning engine and education engine are one system: one graph, separate state layers (2026-12-18).
- Every `.agda` file has a reading copy kept in step by hash (2026-12-18, rule in `CLAUDE.md` on PR 1).
- Soundness (contract clause 9) is cited, not proved (2026-12-18).
- Interim pair: intuitionistic dependent type theory with a topos model (Thesis, 2026-12-17).

## Open

- MVP decisions: slice first (rec. Part VI, points 53–65); first adapter logic (rec. intuitionistic first-order); depth of owner review (rec. part by part); extension E2 inside or after MVP (rec. after).
- Contract extensions E1–E3 (degrees of support, defeasible grounds, obligation) not formalized.
- Contract untested on Agda 2.8.
- Precedents survey not folded into the Thesis's Terms column.
- Whether Thesis needs to answer Bartley's fideism objection.
