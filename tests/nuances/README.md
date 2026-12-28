# Does the answer follow a nuance?

The owner's milestone (2026-12-25): the engine passes "a performance criteria in its ability to assess the iteratively added nuances to an argument", starting with "making the argument more complex by introducing factors" to see if it "can still capture the change of shape in its verdict".

So an argument starts small and grows by one remark at a time, such as "there is a roof over this stretch of road". After each remark the engine answers again, and the change is compared with what was expected.

- `ladders.json` holds six arguments with 11 to 16 remarks each. For each remark it says which way the low end and the high end should go. That was written down before any reader saw the argument. It also names the type of each remark.
- `score.py` compares a run with what was expected.
- `runs/` holds the runs made so far. Those of rounds 3 and 4 hold every call the reader made, so the engine can carry them out again.

```
python tests/nuances/score.py                                        every run
python tests/nuances/score.py tests/nuances/runs/3-garden-party-reader1.json    one run, remark by remark
python tests/nuances/score.py --replay                               rounds 3 and 4 again, on the engine as it is now
python tests/nuances/score.py --types                                by type of remark
```

## The types of remark

The owner, 2026-12-26: the nuances "need to be fundamentally representative of different types of nuancing circumstance". The first three arguments fell short of that. Their remarks were written first and labelled afterwards, and covered 10 of these 16 types, some of them many times over.

| Type | What the remark does | Example, mostly on the wet road | Known as | Tried before, of 35 |
|---|---|---|---|---|
| `for` | another reason for the point | A street cleaner sprayed the road. | a favourer: Dancy 2004 | 3 |
| `against` | a ground against the point | I have just seen that it is dry. | a disfavourer: Dancy 2004; a rebutting attack: Pollock, ASPIC+ | 4 |
| `backs` | a second source for a reason that is already there | The neighbour saw the rain too. | support for a premise, the mirror image of `denies` | 4 |
| `denies` | a reason is not so | It did not rain. | an undermining attack: ASPIC+ | 1 |
| `switches on` | a condition is met without which the reason would not count | Nothing covers this road. | an enabler: Dancy 2004 | 0 |
| `switches off` | the reason does not count here | There is a roof over it. | a disabler: Dancy 2004; an undercutting attack: Pollock, ASPIC+ | 6 |
| `more` | the reason counts for more here | It poured for hours. | an intensifier or amplifier: Dancy 2004 | 0 |
| `less` | the reason counts for less here | It was only a drizzle. | an attenuator: Dancy 2004 | 0 |
| `turns round` | what spoke for the point speaks against it here | When it rains, a machine comes and dries this road. | a reversal: Dancy 2004 | 0 |
| `ranks` | one of two things matters more than the other | Being there on time matters more to me than money. | a priority between arguments: ASPIC+ | 0 |
| `rival` | something else explains what the reason rests on | (to "the road is wet, so it rained") A cleaner sprayed it. | an alternative attack: Wieten and others 2021; the *rival* of job 5 | 0 |
| `takes back` | an earlier objection does not hold | That roof is over another road. | reinstatement: Dung 1995 | 8 |
| `in part` | the point holds only in part | It is dry under the trees. | a qualifier: Toulmin 1958 | 1 |
| `no longer` | it was so, and the world has changed since | The sun has dried it since. | an update, as opposed to a revision: Katsuno and Mendelzon 1991 | 2 |
| `no bearing` | has nothing to do with it | It was a Tuesday. | the principle of independence: Amgoud and Ben-Naim 2018 | 4 |
| `again` | the same source says the same again | As I said, it rained. | no source of its own; no published name used | 2 |

The list is put together from published ones; no single published list was found that has them all. The backbone is Dancy's account of how a circumstance can change what a reason does ([Weighing Reasons](https://plato.stanford.edu/entries/weighing-reasons/), Stanford Encyclopedia; [a summary of his terms](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/sberker/files/phil250z-meeting8-dancy.pdf)) and the three places where an argument can be attacked in [ASPIC+](https://dspace.library.uu.nl/bitstream/handle/1874/304259/ASPICtutorial.pdf?sequence=1): a premise, a link, the conclusion. The [attack by another explanation](https://webspace.science.uu.nl/~prakk101/pubs/WietenAC21.pdf), taking back, holding in part and [no longer holding](https://arxiv.org/pdf/cs/9903016) come from elsewhere, as named. Choosing and joining them was Claude's work, and so was leaving things out: a reason to set another reason aside ("I promised to look at the price only") moves the answer just as `switches off` does, so it has no type of its own.

Each type has a row in the rulebook, and `tests/engine/test_recorded_nuances.py` puts each into the engine by hand.

## What counts as right

**The pass mark (owner, 2026-12-26): 9 in 10 remarks right.** The owner first picked "on an argument you write", and then told Claude to write that argument too. So Claude wrote `keeping-options-open`: the text is the owner's own, point 9 of the sample chain, and there is one remark for each of the 16 types. With 16 remarks, at least 15 must be right, for each of two fresh readers. The expected moves were recorded before the run, and the engine and the rulebook stay as merged in pull request 11.

That first try did not pass (round 5 below), and the engine was mended with it, so it is no longer a fair test. The second try is a new argument, `later-school-start`, by the same rules: one remark of each type, at least 15 of 16 right for each of two fresh readers, expected moves recorded before the run, engine and rulebook untouched from then until both readers are done.

A remark is right only if all of these hold. The pass mark is the owner's; these finer checks are Claude's proposal, which the owner has not commented on.

1. Both ends of the range go the way that was written down.
2. A remark with no bearing, or one that only repeats, changes nothing at all.
3. When an objection is taken back, at least 60% of what it cost comes back.
4. The reader did not switch anything off, or read the text again, to get there.
5. There is an answer.

