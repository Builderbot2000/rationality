# Does the answer follow a nuance?

The owner's milestone (2026-12-25): the engine passes "a performance criteria in its ability to assess the iteratively added nuances to an argument", starting with "making the argument more complex by introducing factors" to see if it "can still capture the change of shape in its verdict".

So an argument starts small and grows by one remark at a time, such as "there is a roof over this stretch of road". After each remark the engine answers again, and the change is compared with what was expected.

- `ladders.json` holds three arguments with 12, 11 and 12 remarks. For each remark it says which way the low end and the high end should go. That was written down before any reader saw the argument.
- `score.py` compares a run with what was expected.
- `runs/` holds the runs made so far. Those of round 3 hold every call the reader made, so the engine can carry them out again.

```
python tests/nuances/score.py                                        every run
python tests/nuances/score.py tests/nuances/runs/3-garden-party-reader1.json    one run, remark by remark
python tests/nuances/score.py --replay                               round 3 again, on the engine as it is now
```

## What counts as right

**The pass mark (owner, 2026-12-26): 9 in 10 remarks right, on an argument the owner writes.** The owner sends a short argument and about ten remarks, and says which way each should move the answer. Fresh readers then put it in. The engine and the rulebook are not touched between seeing that argument and running it.

A remark is right only if all of these hold. The pass mark is the owner's; these finer checks are Claude's proposal, which the owner has not commented on.

1. Both ends of the range go the way that was written down.
2. A remark with no bearing, or one that only repeats, changes nothing at all.
3. When an objection is taken back, at least 60% of what it cost comes back.
4. The reader did not switch anything off, or read the text again, to get there.
5. There is an answer.

The directions follow published principles for how the strength of an argument should respond to support and attack (Amgoud and Ben-Naim 2018), and the known difference between a reason for the opposite and a reason not to rely on a link (Pollock's *rebutting* and *undercutting*).

## Results, 2026-12-25

The readers were fresh Claude subagents that saw only the engine's tools, its rulebook, and one remark at a time.

| Round | Engine | Argument | Reader 1 | Reader 2 |
|---|---|---|---|---|
| 1 | as first built | the wet road | 8 of 12 | 7 of 12 |
| 2 | an item can be spoken against | the wet road | 11 of 12 | |
| 2 | the same | the early train | 7 of 11 | 6 of 11 |
| 3 | all mends in | the wet road | 11 of 12 | |
| 3 | the same | the early train | 9 of 11 | |
| 3 | the same | **the party in the garden**, new | **11 of 12** | **11 of 12** |

Reader 2 was a smaller model (Claude Sonnet).

**Only the party in the garden is a fair test.** The engine and its rulebook had been mended with the other two arguments, so those show that the mends work and no more.

What was wrong before the mends:

- An exception counted as evidence for the opposite, so a roof over the road also cast doubt on the rain. Readers got round this by switching items off by hand. Direction alone was right in 11 of 12 remarks.
- After about seven remarks on the second argument there was no answer any more.
- A ticket that was forty euros dearer wiped out every reason for the train.

What is still wrong in round 3:

- **"The part of the road under the trees never got wet"** changes nothing. The engine knows no "partly true".
- **"My brother says that he will carry all the food"** won back 40% of what the long way to the kitchen had cost, not 60%. Both readers filed a promise under "what someone was only told", which is backed at 50 to 80%, so the engine did as it was told.
- **"Forty euros more"** and **"the client pays"** change nothing, because in that argument nobody declares how much money counts. That is the engine's rule. The expectation was written down before the rule was put in words, and it was left as it was.

Things to know before relying on these numbers:

- **Changed after seeing results:** check 4 was added after round 1; without it, both readers have 11 of 12 there. Check 3 first asked for the old range back within 5 points. That is stricter than the example commitments allow, since the correction itself is only 80 to 95% sure. By that rule both garden readers have 10 of 12. By direction alone, both have 12 of 12.
- **The rulebook got two clarifications after round 3**: when news also counts for the opposite, and which kind to give what the user passes on from someone else. No reader has used them yet.
- Claude wrote the arguments, the expectations, the rulebook and the example commitments, and the readers were Claude too.
- Only the direction is checked, and how much comes back. Whether 29% is the right size for a drawback is not.
