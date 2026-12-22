# The engine's core, in plain language

> **Reading copy of [`Core.agda`](Core.agda).** The Agda file is the authority; if the two ever disagree, the Agda file is right and this one is out of date.
> Translates `Core.agda` with SHA-256 `8bb9c24a1603b6c8f5fb214b8b6a1af7b79a821b4e56e6d89840ce0bcf2f39f2`.

## What this file does

It defines the engine's core as three nested layers, like matryoshka dolls. It follows one method: be as unopinionated as possible, declare every opinionated choice in public, and never keep two separate things when one is only an instance of the other.

- **Outer layer: Agda itself.** Agda is a proof checker built on dependent type theory, a rulebook in which a claim counts only when a proof of it has been built. Here it serves as the shared namespace. No assumption is added to it.
- **Middle layer: one form, called a logic.** A logic must supply statements, worlds (possible situations), and an answer to "does this statement hold in this world?".
- **Inner layer: two fillings of that form.** One holds exact statements. The other holds weighted rules.

## Small tools

The file first defines ordinary helpers: "and", "or", "not", lists, pairs, and "less than or equal". None of them is about reasoning.

## The middle layer

From the form alone, the file defines:

- **Forces.** Reasons force a point when every world that has all the reasons also has the point.
- **Same meaning.** Two statements mean the same when each forces the other. This is a use of "forces", not a new idea.
- **Weight.** Give each world a number. The weight of a test is the total of the worlds that pass it.

It then proves one fact, **faith passes**: whatever the weights, a forced point weighs at least as much as its reasons together. This is what joins proof to faith.

## Inner logic A: exact statements

This is first-order logic, the everyday logic of "all", "some", "and", "not" and "if". Only four pieces are basic: a plain fact about things, "not", "both", and "every". The others ("if… then", "either", "some", and a contradiction) are defined from those four.

A world here has a list of numbered things and says which facts are true of them. The file proves that "either a or not a" holds in every such world. That follows from opinion 1 below, inside this logic only.

## Inner logic B: weighted rules

Every dot on the map has a number, and each number is tied to its exact statement in logic A.

The map has **one building block: a rule**. A rule has reasons, a point, and a ground, which is what it rests on. The ground is one of three:

- **declared**, with a low and high percentage and who declared it;
- **stored**, with a low and high percentage and which item it came from;
- **proved**, which must carry an actual proof that the reasons force the point. It has no percentage to choose: it is 100 to 100.

Ideas that used to be separate are now just kinds of rule:

| Idea | What it is |
|---|---|
| Starting faith | A rule with no reasons |
| Forces / lifts | A proved rule / any other rule |
| Rivals | Two rules with the same point |
| Clash | A rule whose point is the absurd statement, number 0 |
| No idea | The range 0 to 100 |
| Indisputable | The range 100 to 100 |

A world in this logic is a list of the rules that happen to work in it. Faith in a statement is the share of weight held by worlds where the statement is reached. The file works this out with every rule at its low or high end, then reports the lowest and highest results in thousandths, rounded outwards. That the extremes lie at the ends is a known fact that the file uses without proving.

If no world is left, the answer is **impossible**. The file can then list the **culprits**: the positions of the rules whose removal would end the clash. That list is complete only when there is a single clash.

## The opinions, declared

1. **Two values.** In a given world a statement holds or it doesn't. This binds the inner logics only.
2. **Finite worlds.** Each world has finitely many things and at least one, with no limit on how many. A name stands for the same number in every world.
3. **Nothing from nothing.** A statement holds only if working rules reach it from rules with no reasons. A circle earns nothing by itself, and "other causes" must be written down as a rule.
4. **No "because not".** A reason is always that something holds, never that something was not reached.
5. **Independence.** Rules work or fail independently, so weights multiply. Any dependence must be drawn as a rule.
6. **Learning.** To learn something is to discard the worlds where it doesn't hold. Worlds that reach the absurd statement are discarded too.
