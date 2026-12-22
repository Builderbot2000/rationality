> **LEGACY (marked 2026-12-22). Not part of the current design; do not build on it.** The list of 10 jobs replaced the pair contract on 2026-12-21. The current design is in [DECLARATION.md](../../DECLARATION.md).

# The pair contract, in plain language

> **Reading copy of [`Contract.agda`](Contract.agda).** The Agda file is the authority; if the two ever disagree, the Agda file is right and this one is out of date.
> Translates `Contract.agda` with SHA-256 `3eb73cc04b8cd12fbb3b752f4e6cfd73745a44b8c2be0b2cc21913f68995e349`.

## What this file does

It states, precisely, what any pairing of an ontology with an epistemology must provide before the engine can work with it. The thesis fixes that such a pair must exist (posit 8) but treats the current choice as interim, so the engine depends only on this contract, never on a particular pair.

A pair meets the contract when someone writes an **adapter** for it: a concrete filling-in of every requirement below. Agda then checks that adapter. If Agda accepts it, the pair conforms. That check is the proof.

The file is written in Agda's safe mode, with no outside library. Every notion it uses is defined in the file itself, so nothing enters without being declared.

## Groundwork defined first

Before the contract itself, the file defines the small vocabulary it needs:

- **Absurdity**: a statement that can never be shown. "Not A" means "A would lead to absurdity".
- **A decision**: for a question, either a demonstration that the answer is yes, or a demonstration that it is no.
- **An optional value**: either something or nothing. Used for translations, where some things may not carry over.
- **A pair of a thing and evidence about it**: used for "there is a ground, and here is why it works".
- **Well-foundedness**: a relation in which you can't go on stepping backwards forever. Used to rule out circular grounding.
- **Codes**: finite sequences of whole numbers, plus what it means for an encoding to be **one-to-one** (different things never get the same code).
- **Substitution**: if two things are equal, whatever holds of one holds of the other.

## The requirements

The notation `F ⊢ g ∶ c` in the code reads "in framework F, g grounds claim c".

### 1. Frameworks
The pair must supply **frameworks**: bodies of declared assumptions under which judgments are made. It must say when one framework **extends** another (contains all its assumptions and possibly more). Every framework extends itself, and extension carries through chains: if G extends F and H extends G, then H extends F. There must be a **root** framework with no assumptions, which every framework extends. Any two frameworks must have a **shared part**: a framework both extend, and the largest such. If any third framework is extended by both, it is contained in the shared part.

### 2. Claims
For each framework, the pair must supply the **claims** that can be stated in it. A claim statable in a framework can be carried up into any framework that extends it. Claims can be combined with **and** and **if… then**, and there is an **absurd** claim. Carrying the absurd claim up into a larger framework gives the absurd claim there.

### 3. Grounds and checking
The pair must supply **grounds**, the things that can justify claims, and the **grounding judgment** itself: whether, in framework F, ground g grounds claim c. It must also supply a **checker** that, for any framework, ground and claim, decides that question with a definite yes or no. Only checking is required. The pair doesn't have to *find* grounds.

### 4. Stability under extension
Grounds can be carried up into larger frameworks too. If g grounds c in F, then the carried-up g grounds the carried-up c in any framework that extends F. Adding assumptions never breaks a ground already accepted.

### 5. Assuming, chaining and discharging
- **Assuming**: from any framework F and claim a, you can form "F, assuming a", which extends F. In it there is a ground for a: the assumption itself.
- **Chaining**: if g grounds a in F, and h grounds b in "F assuming a", the two combine into a ground of b in F alone.
- **Discharging**: if h grounds b in "F assuming a", then there is a ground of "if a then b" in F.

### 6. Explicit dependency
Every framework has its **assumptions**, and every ground lists the assumptions it actually uses, its **support**, as a finite list. Grounds also have a "built from" relation (one ground is a part of another), and it must be **well-founded**: no ground is built, directly or indirectly, from itself. Circular grounding can't be expressed.

### 9. Ontology and soundness, declared
The pair must name its **models**, what claims are about, for each framework, and what it means for a model to **satisfy** a claim. It must also give a **citation** for its soundness result: the published proof that whatever is grounded holds in every model. The contract records this citation but does not check it, because such proofs usually live outside Agda.

### 11. Canonical form
Every framework, claim and ground must have a **code**, and the encodings must be one-to-one. Equal content always gets the same code, and different content never does, so the record can identify content by its fingerprint.

## What follows from the requirements (proven, not assumed)

- **"Not c"** is defined as "if c then absurdity".
- **8. Inconsistency.** A framework is **inconsistent** when there is a ground of the absurd claim in it. The file *proves* that inconsistency spreads upward: if F is inconsistent, so is every framework that extends F.
- **7. Status.** A claim is **established** in F when there is a ground of it in F, and **refuted** when there is a ground of its negation. Nothing in the contract forces every claim to be one or the other, so a claim can remain **open**. This is deliberate.

## The three practical judgments

The file names the three judgments from the holonic chain. It fixes their meaning; the engine assigns them from the record:

- **Supported**: established in the shared part of every framework relevant to the decision.
- **Conditional**: established in some of the relevant frameworks, but not in their shared part.
- **Undetermined**: open in the shared part.

## 10. Translations

A **translation** goes from one pair to another (or within the same pair). It sends each framework to a framework, and each claim and ground to a claim and ground, **where possible**. Anything that can't be translated comes out as "nothing": it is **stranded** and kept, not lost. A translation must preserve grounding: whenever a claim and its ground both translate, and the original ground worked, the translated ground works for the translated claim.

Each translation is labelled as one of:
- **equivalence**: carries everything over, and back again;
- **interpretation**: carries everything over, one way only;
- **analogy**: carries over only part.

## What the contract leaves out

Who placed something and when, plain-language wording, commentary and references belong to the record layer, not to the contract. The optional extensions (degrees of support, defeasible grounds, obligation and permission, necessity and possibility) are not yet formalized.
