-- LEGACY (marked 2026-12-22): not part of the current design. See legacy/README.md.
{-# OPTIONS --safe --without-K #-}

------------------------------------------------------------------------
-- A degenerate adapter: one framework, one claim, one ground, and every
-- grounding accepted. It is useless for reasoning (everything holds,
-- including absurdity) and exists only to show that the contract's
-- clauses can be met together, i.e. that the contract is not vacuous.
------------------------------------------------------------------------

module Trivial where

open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.List     using ([])
open import Contract

record ⊤ : Set where
  constructor tt

trivial : Pair
trivial = record
  { Framework = ⊤ ; _≤_ = λ _ _ → ⊤ ; ≤-refl = tt ; ≤-trans = λ _ _ → tt
  ; root = tt ; root-≤ = tt ; shared = λ _ _ → tt
  ; shared-≤ˡ = tt ; shared-≤ʳ = tt ; shared-greatest = λ _ _ → tt
  ; Claim = λ _ → ⊤ ; liftC = λ _ _ → tt
  ; _∧_ = λ _ _ → tt ; _⇒_ = λ _ _ → tt ; absurd = tt ; lift-absurd = λ _ → refl
  ; Ground = λ _ → ⊤ ; _⊢_∶_ = λ _ _ _ → ⊤ ; check = λ _ _ _ → yes tt
  ; liftG = λ _ _ → tt ; stable = λ _ _ → tt
  ; assume = λ _ _ → tt ; assume-ext = tt ; hyp = tt ; hyp-ok = tt
  ; chain = λ _ _ → tt ; chain-ok = λ _ _ → tt
  ; discharge = λ _ → tt ; discharge-ok = λ _ → tt
  ; Assumption = λ _ → ⊤ ; support = λ _ → []
  ; _≺_ = λ _ _ → ⊥ ; ≺-wf = λ _ → acc (λ _ ())
  ; Model = λ _ → ⊤ ; _⊨_ = λ _ _ → ⊤ ; soundness-cited = "none: degenerate adapter"
  ; codeF = λ _ → [] ; codeF-inj = λ _ → refl
  ; codeC = λ _ → [] ; codeC-inj = λ _ → refl
  ; codeG = λ _ → [] ; codeG-inj = λ _ → refl
  }

-- The degenerate pair is, as expected, inconsistent.
trivial-inconsistent : Pair.Inconsistent trivial tt
trivial-inconsistent = tt , tt
