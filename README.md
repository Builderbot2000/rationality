# Rationality

Work on the foundations of good reason: how to reason well without a final authority, starting from a minimal point and adding only what is explicitly declared.

| File | What it is |
|---|---|
| [Thesis of Fundamental Reason.md](<Thesis of Fundamental Reason.md>) | Framework that builds good reason from a minimal starting point, with interim foundations chosen (dependent type theory modelled by a topos). Thesis complete; practical inquiry not yet begun. |
| [contract/Contract.agda](contract/Contract.agda) · [plain-language copy](contract/Contract.md) | The pair contract, stated formally in Agda (safe mode, no library): the eleven clauses any ontology-epistemology pair must meet for the engine to use it. A pair conforms when its adapter inhabits the `Pair` record. |
| [contract/Trivial.agda](contract/Trivial.agda) · [plain-language copy](contract/Trivial.md) | A deliberately degenerate adapter showing the contract's clauses can be met together. Not usable for reasoning. |
| [tests/samples/](tests/samples/) | Reasoning chains kept as fixed samples to run in future tests. |
| [logchains/](logchains/) | Logchains stored in the record format, with the tools that build and check them (`tools/logchain/`). |
