-- LEGACY (marked 2026-12-22): not part of the current design. See legacy/README.md.
{-# OPTIONS --safe --without-K #-}

------------------------------------------------------------------------
-- The pair contract, stated formally.
--
-- Meta-language: Agda (intuitionistic dependent type theory), safe mode,
-- no library. Every notion used below is defined in this file.
--
-- A "pair" (an ontology with a compatible epistemology) conforms to the
-- contract exactly when an inhabitant of the record type `Pair` exists.
-- An adapter is such an inhabitant; Agda checking it is the proof of
-- conformance.
------------------------------------------------------------------------

module Contract where

open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Nat      using (Nat)
open import Agda.Builtin.List     using (List; []; _∷_)
open import Agda.Builtin.String   using (String)

------------------------------------------------------------------------
-- Minimal prelude (declared here, nothing imported beyond builtins)

data ⊥ : Set where

¬_ : Set → Set
¬ A = A → ⊥

data Dec (A : Set) : Set where
  yes : A   → Dec A
  no  : ¬ A → Dec A

data Maybe (A : Set) : Set where
  nothing : Maybe A
  just    : A → Maybe A

record Σ (A : Set) (B : A → Set) : Set where
  constructor _,_
  field
    fst : A
    snd : B fst
open Σ public

-- Accessibility, for stating that grounding is well-founded.
data Acc {A : Set} (_<_ : A → A → Set) (x : A) : Set where
  acc : (∀ y → y < x → Acc _<_ y) → Acc _<_ x

WellFounded : {A : Set} → (A → A → Set) → Set
WellFounded {A} _<_ = (x : A) → Acc _<_ x

-- Canonical codes: finite sequences of natural numbers.
Code : Set
Code = List Nat

subst : {A : Set} (P : A → Set) {x y : A} → x ≡ y → P x → P y
subst P refl px = px

Injective : {A : Set} → (A → Code) → Set
Injective {A} f = {x y : A} → f x ≡ f y → x ≡ y

------------------------------------------------------------------------
-- The contract

record Pair : Set₁ where
  infix 4 _≤_
  infix 3 _⊢_∶_
  infixr 6 _∧_
  infixr 5 _⇒_

  field
    --------------------------------------------------------------------
    -- Clause 1. Frameworks, ordered by extension, with a root and a
    -- shared part (the greatest framework that both extend).
    Framework : Set
    _≤_       : Framework → Framework → Set      -- F ≤ G : G extends F
    ≤-refl    : ∀ {F} → F ≤ F
    ≤-trans   : ∀ {F G H} → F ≤ G → G ≤ H → F ≤ H
    root      : Framework
    root-≤    : ∀ {F} → root ≤ F
    shared    : Framework → Framework → Framework
    shared-≤ˡ : ∀ {F G} → shared F G ≤ F
    shared-≤ʳ : ∀ {F G} → shared F G ≤ G
    shared-greatest : ∀ {F G H} → H ≤ F → H ≤ G → H ≤ shared F G

    --------------------------------------------------------------------
    -- Clause 2. Claims statable in each framework, preserved by
    -- extension, with "and", "if ... then" and absurdity.
    Claim  : Framework → Set
    liftC  : ∀ {F G} → F ≤ G → Claim F → Claim G
    _∧_    : ∀ {F} → Claim F → Claim F → Claim F
    _⇒_    : ∀ {F} → Claim F → Claim F → Claim F
    absurd : ∀ {F} → Claim F
    lift-absurd : ∀ {F G} (e : F ≤ G) → liftC e (absurd {F}) ≡ absurd {G}

    --------------------------------------------------------------------
    -- Clause 3. Grounds, the grounding judgment, and a checker that
    -- decides it. (Only checking is required, not search.)
    Ground : Framework → Set
    _⊢_∶_  : (F : Framework) → Ground F → Claim F → Set
    check  : (F : Framework) (g : Ground F) (c : Claim F) → Dec (F ⊢ g ∶ c)

    --------------------------------------------------------------------
    -- Clause 4. Stability under extension.
    liftG  : ∀ {F G} → F ≤ G → Ground F → Ground G
    stable : ∀ {F G g c} (e : F ≤ G) → F ⊢ g ∶ c → G ⊢ liftG e g ∶ liftC e c

    --------------------------------------------------------------------
    -- Clause 5. Assuming a claim, chaining, and discharging.
    assume     : (F : Framework) → Claim F → Framework
    assume-ext : ∀ {F a} → F ≤ assume F a
    hyp        : ∀ {F a} → Ground (assume F a)
    hyp-ok     : ∀ {F a} → assume F a ⊢ hyp ∶ liftC assume-ext a

    chain      : ∀ {F a} → Ground F → Ground (assume F a) → Ground F
    chain-ok   : ∀ {F a b g h}
               → F ⊢ g ∶ a
               → assume F a ⊢ h ∶ liftC assume-ext b
               → F ⊢ chain g h ∶ b

    discharge    : ∀ {F a} → Ground (assume F a) → Ground F
    discharge-ok : ∀ {F a b h}
                 → assume F a ⊢ h ∶ liftC assume-ext b
                 → F ⊢ discharge h ∶ (a ⇒ b)

    --------------------------------------------------------------------
    -- Clause 6. Explicit dependency: every ground has a finite support
    -- (the assumptions it uses), and grounding is well-founded.
    Assumption  : Framework → Set
    support     : ∀ {F} → Ground F → List (Assumption F)
    _≺_         : ∀ {F} → Ground F → Ground F → Set   -- "is a sub-ground of"
    ≺-wf        : ∀ {F} → WellFounded (_≺_ {F})

    --------------------------------------------------------------------
    -- Clause 9. Ontology and soundness, declared. The models are named
    -- formally; the soundness claim is cited, not proved, because it
    -- usually lives outside the meta-language.
    Model           : Framework → Set
    _⊨_             : ∀ {F} → Model F → Claim F → Set
    soundness-cited : String

    --------------------------------------------------------------------
    -- Clause 11. Canonical form: injective encodings into codes, so that
    -- equal content has equal code (and hence equal hash).
    codeF     : Framework → Code
    codeF-inj : Injective codeF
    codeC     : ∀ {F} → Claim F → Code
    codeC-inj : ∀ {F} → Injective (codeC {F})
    codeG     : ∀ {F} → Ground F → Code
    codeG-inj : ∀ {F} → Injective (codeG {F})

  ----------------------------------------------------------------------
  -- Derived notions (not fields: they follow from the clauses).

  ¬c_ : ∀ {F} → Claim F → Claim F
  ¬c a = a ⇒ absurd

  -- Clause 8. Inconsistency signal.
  Inconsistent : Framework → Set
  Inconsistent F = Σ (Ground F) (λ g → F ⊢ g ∶ absurd)

  -- Inconsistency spreads to every extension (by clauses 2 and 4).
  inconsistent-up : ∀ {F G} → F ≤ G → Inconsistent F → Inconsistent G
  inconsistent-up {F} {G} e (g , p) =
    liftG e g , subst (λ c → G ⊢ liftG e g ∶ c) (lift-absurd e) (stable e p)

  -- Clause 7. Status. A claim is established in F when a ground of it
  -- is at hand, refuted when a ground of its negation is. Nothing in the
  -- contract forces one or the other, so a claim may stay open.
  Established : (F : Framework) → Claim F → Set
  Established F c = Σ (Ground F) (λ g → F ⊢ g ∶ c)

  Refuted : (F : Framework) → Claim F → Set
  Refuted F c = Established F (¬c c)

------------------------------------------------------------------------
-- Clause 7, continued. The three practical judgments of the holonic
-- chain, read against the frameworks relevant to a decision. The engine
-- assigns them from the record; the contract only fixes their meaning:
--   supported    : established in the shared part of all relevant frameworks
--   conditional  : established in some relevant frameworks, not the shared part
--   undetermined : open in the shared part

data Judgment : Set where
  supported conditional undetermined : Judgment

------------------------------------------------------------------------
-- Clause 10. Translations between frameworks of two pairs, possibly
-- partial; untranslated content is "stranded" (nothing), never lost.

data Kind : Set where
  equivalence interpretation analogy : Kind

record Translation (P Q : Pair) : Set where
  private module P = Pair P
  private module Q = Pair Q
  field
    kind    : Kind
    frame   : P.Framework → Q.Framework
    claim   : ∀ {F} → P.Claim F → Maybe (Q.Claim (frame F))
    ground  : ∀ {F} → P.Ground F → Maybe (Q.Ground (frame F))
    preserves : ∀ {F g c c′ g′}
              → claim {F} c ≡ just c′
              → ground {F} g ≡ just g′
              → P._⊢_∶_ F g c
              → Q._⊢_∶_ (frame F) g′ c′
