{-# OPTIONS --safe --without-K #-}

------------------------------------------------------------------------
-- The engine's core, as three nested layers.
--
--   Outer  : Agda itself (dependent type theory). It is the namespace in
--            which everything below is defined. No axiom is added to it.
--   Middle : one form, `Logic`: statements, worlds, and "holds in".
--   Inner  : two fillings of that form, `Plain` and `Rules`.
--
-- Method (the owner's rule): be as unopinionated as possible, declare
-- every opinionated choice in public, and never keep two separate things
-- when one is only an instance of the other. Each opinionated choice is
-- marked "OPINION n" at the place where it is made.
------------------------------------------------------------------------

module Core where

open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Nat      using (Nat; zero; suc; _+_; _*_; _-_; _==_; _<_; div-helper)
open import Agda.Builtin.Bool     using (Bool; true; false)
open import Agda.Builtin.List     using (List; []; _∷_)
open import Agda.Builtin.String   using (String)

------------------------------------------------------------------------
-- Small tools (nothing here is about reasoning)

data ⊥ : Set where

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

all : {A : Set} → (A → Bool) → List A → Bool
all p []       = true
all p (x ∷ xs) = p x and all p xs

member : Nat → List Nat → Bool
member n []       = false
member n (m ∷ ms) = (n == m) or member n ms

and-fst : ∀ {a b} → a and b ≡ true → a ≡ true
and-fst {true} _ = refl

and-snd : ∀ {a b} → a and b ≡ true → b ≡ true
and-snd {true} p = p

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
-- MIDDLE LAYER: the form every inner logic fills in.

-- OPINION 1 (two values): in a given world, a statement either holds or
-- does not; `holds` answers with a Bool. This binds the inner logics
-- only. The outer layer still assumes no such thing about its claims.

record Logic : Set₁ where
  field
    Statement : Set
    World     : Set
    holds     : World → Statement → Bool

module About (L : Logic) where
  open Logic L

  -- The reasons force the point: every world with all the reasons has
  -- the point too.
  Forces : List Statement → Statement → Set
  Forces reasons point =
    (w : World) → all (holds w) reasons ≡ true → holds w point ≡ true

  -- "Same meaning" is not a new notion: each forces the other.
  SameMeaning : Statement → Statement → Set
  SameMeaning a b = Forces (a ∷ []) b × Forces (b ∷ []) a

  -- The total weight of the worlds that pass a test.
  weight : (World → Bool) → List (World × Nat) → Nat
  weight t []             = 0
  weight t ((w , n) ∷ ws) = if t w then n + weight t ws else weight t ws

  -- The join between proof and faith, proved for any weights whatever:
  -- a forced point weighs at least as much as its reasons together.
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
-- INNER LOGIC A: exact statements (first-order logic).

module Plain where

  data Term : Set where
    var  : Nat → Term        -- 0 is the nearest enclosing `every`
    name : Nat → Term

  data Statement : Set where
    fact  : Nat → List Term → Statement
    neg   : Statement → Statement
    both  : Statement → Statement → Statement
    every : Statement → Statement

  -- Defined from the above, not separate.
  implies either : Statement → Statement → Statement
  implies a b = neg (both a (neg b))
  either  a b = neg (both (neg a) (neg b))

  some : Statement → Statement
  some a = neg (every (neg a))

  contradiction : Statement
  contradiction = both (fact 0 []) (neg (fact 0 []))

  -- OPINION 2 (finite worlds): each world has finitely many things, at
  -- least one, numbered 0 to `last`. There is no limit on how many. A
  -- name stands for the same number in every world.
  record World : Set where
    constructor world
    field
      last : Nat
      true-of : Nat → List Nat → Bool
  open World

  things : Nat → Nat → List Nat
  things k zero    = k ∷ []
  things k (suc n) = k ∷ things (suc k) n

  look : List Nat → Nat → Nat
  look []       _       = 0
  look (x ∷ _)  zero    = x
  look (_ ∷ xs) (suc n) = look xs n

  value : List Nat → Term → Nat
  value env (var n)  = look env n
  value env (name n) = n

  holds-in : World → List Nat → Statement → Bool
  holds-every : World → List Nat → Statement → List Nat → Bool
  holds-in w env (fact p ts) = true-of w p (map (value env) ts)
  holds-in w env (neg a)     = not (holds-in w env a)
  holds-in w env (both a b)  = holds-in w env a and holds-in w env b
  holds-in w env (every a)   = holds-every w env a (things 0 (last w))
  holds-every w env a []       = true
  holds-every w env a (x ∷ xs) = holds-in w (x ∷ env) a and holds-every w env a xs

  logic : Logic
  logic = record { Statement = Statement ; World = World ; holds = λ w → holds-in w [] }

  open About logic public

  -- "Either a or not a" holds in every world of this inner logic. It
  -- follows from OPINION 1; the outer layer gains no axiom from it.
  two-valued : ∀ a w → holds-in w [] (either a (neg a)) ≡ true
  two-valued a w with holds-in w [] a
  ... | true  = refl
  ... | false = refl

------------------------------------------------------------------------
-- INNER LOGIC B: weighted rules. `meaning` ties each dot's number to
-- its exact statement in logic A.

module Rules (meaning : Nat → Plain.Statement) where

  -- What a rule rests on. A range is in whole percent. A rule can claim
  -- to be proved only by carrying the proof, and then has no range to
  -- choose: it is 100 to 100.
  data Ground (reasons : List Nat) (point : Nat) : Set where
    declared stored : (low high : Nat) (who-or-what : String) → Ground reasons point
    proved          : Plain.Forces (map meaning reasons) (meaning point) → Ground reasons point

  -- The one building block of the map. Not separate notions:
  --   starting faith : a rule with no reasons
  --   forces / lifts : a proved rule / any other rule
  --   rivals         : two rules with the same point
  --   clash          : a rule whose point is `absurd`
  --   no idea        : the range 0 to 100
  --   indisputable   : the range 100 to 100
  record Rule : Set where
    constructor rule
    field
      reasons : List Nat
      point   : Nat
      ground  : Ground reasons point
  open Rule

  absurd : Nat
  absurd = 0

  low high : Rule → Nat
  low  (rule _ _ (declared l _ _)) = l
  low  (rule _ _ (stored l _ _))   = l
  low  (rule _ _ (proved _))       = 100
  high (rule _ _ (declared _ h _)) = h
  high (rule _ _ (stored _ h _))   = h
  high (rule _ _ (proved _))       = 100

  -- A world is the list of rules that work in it.
  -- OPINION 3 (nothing from nothing): a statement holds in a world only
  -- if working rules reach it starting from rules with no reasons. So a
  -- circle earns nothing by itself, and "other causes" must be written
  -- down as a rule.
  -- OPINION 4 (no "because not"): a reason is always that something
  -- holds, never that something was not reached.
  step : List Rule → List Nat → List Nat
  step []       known = []
  step (r ∷ rs) known =
    if all (λ s → member s known) (reasons r) then point r ∷ step rs known else step rs known

  repeat : List Rule → List Rule → List Nat → List Nat
  repeat []       w known = known
  repeat (_ ∷ rs) w known = repeat rs w (step w known)

  logic : Logic
  logic = record { Statement = Nat ; World = List Rule
                 ; holds = λ w s → member s (repeat w w []) }

  open Logic logic using (holds)
  open About logic using (weight)

  -- OPINION 5 (independence): rules work or fail independently of each
  -- other, so weights multiply. Any dependence must be drawn as a rule.
  worlds : List (Rule × Nat) → List (List Rule × Nat)
  worlds []             = ([] , 1) ∷ []
  worlds ((r , p) ∷ rs) = works p (worlds rs) ++ fails p (worlds rs)
    where
      works fails : Nat → List (List Rule × Nat) → List (List Rule × Nat)
      works p ws = if p == 0 then [] else map (λ x → (r ∷ fst x) , (p * snd x)) ws
      fails p ws = if p == 100 then [] else map (λ x → fst x , ((100 - p) * snd x)) ws

  -- Every way of setting each rule to its low or its high end. (That the
  -- extremes are found at the ends is a known fact, used here, not proved.)
  settings : List Rule → List (List (Rule × Nat))
  settings []       = [] ∷ []
  settings (r ∷ rs) =
    if low r == high r then at (low r) else (at (low r) ++ at (high r))
    where at : Nat → List (List (Rule × Nat))
          at p = map (λ s → (r , p) ∷ s) (settings rs)

  -- OPINION 6 (learning): learning something means discarding the worlds
  -- where it does not hold. Worlds that reach `absurd` are discarded too.
  possible : List Nat → List Rule → Bool
  possible seen w = not (holds w absurd) and all (holds w) seen

  share : List Nat → Nat → List (Rule × Nat) → Nat × Nat
  share seen s setting =
      weight (λ w → possible seen w and holds w s) (worlds setting)
    , weight (possible seen) (worlds setting)

  -- The answer: the lowest and highest faith over all settings, in
  -- thousandths, rounded outwards; or `impossible` if no world is left.
  data Verdict : Set where
    impossible : Verdict
    from_to_   : Nat → Nat → Verdict

  down up : Nat → Nat → Nat
  down n zero    = 0
  down n (suc d) = div-helper 0 d (1000 * n) d
  up n zero      = 0
  up n (suc d)   = div-helper 0 d (1000 * n + d) d

  widen : Nat × Nat → Verdict → Verdict
  widen (n , zero)  v             = v
  widen (n , suc d) impossible    = from down n (suc d) to up n (suc d)
  widen (n , suc d) (from l to h) =
    from (if down n (suc d) < l then down n (suc d) else l)
    to   (if h < up n (suc d) then up n (suc d) else h)

  collect : List (Nat × Nat) → Verdict
  collect []       = impossible
  collect (x ∷ xs) = widen x (collect xs)

  faith : List Rule → List Nat → Nat → Verdict
  faith rules seen s = collect (map (share seen s) (settings rules))

  -- When `absurd` is reached: the positions of the rules whose removal
  -- would stop it. (Complete only when there is a single clash.)
  culprits : List Rule → List Nat
  culprits rules = go 0 [] rules
    where
      go : Nat → List Rule → List Rule → List Nat
      go n before []          = []
      go n before (r ∷ after) =
        if holds (before ++ after) absurd
        then go (suc n) (before ++ (r ∷ [])) after
        else n ∷ go (suc n) (before ++ (r ∷ [])) after
