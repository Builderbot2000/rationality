# Spec

Claude's detailed record. The owner reads [DECLARATION.md](DECLARATION.md) instead.

## Briefing

*Rewritten 2026-12-20. No milestone has closed yet.*

- Thesis merged on `main`. Pair contract in Agda (PR 1, open). Sample logchain stored (PR 2, open; merged into this branch).
- **Milestone 1 (owner, 2026-12-20):** the sample logchain stored in our data format with its full meaning: someone reading only the stored state can rebuild the same arguments in their own words. Claims are atomic. This is stage A of the MVP spec (S1 to S5) for the whole chain. A detour that invented a separate "semantic kernel" format was reverted at the owner's request.
- **Milestone 1 status: closed 2026-12-20 by delegation.** The owner found the review page too long to read and delegated S5 to Claude's judgment; the reconstruction has not been inspected by the owner. Treat the 164 supplied links as Claude's reading, open to revision.
- **Built:** `check.py` passes: the source rebuilds byte for byte; 335 sentences, 404 claims (2 supplied premises), 197 derivations (33 stated in the text, 164 supplied by reconstruction), no claim rests on itself. Review page: `logchains/holonic-practical-reasoning/review.md`.
- **Primitives (2026-12-20):** the owner found the 404-claim record "a blowup of too much info" and asked for primitives. `logchains/holonic-practical-reasoning/primitives.md` reduces the chain to 5 terms, 6 posits, 1 rule and 8 consequences, each mapped to its points. It is hand-written and not yet part of the record format or the skill; whether it becomes the top layer of stage A is open.
- **Declared gaps:** sub-argument chunks inside Parts are not built (only Parts). Gaps in defeasible steps are not yet written out as supplied premises (that is S13). The terminology table and references are kept verbatim, not as claims. Storage is JSON, not nanopublications (S18). One kind, `norm`, was added to the S3 list.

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
| Primitives page | The chain reduced to primitives, mapped to points (Claude's generalization) | `logchains/holonic-practical-reasoning/primitives.md` |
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
