{-# OPTIONS --safe --without-K #-}

------------------------------------------------------------------------
-- The rules of the chosen theories, defined inside type theory.
--
--   One form, `Logic`: statements, worlds, and "holds in".
--   Two fillings of it: `Exact` (first-order logic) and `Faith`
--   (probabilistic argumentation).
--
-- Z3 and Ganak apply these rules quickly. This file says what they mean,
-- and `python -m engine recount` makes Agda count a map again with them.
------------------------------------------------------------------------

module Rules where

open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Nat      using (Nat; zero; suc; _+_; _*_; _-_; _==_)
open import Agda.Builtin.Bool     using (Bool; true; false)
open import Agda.Builtin.List     using (List; []; _∷_)

------------------------------------------------------------------------
-- Small tools (nothing here is about reasoning)

infixr 4 _,_
infixr 2 _×_
record _×_ (A B : Set) : Set where
  constructor _,_
  field
    fst : A
    snd : B
open _×_ public

infixr 6 _and_
_and_ : Bool → Bool → Bool
true  and b = b
false and _ = false

infixr 5 _or_
_or_ : Bool → Bool → Bool
true  or _ = true
false or b = b

not : Bool → Bool
not true  = false
not false = true

infix 1 if_then_else_
if_then_else_ : {A : Set} → Bool → A → A → A
if true  then x else _ = x
if false then _ else y = y

map : {A B : Set} → (A → B) → List A → List B
map f []       = []
map f (x ∷ xs) = f x ∷ map f xs

infixr 5 _++_
_++_ : {A : Set} → List A → List A → List A
[]       ++ ys = ys
(x ∷ xs) ++ ys = x ∷ (xs ++ ys)

all any : {A : Set} → (A → Bool) → List A → Bool
all p []       = true
all p (x ∷ xs) = p x and all p xs
any p []       = false
any p (x ∷ xs) = p x or any p xs

infix 4 _≤_
data _≤_ : Nat → Nat → Set where
  z≤ : ∀ {n} → zero ≤ n
  s≤ : ∀ {m n} → m ≤ n → suc m ≤ suc n

≤-suc : ∀ {m n} → m ≤ n → m ≤ suc n
≤-suc z≤     = z≤
≤-suc (s≤ p) = s≤ (≤-suc p)

≤-more : ∀ {m n} k → m ≤ n → m ≤ k + n
≤-more zero    p = p
≤-more (suc k) p = ≤-suc (≤-more k p)

≤-both : ∀ {m n} k → m ≤ n → k + m ≤ k + n
≤-both zero    p = p
≤-both (suc k) p = s≤ (≤-both k p)

------------------------------------------------------------------------
-- THE FORM that both theories fill in.

record Logic : Set₁ where
  field
    Statement : Set
    World     : Set
    holds     : World → Statement → Bool

module About (L : Logic) where
  open Logic L

  -- Reasons force a point: every world with all the reasons has the point.
  Forces : List Statement → Statement → Set
  Forces reasons point =
    (w : World) → all (holds w) reasons ≡ true → holds w point ≡ true

  -- Same meaning: each forces the other.
  SameMeaning : Statement → Statement → Set
  SameMeaning a b = Forces (a ∷ []) b × Forces (b ∷ []) a

  -- The total weight of the worlds that pass a test.
  weight : (World → Bool) → List (World × Nat) → Nat
  weight t []             = 0
  weight t ((w , n) ∷ ws) = if t w then n + weight t ws else weight t ws

  -- Proved for any weights whatever: a forced point weighs at least as
  -- much as its reasons together.
  faith-passes : ∀ {reasons point} → Forces reasons point →
    ∀ ws → weight (λ w → all (holds w) reasons) ws
         ≤ weight (λ w → holds w point) ws
  faith-passes _ [] = z≤
  faith-passes {rs} {p} f ((w , n) ∷ ws) with all (holds w) rs | holds w p | f w
  ... | true  | true  | _ = ≤-both n (faith-passes {rs} {p} f ws)
  ... | false | true  | _ = ≤-more n (faith-passes {rs} {p} f ws)
  ... | false | false | _ = faith-passes {rs} {p} f ws
  ... | true  | false | g with g refl
  ...   | ()

------------------------------------------------------------------------
-- FIRST FILLING: exact statements (first-order logic).

module Exact where

  data Term : Set where
    var  : Nat → Term          -- 0 is the nearest enclosing `every`
    name : Nat → Term

  data Statement : Set where
    fact  : Nat → List Term → Statement
    neg   : Statement → Statement
    both  : Statement → Statement → Statement
    every : Statement → Statement
    same  : Term → Term → Statement

  -- Defined from the above, not separate.
  implies either : Statement → Statement → Statement
  implies a b = neg (both a (neg b))
  either  a b = neg (both (neg a) (neg b))

  some : Statement → Statement
  some a = neg (every (neg a))

  -- A world has finitely many things, at least one, numbered 0 to `last`.
  -- It says which facts are true and which thing each name stands for.
  record World : Set where
    constructor world
    field
      last    : Nat
      true-of : Nat → List Nat → Bool
      named   : Nat → Nat
  open World

  things : Nat → Nat → List Nat
  things k zero    = k ∷ []
  things k (suc n) = k ∷ things (suc k) n

  look : List Nat → Nat → Nat
  look []       _       = 0
  look (x ∷ _)  zero    = x
  look (_ ∷ xs) (suc n) = look xs n

  value : World → List Nat → Term → Nat
  value w env (var n)  = look env n
  value w env (name n) = named w n

  holds-in : World → List Nat → Statement → Bool
  holds-every : World → List Nat → Statement → List Nat → Bool
  holds-in w env (fact p ts) = true-of w p (map (value w env) ts)
  holds-in w env (neg a)     = not (holds-in w env a)
  holds-in w env (both a b)  = holds-in w env a and holds-in w env b
  holds-in w env (every a)   = holds-every w env a (things 0 (last w))
  holds-in w env (same s t)  = value w env s == value w env t
  holds-every w env a []       = true
  holds-every w env a (x ∷ xs) = holds-in w (x ∷ env) a and holds-every w env a xs

  logic : Logic
  logic = record { Statement = Statement ; World = World ; holds = λ w → holds-in w [] }

------------------------------------------------------------------------
-- SECOND FILLING: faith (probabilistic argumentation).

module Faith where

  -- An item is a number. A world is the list of items that can be relied
  -- on in it. A statement is given by the sets of items that prove it,
  -- and holds in a world that has some such set in full.
  Item ItemSet : Set
  Item    = Nat
  ItemSet = List Item

  has : List Item → Item → Bool
  has w i = any (i ==_) w

  logic : Logic
  logic = record { Statement = List ItemSet ; World = List Item
                 ; holds = λ w sets → any (all (has w)) sets }

  open Logic logic using (holds) public
  open About logic using (weight) public

  -- What makes a set count as a proof: its items, read as exact
  -- statements, force the point. This is what Z3 is asked to decide.
  Proof : (Item → Exact.Statement) → ItemSet → Exact.Statement → Set
  Proof meaning set point = About.Forces Exact.logic (map meaning set) point

  -- Every way for the items to be reliable or not, with its weight. A
  -- chance is a whole number out of `total`. Items are reliable or not
  -- independently of each other. An item that cannot be relied on is not
  -- used; its statement does not become false.
  ways : Nat → List (Item × Nat) → List (List Item × Nat)
  ways total []             = ([] , 1) ∷ []
  ways total ((i , p) ∷ is) =
    map (λ x → (i ∷ fst x) , (p * snd x)) (ways total is) ++
    map (λ x → fst x , ((total - p) * snd x)) (ways total is)

  -- What speaks against relying on an item: a set of items that proves
  -- that it cannot be relied on here.
  Doubt : Set
  Doubt = Item × ItemSet

  keep : (Item → Bool) → List Item → List Item
  keep p []       = []
  keep p (i ∷ is) = if p i then i ∷ keep p is else keep p is

  -- The items of w that no doubt touches, if only the items of s count
  -- as grounds for a doubt.
  untouched : List Doubt → (w s : List Item) → List Item
  untouched ds w s =
    keep (λ i → not (any (λ d → (fst d == i) and all (has s) (snd d)) ds)) w

  -- The items of w that stand. A doubt falls away when one of its own
  -- items does not stand. This is Dung's grounded semantics: begin with
  -- nothing, and keep adding what is defended by what stands already.
  -- Every round but the last adds an item, so as many rounds as there
  -- are items are enough.
  standing : List Doubt → List Item → List Item
  standing ds w = rounds w
    where
      rounds : List Item → List Item
      rounds []      = []
      rounds (_ ∷ n) = untouched ds w (untouched ds w (rounds n))

  -- 1 speaks against 0, so 0 does not stand.
  set-aside : standing ((0 , 1 ∷ []) ∷ []) (0 ∷ 1 ∷ []) ≡ 1 ∷ []
  set-aside = refl

  -- 2 speaks against 1, so 0 stands again.
  back-again : standing ((0 , 1 ∷ []) ∷ (1 , 2 ∷ []) ∷ []) (0 ∷ 1 ∷ 2 ∷ [])
             ≡ 0 ∷ 2 ∷ []
  back-again = refl

  -- 0 and 1 speak against each other, so neither stands.
  in-a-ring : standing ((0 , 1 ∷ []) ∷ (1 , 0 ∷ []) ∷ []) (0 ∷ 1 ∷ []) ≡ []
  in-a-ring = refl

  -- In each way, only the items that stand are used. Ways in which a
  -- clash then holds are thrown out. The answer is three weights: the
  -- ways that prove the point, those that prove its opposite, and all
  -- that are left.
  count : Nat → List Doubt → (clashes proving opposing : List ItemSet) →
          List (Item × Nat) → Nat × (Nat × Nat)
  count total doubts clashes proving opposing chances =
      weight (λ w → possible w and holds w proving) ws
    , (weight (λ w → possible w and holds w opposing) ws
    ,  weight possible ws)
    where
      ws : List (List Item × Nat)
      ws = map (λ x → standing doubts (fst x) , snd x) (ways total chances)
      possible : List Item → Bool
      possible w = not (holds w clashes)
