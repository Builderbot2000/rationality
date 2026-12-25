# The rules of the engine, in plain language

> **Reading copy of [`Rules.agda`](Rules.agda).** The Agda file is the authority; if the two ever disagree, the Agda file is right and this one is out of date.
> Translates `Rules.agda` with SHA-256 `cf4277f4b63dd53aa34598dab3fd6d13c0e1e4d91ace42f574f61abb5565996e`.

## What this file does

It says what the engine's two theories mean: exact statements, and degrees of faith. Both are defined inside Agda, a proof checker in which a claim counts only when a proof of it has been built. Nothing is assumed beyond Agda's own rules.

Two faster programs apply these rules in daily use: Z3 decides what is proved, and Ganak counts. The command `python -m engine recount` makes Agda count a map again with the rules in this file.

## Small tools

The file first defines ordinary helpers: "and", "or", "not", pairs, "all of these", "any of these", and "less than or equal". None of them is about reasoning.

## The one form

Both theories fill in the same form. A theory must supply statements, worlds (possible situations), and an answer to "does this statement hold in this world?". From the form alone, the file defines:

- **Forces.** Reasons force a point when every world that has all the reasons also has the point.
- **Same meaning.** Two statements mean the same when each forces the other.
- **Weight.** Give each world a number. The weight of a test is the total of the worlds that pass it.

It then proves one fact: whatever the weights, a forced point weighs at least as much as its reasons together. This is what lets faith pass from reasons to a point.

## First theory: exact statements

This is first-order logic, the everyday logic of "all", "some", "and", "not" and "if". Five pieces are basic: a plain fact about things, "not", "both", "every", and "is the same thing as". The others ("if… then", "either", "some") are defined from those.

A world here has a finite number of things, at least one. It says which facts are true of them and which thing each name stands for. In a world, a statement either holds or does not.

## Second theory: faith

This is probabilistic argumentation. Its pieces are:

- **Item.** Anything a map rests on, such as "a neighbour saw it rain". Here it is just a number.
- **World.** A list of the items that can be relied on.
- **Statement.** Given by the sets of items that prove it. It holds in a world that has at least one of those sets in full.
- **Proof.** A set counts as a proof when its items, read as exact statements, force the point. The file states this condition; deciding it is Z3's work.

Every way for the items to be reliable or not is listed, with its weight. Items are reliable or not independently of each other. An item that cannot be relied on is simply not used; its statement does not become false.

Ways in which a clash holds are thrown out. The count then gives three weights: the ways that prove the point, the ways that prove its opposite, and all the ways that are left. The first divided by the last is the low end of faith. One minus the second divided by the last is the high end.
