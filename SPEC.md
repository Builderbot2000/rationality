# Spec

Claude's detailed record. The owner reads [DECLARATION.md](DECLARATION.md) instead.

## Briefing

*Rewritten 2026-12-20. No milestone has closed yet.*

- Thesis merged on `main`. Pair contract in Agda (PR 1, open). Sample logchain stored (PR 2, open; merged into this branch).
- **Milestone 1 (owner's choice, 2026-12-20):** store the sample logchain in our data format and see whether it keeps all its information. Reading taken: "formalized" means put into the record format (nodes, derivations, chunks), not yet checked in Agda.
- **Milestone 1 sharpened (owner, 2026-12-20):** "full information" means the full semantic kernel: someone reading only the stored state can rebuild the same arguments in their own words. Claims must be atomic. Kernel format added (`kernel.lc`); Part VI done as the first slice (54 atoms, 2 supplied premises, 12 terms, 30 derivations), awaiting the owner's look before the other 79 points.
- **Text retention (done):** `tools/logchain/check.py` passes: the record rebuilds the source byte for byte (45,734 bytes, same SHA-256); 92 points, 317 nodes, 10 chunks, 60 derivations, no cycles. Changing one character in the record makes the check fail.
- **Declared gaps in milestone 1:** nodes are sentences, not yet single assertions (S2); `sphere` and `kind` are unclassified (S3); derivations link points, not individual nodes, and are a first draft for review (S4/S5). The opening question, the terminology table, the six "important distinctions" and the references are kept verbatim as layout but are not yet nodes. No supplied premises are written out yet. Storage is JSON, not nanopublications (S18).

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
| Logchain records | `logchains/<id>/record.json` (generated) and `derivations.json` (hand-written); format in `logchains/README.md` | this branch, `claude/project-thread-ebrrpt` (PR 3) |
| Logchain tools | `tools/logchain/ingest.py`, `render.py`, `check.py` (Python 3, standard library only) | run from `tools/logchain/` |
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

- First milestone: the sample logchain stored in our data format, checked for full retention (2026-12-20).
- "Logchain" names a chain of numbered reasoning points (2026-12-20).

- Reasoning engine and education engine are one system: one graph, separate state layers (2026-12-18).
- Every `.agda` file has a reading copy kept in step by hash (2026-12-18, rule in `CLAUDE.md` on PR 1).
- Soundness (contract clause 9) is cited, not proved (2026-12-18).
- Interim pair: intuitionistic dependent type theory with a topos model (Thesis, 2026-12-17).

## Open

- Whether the record should keep node-level derivations and supplied premises in `derivations.json` or in a separate reconstruction file.
- Whether the front matter, terminology table and distinctions should become nodes.

- MVP decisions: slice first (rec. Part VI, points 53–65); first adapter logic (rec. intuitionistic first-order); depth of owner review (rec. part by part); extension E2 inside or after MVP (rec. after).
- Contract extensions E1–E3 (degrees of support, defeasible grounds, obligation) not formalized.
- Contract untested on Agda 2.8.
- Precedents survey not folded into the Thesis's Terms column.
- Whether Thesis needs to answer Bartley's fideism objection.
