{-# OPTIONS --safe --without-K #-}

------------------------------------------------------------------------
-- The owner's rain example, passed through all three layers of Core.
-- Every `refl` below is a test: Agda computes the left side and rejects
-- the file if it differs from the right side.
-- The starting ranges are made up for the test.
------------------------------------------------------------------------

module Rain where

open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Nat      using (Nat; zero; suc)
open import Agda.Builtin.Bool     using (Bool; true; false)
open import Agda.Builtin.List     using (List; []; _∷_)
open import Core

------------------------------------------------------------------------
-- Exact statements. Things are days; day 0 is today.

open Plain using (Statement; fact; neg; every; implies; var; name; contradiction; Forces; world; SameMeaning)

rained cleaned wet-on : Plain.Term → Statement
rained  d = fact 1 (d ∷ [])
cleaned d = fact 2 (d ∷ [])
wet-on  d = fact 3 (d ∷ [])

today : Plain.Term
today = name 0

rain cleaner wet dry rain-wets cleaner-wets : Nat
rain = 1 ; cleaner = 2 ; wet = 3 ; dry = 4 ; rain-wets = 5 ; cleaner-wets = 6

meaning : Nat → Statement
meaning 1 = rained today
meaning 2 = cleaned today
meaning 3 = wet-on today
meaning 4 = neg (wet-on today)
meaning 5 = every (implies (rained (var 0)) (wet-on (var 0)))
meaning 6 = every (implies (cleaned (var 0)) (wet-on (var 0)))
meaning _ = contradiction

------------------------------------------------------------------------
-- Proofs about them.

use : ∀ {a b} → a ≡ true → not (a and not b) ≡ true → b ≡ true
use {true} {true} _ _ = refl

from-every : ∀ p q → Forces (fact p (today ∷ []) ∷ every (implies (fact p (var 0 ∷ [])) (fact q (var 0 ∷ []))) ∷ [])
                            (fact q (today ∷ []))
from-every p q (world zero    t) h =
  use {t p (0 ∷ [])} (and-fst h) (and-fst (and-fst (and-snd {t p (0 ∷ [])} h)))
from-every p q (world (suc n) t) h =
  use {t p (0 ∷ [])} (and-fst h) (and-fst (and-fst (and-snd {t p (0 ∷ [])} h)))

rain-forces-wet : Forces (meaning rain ∷ meaning rain-wets ∷ []) (meaning wet)
rain-forces-wet = from-every 1 3

cleaner-forces-wet : Forces (meaning cleaner ∷ meaning cleaner-wets ∷ []) (meaning wet)
cleaner-forces-wet = from-every 2 3

wet-dry-clash : Forces (meaning wet ∷ meaning dry ∷ []) contradiction
wet-dry-clash (world _ t) h with t 3 (0 ∷ [])
wet-dry-clash (world _ t) () | true
wet-dry-clash (world _ t) () | false

-- The road being wet does NOT force that it rained: here is a world
-- with a wet road, the rule, and no rain.
wet-does-not-force-rain : Forces (meaning wet ∷ meaning rain-wets ∷ []) (meaning rain) → ⊥
wet-does-not-force-rain f with f (world 0 only-wet) refl
  where only-wet : Nat → List Nat → Bool
        only-wet 3 _ = true
        only-wet _ _ = false
... | ()

------------------------------------------------------------------------
-- The map.

open Rules meaning

rain-may may-clean other-causes always-r always-c rain⇒wet clean⇒wet clash : Rule
rain-may     = rule [] rain         (stored 20 40 "how often it rains")
may-clean    = rule [] cleaner      (stored 5 15 "how often cleaners pass")
other-causes = rule [] wet          (declared 0 10 "owner: anything else that wets roads")
always-r     = rule [] rain-wets    (stored 100 100 "rain wets roads")
always-c     = rule [] cleaner-wets (stored 100 100 "street cleaners wet roads")
rain⇒wet     = rule (rain ∷ rain-wets ∷ [])       wet    (proved rain-forces-wet)
clean⇒wet    = rule (cleaner ∷ cleaner-wets ∷ []) wet    (proved cleaner-forces-wet)
clash        = rule (wet ∷ dry ∷ [])              absurd (proved wet-dry-clash)

road : List Rule
road = rain-may ∷ may-clean ∷ other-causes ∷ always-r ∷ always-c ∷ rain⇒wet ∷ clean⇒wet ∷ []

-- Before looking, rain is 20 to 40%.
before : faith road [] rain ≡ from 200 to 400
before = refl

-- A wet road lifts rain to 51.5 to 93.1%.
after-wet : faith road (wet ∷ []) rain ≡ from 515 to 931
after-wet = refl

-- The cleaner is a rival: once seen, rain falls back.
after-cleaner : faith road (wet ∷ cleaner ∷ []) rain ≡ from 200 to 400
after-cleaner = refl

-- The same map written in another order gives the same answer.
other-order : faith (clean⇒wet ∷ always-c ∷ rain⇒wet ∷ other-causes ∷ always-r ∷ may-clean ∷ rain-may ∷ [])
                    (wet ∷ []) rain ≡ from 515 to 931
other-order = refl

-- One witness for rain, one for a dry road: weighed, and doubt flows
-- back from the road onto the rain.
saw-rain saw-dry : Rule
saw-rain = rule [] rain (stored 80 95 "a witness saw rain")
saw-dry  = rule [] dry  (stored 60 90 "a witness saw a dry road")

witnesses : faith (saw-rain ∷ saw-dry ∷ other-causes ∷ always-r ∷ rain⇒wet ∷ clash ∷ []) [] rain
          ≡ from 285 to 890
witnesses = refl

-- Two indisputable items that clash: stop, and name them. The culprits
-- are positions 0 (rain), 1 (dry), and the rules joining them; the
-- unrelated cleaner item at position 5 is not named.
sure-rain sure-dry : Rule
sure-rain = rule [] rain (declared 100 100 "certain")
sure-dry  = rule [] dry  (declared 100 100 "certain")

stuck : List Rule
stuck = sure-rain ∷ sure-dry ∷ always-r ∷ rain⇒wet ∷ clash ∷ always-c ∷ []

stops : faith stuck [] wet ≡ impossible
stops = refl

names : culprits stuck ≡ 0 ∷ 1 ∷ 2 ∷ 3 ∷ 4 ∷ []
names = refl

-- A circle with nothing under it earns nothing.
circle : faith ( rule (rain ∷ []) cleaner (declared 100 100 "circle")
               ∷ rule (cleaner ∷ []) rain (declared 100 100 "circle") ∷ []) [] rain
       ≡ from 0 to 0
circle = refl

-- "No idea" learns nothing from a wet road.
no-idea : faith ( rule [] rain (declared 0 100 "no idea")
                ∷ other-causes ∷ always-r ∷ rain⇒wet ∷ []) (wet ∷ []) rain
        ≡ from 0 to 1000
no-idea = refl
