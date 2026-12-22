> **LEGACY (marked 2026-12-22). Not part of the current design; do not build on it.** The list of 10 jobs replaced the pair contract on 2026-12-21. The current design is in [DECLARATION.md](../../DECLARATION.md).

# The trivial adapter, in plain language

> **Reading copy of [`Trivial.agda`](Trivial.agda).** The Agda file is the authority; if the two ever disagree, the Agda file is right and this one is out of date.
> Translates `Trivial.agda` with SHA-256 `c01c84d7985a84eaef39bd4c31ca69f07922ac1e469ea0105594ff5f0b50e052`.

## What this file does

It fills in every requirement of the pair contract in the laziest possible way, to show that the requirements don't contradict each other. If they did, no adapter at all could be written.

## How it fills the contract

There is exactly one framework, one claim, one ground, one assumption kind and one model, each an empty placeholder. Every framework extends every other, every grounding is accepted, and the checker always answers yes. The "built from" relation between grounds is empty, so it is trivially well-founded. Every code is the empty sequence, which is still one-to-one because there is only one thing of each kind to encode. Its soundness citation says "none: degenerate adapter".

## What it proves

Only that the contract can be met. Because it accepts everything, including the absurd claim, the file also proves that this pair is **inconsistent**, as expected. It is useless for reasoning and must never be used as a real pair.
