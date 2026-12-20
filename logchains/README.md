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
python3 kernel.py $L/record.json $L/kernel.lc $L/kernel.md  # attach the semantic kernel and render it without the prose
python3 check.py  $L/record.json $S                       # check it keeps everything (run after kernel.py)
python3 render.py $L/record.json out.md                   # rebuild the markdown from the record alone
```

## Record format `logchain/0.1`

- `source`: path, SHA-256 and size of the markdown it was built from.
- `nodes`: one per sentence of each numbered point. `P12.0` is the bold headline of point 12; `P12.1`, `P12.2` and so on are the body sentences. `sphere` and `kind` are `null` until classified.
- `derivations`: premises (points) → conclusion (a point), with `kind` (strict, defeasible, analogical or motivational), `by` (`author` when the text has a connective, quoted in `cue`, or `reconstruction` when the link was supplied), an optional `note`, and `status` (`open` until checked).
- `chunks`: the ten Parts, each listing its points.
- `layout`: the order of the document, plus everything that is not a numbered point (title, front matter, the terminology table, references), kept verbatim. This is what lets the record rebuild the source byte for byte.

## Semantic kernel (`kernel.lc` → `record.json` under `kernel`)

The kernel is what someone needs to rebuild the same arguments in their own words, without the prose. It is written by hand in `kernel.lc`, one item per line:

- `term ID | author|reconstruction | [sentences]: reading`: the agreed reading of a term.
- `@P53` starts a point. `atom ID sphere/kind | [sentences]: text` is one **atomic claim**, asserting one thing, with the sentences it comes from. Sphere is commitment, belief or commentary.
- `supplied ID sphere/kind: text` is a premise the text leaves unsaid, added by reconstruction.
- `derive PREMISES -> CONCLUSION | kind | author|reconstruction | "cue"`: a step between atoms (or a whole point, for links into parts not yet atomized).
- `rel TYPE FROM TO`: another relation, such as `qualifies` or `parallels`.

`kernel.md` is generated from the record alone, as the reading copy of the kernel. `check.py` confirms that every sentence of a covered point is used by some atom or term, and that every reference resolves.
