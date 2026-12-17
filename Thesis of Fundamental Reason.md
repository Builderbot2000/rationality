# Thesis of Fundamental Reason

**Status:** Thesis complete; foundations chosen on an interim basis (2026-12-17). The practical inquiry that follows has not begun.
**Origin:** Developed in dialogue with Claude on 2026-12-17, starting from the *Holonic Practical Reasoning* document and the *Thesis of Immanent Authority*.
**Method:** Built outward from a minimal starting point. Only what was explicitly declared is included; anything unessential is excluded.

Related:
- *Thesis of Immanent Authority, Absolute Ends, and Material Actuality* (charters project, `references/thesis-of-immanent-authority 2026-10-30.md`)
- *Holonic Practical Reasoning* (`Downloads/holonic-practical-reasoning-chain.md`): a renamed version of immanent authority, worded to fit existing frameworks. It is a candidate account of the practical inquiry this thesis prepares for.
- Meditation 21 (the harnessed refusal), which first used the distinction between semantic and epistemic context.

---

## In plain language

### 1. Starting from nothing
We set aside every belief we already held about the world, about right and wrong, and about how to think. We kept only the borrowed vocabulary of philosophy, since without words we couldn't work at all. The words are tools for building and are not part of what we build.

Starting from nothing was itself a choice: we decided to begin that way. That decision is the first thing in the framework, and we call it the **protonorm**. Because it is a decision about how to proceed, it is a rule we placed on ourselves, not a fact about the world.

### 2. One rule for adding anything
From that first decision came a single rule: **nothing belongs in the framework unless we have deliberately placed it there and said so.** Nothing gets in by habit or assumption, and nothing comes along quietly attached to something else.

### 3. Two kinds of statement
The first thing we placed was a division between two kinds of statement:
- **Commitments:** what we hold ourselves to, such as rules, standards and goals.
- **Beliefs:** what we take to be so.

Every later piece belongs to one side or the other. The point of the division is that a choice should never pass itself off as a fact, and a fact should never be treated as a choice.

### 4. What reasoning is, and what makes it good
- **Reasoning** is forming beliefs while relying on commitments.
- **Good reasoning** is reasoning where those commitments have been stated openly, so nobody mistakes them for beliefs.

Good reasoning is judged by whether it is honest about its grounds, not by whether it is right. Someone can reason well and still be wrong. The test is whether the practice is present at all, not how well it is carried out.

### 5. The requirement, and the discovery that we couldn't meet it
We placed a requirement on ourselves: **we ought to reason well.** "We" just means whoever the requirement is addressed to, so us, the ones doing this.

We also placed a concept of reality, **the true real**: whatever our beliefs are about. Nothing has yet been said about what it contains.

At that point we found we couldn't meet our own requirement. All we had were definitions, and definitions can't tell you anything new about the world. We had nothing to describe the world with and no method for drawing conclusions about it. A requirement that can't be met doesn't yet bind anyone, so the framework had to get the means to meet it.

### 6. Getting the tools
Good reasoning needs two tools, one for each kind of statement:
- **An ontology** for the belief side: a general scheme of what kinds of things there can be and how they relate, like a grammar for describing anything at all.
- **An epistemology** for the commitment side: rules for how beliefs may be formed and revised, which work on whatever the ontology describes.

The ontology must be **as expressive as possible**, so that nothing true is ruled out in advance. It must also be **consistent**, so it never says both yes and no, and **extensible**, so it can grow. The epistemology must be able to work on everything the ontology can express. Neither will ever be complete: we approach completeness without reaching it.

### 7. The tools chosen for now (interim)
- **Ontology:** a **topos**, a structure that describes things purely by how they relate to one another. It isn't tied to any subject.
- **Epistemology:** **dependent type theory**, the topos's own built-in way of reasoning. Since the two are designed as counterparts, they fit together automatically.

This pair adds the fewest unrequested assumptions. In particular, it does not assume that every statement must be either true or false: a statement counts as established only once it has been shown. If a later task needs the stronger, traditional assumption, it can be added, but only by openly declaring it.

### 8. What comes next
Real-world reasoning involves uncertainty, so the practical inquiry will need a way to handle probability. That will sit on top of the chosen pair as an additional layer built from its parts, without changing the foundation. How reasoning proceeds in detail, and how well these tools work, is for that inquiry to find out.

---

## The thesis in formal terms

### Preliminary steps
- **Epoché** (the ancient sceptics, Husserl): every previously held assumption is set aside.
- **Presuppositionless beginning** (Hegel): inquiry starts from nothing assumed, a *methodological* null. Claims are suspended, but the act of positing and the borrowed language remain.
- **Metalanguage** (Tarski): the vocabulary borrowed from established schools for building the framework. It is not part of the framework (the object language), and using a term commits us to nothing from its school. This situation is **Neurath's boat**: the ship is rebuilt at sea, because there is no dry dock to start from.