The directions follow published principles for how the strength of an argument should respond to support and attack (Amgoud and Ben-Naim 2018), and the known difference between a reason for the opposite and a reason not to rely on a link (Pollock's *rebutting* and *undercutting*).

## Run a new reader

Start each reader as for the [readings](../readings/README.md#run-a-new-reader): a fresh session of any AI app, with only the engine's tools.

1. In a new store, declare the `commitments` of `ladders.json` and those of the argument, and take in its `text`. Keep the file away from the reader, because it holds the expected moves.
2. Ask the reader to read the text, record it and work it out.
3. Give it the remarks (`say`) one at a time, in order. Let it put each one in and work the argument out again before it sees the next.
4. Save the run in `runs/`, in the form of the runs of rounds 3 to 6: the calls, the status and the range after each step. Put the name of the model in `reader`.
5. Score it: `python tests/nuances/score.py tests/nuances/runs/NAME.json`.

## Results, 2026-12-25 and 26

The readers were fresh Claude subagents that saw only the engine's tools, its rulebook, and one remark at a time.

| Round | Engine | Argument | Reader 1 | Reader 2 |
|---|---|---|---|---|
| 1 | as first built | the wet road | 8 of 12 | 7 of 12 |
| 2 | an item can be spoken against | the wet road | 11 of 12 | |
| 2 | the same | the early train | 7 of 11 | 6 of 11 |
| 3 | all mends in | the wet road | 11 of 12 | |
| 3 | the same | the early train | 9 of 11 | |
| 3 | the same | **the party in the garden**, new | **11 of 12** | **11 of 12** |
| 4 | the rulebook has a row for each type | **the neighbours are away**, new | **12 of 12** | **12 of 12** |
| 4 | the same | **the old piano**, new | **12 of 12** | **12 of 12** |
| 5 | the same, as merged in pull request 11 | **keeping options open**, new: first try for the pass mark | **12 of 16** | **15 of 16** |
| 6 | the size limit and one rule mended | **a later start for the school**, new: second try | **16 of 16** | **16 of 16** |

Reader 2 was a smaller model (Claude Sonnet).

**Rounds 1 to 3 on the wet road and the early train are no fair test.** The engine and its rulebook were mended with those two, so they show that the mends work and no more. The other arguments were new to the readers when they were run.

Round 4 covers all 16 types, none of them twice in one argument. The example commitments there include one for what counts only in part, 20 to 50%.

What was wrong before the mends:

- An exception counted as evidence for the opposite, so a roof over the road also cast doubt on the rain. Readers got round this by switching items off by hand. Direction alone was right in 11 of 12 remarks.
- After about seven remarks on the second argument there was no answer any more.
- A ticket that was forty euros dearer wiped out every reason for the train.

What went wrong in round 3:

- **"The part of the road under the trees never got wet"** changed nothing. Since round 4 the rulebook treats such a remark as a ground against the point that counts only in part.
- **"My brother says that he will carry all the food"** won back 40% of what the long way to the kitchen had cost, not 60%. Both readers filed a promise under "what someone was only told", which is backed at 50 to 80%, so the engine did as it was told.
- **"Forty euros more"** and **"the client pays"** change nothing, because in that argument nobody declares how much money counts. That is the engine's rule. The expectation was written down before the rule was put in words, and it was left as it was.

**Round 6 passed the mark.** The expected moves were recorded in commit `731b09a`, and nothing in the engine or the rulebook changed from then until both readers were done.

**Round 5 did not pass.** Two causes, both mended after it:

- **From remark 13 on, reader 1 got no answer** ("not worked out"). The engine could not count that many uncertain items. It now keeps the situations in a decision diagram. The same reading, put in again, gets an answer at every step and has 16 of 16. That does not count as a pass, since it was mended with this very run.
- **"New openings turn up without warning"** changed nothing with reader 2, who wrote the link that backs a reason so that it leaned on the same assumption as the reason itself. The rulebook now says to leave such exceptions out.
- While mending, a test on random cases also found a slip that had been there since the first build: a clash that hangs on another clash could be left out of the count. No recorded answer changes by its mending.

Things to know before relying on these numbers:

- **Changed after seeing results:** check 4 was added after round 1; without it, both readers have 11 of 12 there. Check 3 first asked for the old range back within 5 points. That is stricter than the example commitments allow, since the correction itself is only 80 to 95% sure. By that rule both garden readers have 10 of 12. By direction alone, both have 12 of 12.
- **The rulebook names the 16 types and how to put each in**, with other examples than those in the test. So round 4 shows that readers can tell the types apart and the engine can follow them. It does not show what happens with a remark of a type that is not on the list.
- Claude wrote the arguments, the expectations, the rulebook and the example commitments, and the readers were Claude too.
- **Only the direction is checked, and how much comes back. Sizes are not, and the readers found some odd:**
  - With reader 2 of round 6, "the school is no longer free to set its hours" took the low end from 22.8 to 22.7%. It counts as right, because it went down, but a school that may not decide should fall much further, as it did with reader 1 (22.7 to 1.8%). Reader 2 only took back the earlier "it is free", which had counted as a small extra backing.
  - By the last remark of round 6 hardly anything was left that could fall: 0.1 to 0% at the low end with reader 1.
  - When a ground against the point meets the reasons for it, the engine also comes to doubt facts that nobody disputed. After the low price of the piano was turned round, "it is cheap" fell from 64.8 to 34.7% at the low end. The engine throws out the situations that cannot be, and every fact in them pays.
  - "Matters far more to me than that trouble" won back only part of what the trouble had cost, because the ranking is itself 80 to 95% sure.
  - Both readings of one text can be right and start far apart: the piano began at 82.4% with one reader and 40.9% with the other, who joined the two reasons into one.
