# Legacy

Kept for reference at the owner's request (2026-12-22). **Nothing here is part of the current design. Do not build on it.** The current design is in [DECLARATION.md](../DECLARATION.md), generated from `spec/engine.json`.

| Folder | What it was | What replaced it |
|---|---|---|
| `contract/` | The pair contract: what any pairing of an ontology with an epistemology must provide, in Agda with reading copies (2026-12-18) | The list of 10 jobs (2026-12-21) |
| `logchains/` | The sample reasoning chain stored in the first record format (2026-12-20). 164 of its links are Claude's reading and were never inspected by the owner | No replacement yet. The original text is still current, in [tests/samples](../tests/samples/) |
| `tools/logchain/` | Scripts that build, check and render that format | No replacement yet |
| `skills/formalize-logchain/` | The procedure for that format. Moved out of `.claude/skills/` so that sessions are no longer offered it | No replacement yet |