### Posits

| # | Posit | Sphere | Content | Terms |
|---|---|---|---|---|
| 0 | **Protonorm** | Normative | The methodological null, taken as a choice. | Hegel's *resolve* (*Entschluss*). Closest precedent is Kelsen's *basic norm* (*Grundnorm*), but Kelsen's is presupposed and this one is enacted. The name "protonorm" is also used by Clifford Christians, with different content. |
| 1 | **Rule of placement** | Normative, from 0 | Whatever is to stand in the framework must be declared as a posit. | *Constitutive rule* (Searle). Binding oneself by it is *self-legislation*, or *autonomy* (Kant). |
| 2 | **Separation of the spheres** | Both | The descriptive is posited apart from the normative, creating two spheres. Normative posits are **commitments**, held as binding. Descriptive posits are **beliefs**, held as so. The normative comes first as an act and becomes a sphere once the descriptive is set against it. | *Counterpositing* (Fichte's *Entgegensetzen*). The act becoming a sphere is Hegel's *in itself* → *for itself*. The spheres are *categories*. |
| 3 | **Description of reason** | Descriptive | Reasoning is forming beliefs under commitments. Good reason is reasoning whose commitments are declared. | *Stipulative definition*. |
| 4 | **Requirement** | Normative, from 0 | We ought to practise good reason. | Could not be met at first, so by *ought implies can* (Kant) it did not yet bind. Finding what it needs is a *transcendental argument* for its *conditions of possibility*. |
| 5 | **Agent** | Normative | "We": the one to whom the framework's norms are addressed, with no further properties. | Kelsen's *addressee of a norm*. As a word that points to whoever is speaking, an *indexical*. |
| 6 | **The true real** | Descriptive | That which descriptive posits are about. Nothing is yet said about its contents or its relation to the agent. | |
| 7 | **Conclusion** | Normative | Reasoning should proceed by a procured formal epistemic system operating on a procured formal ontology. Both are therefore necessary. | Conclusion of the transcendental argument. It shows *that* both are needed, not *which* ones, and not that they are *sufficient*. |
| 8 | **Prescription for procurement** | Normative, by authority of the agent | Procure a **maximally expressive, consistent and extensible** ontology for which a **compatible** epistemology exists. This is one prescription about a pair. | Completeness is a *regulative ideal* (Kant), the *ideal limit of inquiry* (Peirce). It can only be approached, partly because of Gödel's incompleteness theorems. |

### Observations
- **All descriptive posits are analytic** (true by definition), none synthetic (Kant). Without a way to practise reason, the descriptive sphere could hold only definitions, so everything in the thesis is in effect prescription.
- **The separation is clean.** That values influence which facts we notice is a psychological matter and doesn't blur the difference in kind. Epistemic principles belong to the normative sphere.
- **The ontology is formal, not regional** (Husserl). It concerns "something in general", not any particular field. Particular fields enter later as regional ontologies.
- **Balancing expressiveness against compatibility** cannot be done in the metalanguage, because judging requires the epistemic system not yet procured. Instead the pair was taken from established theory, with the agent consenting to rely on authority for pragmatic reasons.

---

## Interim foundations

**Choice:** intuitionistic dependent type theory as the epistemology, with a topos as its ontology (its model). Further axioms are added only by explicit declaration, when the practical inquiry needs them:
- the **law of excluded middle** and the **axiom of choice**, needed for classical probability and measure theory;
- possibly **univalence**, which would move to homotopy type theory and an ∞-topos.

**Probability layer:** the probabilistic epistemology is an **object logic** defined within the fundamental pair, which acts as the **logical framework** (as in the Edinburgh Logical Framework). Precedents: Crane's probability operator in Martin-Löf and homotopy type theory, and probabilities as truth values in a topos (Heunen, Landsman, Spitters).

### Weighing the finalists

| Criterion | ZFC with first-order logic | Dependent type theory, modelled by a topos (chosen) | Homotopy type theory |
|---|---|---|---|
| Expressiveness | Roughly equal (largely mutually interpretable) | Roughly equal | Slightly ahead: sameness of structure is expressed natively |
| Consistency | Best record (about a century) | Strong | Weakest: shown relative to a stronger base* |
| Extensibility | Good: stronger axioms | Best fit with the method: each extension is a named, declared axiom | Good |
| Compatibility | Good: ZFC is a theory written in first-order logic | Good: proofs are objects inside the ontology | Good |
| Clean separation | Most obvious | Holds when drawn carefully: rules are normative, types and terms descriptive | Same as type theory |
| Minimality | Posits nobody declared: e.g. whether 2 is a member of 3 is decided by encoding (Benacerraf 1965) | Most minimal: structural, and excluded middle is not assumed | Minimal, but univalence is a strong added axiom |
| Authority and probability | Most mature: full measure theory | Matured through declared classical extensions (as in Lean's mathlib*) | Least mature |

\* From memory; not verified in session.

**Deciding factor:** minimality. Type theory avoids undeclared posits and treats classical logic as an optional extension, which is the protonorm applied to logic. **Confidence:** moderate. ZFC remains defensible, and would be the better choice if the practical inquiry were weighted above the minimality of the thesis.

**Other candidates considered and set aside:**
- Church's simple type theory: classical, and complete only under Henkin's semantics.
- Zalta's object theory: very expressive, but its consistency has needed repeated patching.
- Leśniewski's systems: the most minimal, but little developed.
- Applied upper ontologies (BFO, DOLCE) over Common Logic or OWL: regional, and deliberately limited in expressiveness.
- Institution theory and DOL: a framework for *relating* logics, not a foundation. Kept in reserve for the practical inquiry and the holonic model.

### Known limits
- Any formal system captures only **structure**, meaning how things relate. This holds for every candidate, not just the topos.
- Consistency of any of these foundations can be shown only *relative* to another system (Gödel).
- No single topos or type theory should be treated as *the* universe of mathematics. This fits treating the pair as procured, interim and asymptotic.

---

## Open

- **How reasoning proceeds in detail:** answered in principle (an epistemic system working on an ontology), left to the practical inquiry in practice.
- **Constitutive rules:** whether some rules, such as non-contradiction, are constitutive of reasoning and so not optional. If they are, immanent authority would cover ends and most principles, but not the bare form of reason. Raised, not settled.
- **Testing the interim foundations** against real use, and declaring classical extensions when needed.
- **The probability layer:** which probabilistic object logic to build, and how.
- **Selection in general:** what grounds there are for preferring one ontology or epistemology over another. It was answered here by declared choice and appeal to authority, not by proof.

---

## Sources consulted (2026-12-17)

- [IEP: Foundations of Mathematics](https://iep.utm.edu/fomath/)
- [Awodey, Regensburg lectures (type theory and toposes)](https://www.andrew.cmu.edu/user/awodey/regensburg/Lecture3.pdf)
- [Constructivist and structuralist foundations (arXiv 1201.6272)](https://arxiv.org/pdf/1201.6272)
- [One mathematic(s) or many? (arXiv 2301.08131)](https://arxiv.org/pdf/2301.08131)
- [Homotopy type theory: the logic of space (arXiv 1703.03007)](https://arxiv.org/pdf/1703.03007)
- [Abstract object theory](https://en.wikipedia.org/wiki/Abstract_object_theory)
- [OMG: Distributed Ontology, Model, and Specification Language](https://www.omg.org/dol/)
- [Spivak and Kent, Ologs](https://arxiv.org/abs/1102.1889)
- [ISO/IEC 21838 (top-level ontologies)](https://en.wikipedia.org/wiki/ISO/IEC_21838)
- [Husserl's ontology (ontology.co)](https://ontology.co/husserle.htm)
- [Logical framework](https://en.wikipedia.com/wiki/Logical_framework)
- [Harper, Honsell and Plotkin, A Framework for Defining Logics](https://homepages.inf.ed.ac.uk/gdp/publications/Framework_Def_Log.pdf)
- [Lindström's theorem](https://EN.wikipedia.com/wiki/Lindstr%C3%B6m%27s_theorem)
- [nLab: William Lawvere](https://ncatlab.org/nlab/show/William+Lawvere)
- [Stanford Encyclopedia: Leśniewski](https://plato.stanford.edu/archives/win2013/entries/lesniewski/)
- [Stanford Encyclopedia: Church's type theory](https://plato.stanford.edu/archives/win2024/entries/type-theory-church/)
- [Crane, Logic of Probability and Conjecture](https://philarchive.org/archive/CRALOP)
- [Classical and quantum probabilities as truth values (arXiv 1102.2213)](https://arxiv.org/pdf/1102.2213)
- [A type theory for probabilistic and Bayesian reasoning (arXiv 1511.09230)](https://arxiv.org/pdf/1511.09230)

Other references were given from memory: Neurath, Tarski, Carnap, Quine, Kelsen, Searle, Fichte, Kant, Hegel, Peirce, Gödel, Benacerraf (1965), Goodman and Rawls (reflective equilibrium), Spencer-Brown, and Shulman on ∞-toposes.
