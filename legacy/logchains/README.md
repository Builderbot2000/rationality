> **LEGACY (marked 2026-12-22). Not part of the current design; do not build on it.** This is the first record format, from 2026-12-20. The list of 10 jobs replaced the plan it belonged to on 2026-12-21. The current design is in [DECLARATION.md](../../DECLARATION.md).

# Logchains

A **logchain** is an argument written as a chain of numbered points. Each logchain has its own folder holding one store, `record.json`, in the shared schema of the [MVP spec](https://claude.ai/artifact/8fq8wkQtfRyQNeqdkuCcXM) (nodes, derivations, chunks).

| Folder | Source |
|---|---|
| [holonic-practical-reasoning](holonic-practical-reasoning/) | [tests/samples/holonic-practical-reasoning-chain.md](../../tests/samples/holonic-practical-reasoning-chain.md) |

## Record format `logchain/0.2`, by MVP spec stage A

- **S1, ingest:** `source` (path, SHA-256, size), `sentences` (every sentence of every point, `P12.0` being point 12's bold headline, plus `Q.*` for the opening question and `X1.*`–`X6.*` for the important distinctions), `chunks` (the Parts, the opening and the distinctions), and `layout` (everything else, verbatim). Together they rebuild the source byte for byte.
- **S2, nodes:** `nodes` are atomic claims, each asserting one thing, with the `sources` sentences it comes from. `by: reconstruction` marks a premise the text leaves unsaid; it cites no sentence.
- **S3, labels:** each node has a `sphere` (commitment, belief or commentary) and a `kind` (definition, stipulation, factual, analogy, hypothesis, disclaimer, reference, open-question, or norm, which was added for commitments that are neither definitions nor stipulations).
- **S4, derivations:** premises → one conclusion node, with `kind` (strict, defeasible, analogical, motivational), `by` (`author` if the text states the link, with the word that states it in `cue`; `reconstruction` if supplied), and `status: open` until checked. A premise may name a whole point (`P48`).

## Tools (`legacy/tools/logchain/`, Python 3, standard library only)

```sh
S=tests/samples/holonic-practical-reasoning-chain.md
L=legacy/logchains/holonic-practical-reasoning
python3 legacy/tools/logchain/ingest.py $S $L/record.json      # S1: (re)build the source part; keeps nodes and derivations
cd legacy/tools/logchain && python3 check.py ../../../$L/record.json ../../../$S   # checks S1 to S4
python3 review.py ../../../$L/record.json ../../../$L/review.md          # S5: plain-language review page
python3 render.py ../../../$L/record.json out.md                       # rebuild the markdown from the record
```

Nodes and derivations are edited directly in `record.json`.
