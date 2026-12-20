# Logchains

A **logchain** is an argument written as a chain of numbered points, stored in the record format below. Each logchain has its own folder.

| Folder | Source | Files |
|---|---|---|
| [holonic-practical-reasoning](holonic-practical-reasoning/) | [tests/samples/holonic-practical-reasoning-chain.md](../tests/samples/holonic-practical-reasoning-chain.md) | `derivations.json` (written by hand), `record.json` (generated) |

## Commands

Run from `tools/logchain/`:

```sh
S=../../tests/samples/holonic-practical-reasoning-chain.md
L=../../logchains/holonic-practical-reasoning
python3 ingest.py $S $L/derivations.json $L/record.json   # build the record
python3 check.py  $L/record.json $S                       # check it keeps everything
python3 render.py $L/record.json out.md                   # rebuild the markdown from the record alone
```

## Record format `logchain/0.1`

- `source`: path, SHA-256 and size of the markdown it was built from.
- `nodes`: one per sentence of each numbered point. `P12.0` is the bold headline of point 12; `P12.1`, `P12.2` and so on are the body sentences. `sphere` and `kind` are `null` until classified.
- `derivations`: premises (points) → conclusion (a point), with `kind` (strict, defeasible, analogical or motivational), `by` (`author` when the text has a connective, quoted in `cue`, or `reconstruction` when the link was supplied), an optional `note`, and `status` (`open` until checked).
- `chunks`: the ten Parts, each listing its points.
- `layout`: the order of the document, plus everything that is not a numbered point (title, front matter, the terminology table, references), kept verbatim. This is what lets the record rebuild the source byte for byte.
