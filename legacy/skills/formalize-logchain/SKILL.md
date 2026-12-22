---
name: formalize-logchain
description: "LEGACY, do not use. Formalize any logchain (a numbered chain of reasoning in markdown) into the rationality repo's record format: MVP spec stage A, S1 to S5."
---

> **LEGACY (marked 2026-12-22). Not part of the current design; do not build on it.** This is the first record format, from 2026-12-20. The list of 10 jobs replaced the plan it belonged to on 2026-12-21. Paths below are the original ones; the files now sit under `legacy/`. The current design is in [DECLARATION.md](../../../DECLARATION.md).

# Formalize a logchain (stage A)

A **logchain** is an argument written as a chain of numbered points. This procedure turns one into a **record**: a single `record.json` in the shared schema (sentences, nodes, derivations, chunks) that keeps the source exactly and states its meaning as atomic claims and links. Someone reading only the record should be able to rebuild the same arguments in their own words.

Translating prose into formal state always takes judgment. Keep all of that judgment in steps S2 to S4, mark every judgment that is yours as `reconstruction`, and never present it as the author's.

The format is described in `logchains/README.md`, and the tools are in `tools/logchain/` (Python 3, standard library only). The first worked example is `logchains/holonic-practical-reasoning/`.

## S1. Ingest (mechanical)

1. Put the source in `tests/samples/<id>.md`, unchanged.
2. Run `python3 tools/logchain/ingest.py tests/samples/<id>.md logchains/<id>/record.json`.
3. `ingest.py` expects points written as `**N. Headline.**  ` followed by body paragraphs, `# Part ... — Title` headings as chunks, an optional opening section, and optional numbered distinctions. If the source is laid out differently, extend `ingest.py` and `render.py` until the record rebuilds the source **byte for byte**. Never edit the source to fit the tool.

## S2. Atomic claims (judgment)

For each unit (point, opening, distinction), add `nodes` to `record.json`:
- One assertion per node. Split conjunctions, lists of separate claims, and "X; Y" sentences. A list of examples of one thing stays one node.
- Keep the author's hedges and modality ("may", "necessarily", "is unlikely to"). Do not strengthen or weaken them.
- Questions become `open-question` nodes. Disclaimers ("this is not a claim that...") become their own `disclaimer` nodes.
- Each node cites the sentence ids it comes from in `sources`. Every sentence must be cited by at least one node.
- IDs are `<unit>.<letter>` (`P12.a`). A premise the text leaves unsaid is `<unit>.s<n>`, has `by: reconstruction`, and cites no sentence.

## S3. Labels (judgment)

- `sphere`: **commitment** (a rule, standard, goal or stipulation held to), **belief** (taken to be so), or **commentary** (remarks about the text, its status or its sources).
- `kind`: definition, stipulation, factual, analogy, hypothesis, disclaimer, reference, open-question, or norm.

## S4. Derivations (judgment)

Add `derivations` linking premises to one conclusion node:
- `by: author` only when the text states the link. Put the connective in `cue`, verbatim ("therefore", "because", "this suggests").
- Every other link is `by: reconstruction`.
- `kind` is **strict** (it must follow), **defeasible** (it supports), **analogical** (it is drawn by comparison), or **motivational** (it motivates a choice or question).
- Premises may be nodes in other units, or a whole point (`P48`) where the support is the point as a whole.
- Add a supplied premise only where a strict step needs one to follow. Gaps in defeasible steps are left for the later gap report (S13).
- `status` stays `open` until a checker accepts the step.

## Check

From `tools/logchain/`, run `python3 check.py ../../logchains/<id>/record.json ../../tests/samples/<id>.md`. It must pass every check: S1 exact rebuild, S2 sentence coverage and sources, S3 labels, S4 references, cues and no cycles. Fix the record, not the checker. Also spot-check that each node's sources are the sentences it actually comes from.

## S5. Review

1. Generate `review.md` with `python3 review.py ../../logchains/<id>/record.json ../../logchains/<id>/review.md` and keep it in the repo.
2. Do not send the owner the whole page. Send a short summary: the counts (claims, supplied premises, links stated in the text, links you supplied) and the **five or fewer** judgments you are least sure of, each in one sentence.
3. If the owner delegates the review, record that in `SPEC.md` ("S5 delegated; reconstruction not inspected by the owner") so a later reader knows the supplied links are your reading.

## Finish

Commit `record.json`, `review.md` and any tool changes on the working branch. Update the Briefing in `SPEC.md` and push.
