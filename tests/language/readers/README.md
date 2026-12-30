# Do separate readers draw the same graph?

Tested on 2026-12-30, at the owner's request. Each reader was a fresh AI agent that saw only the text, the question and the [guide](../../../language/reading.md). Another fresh agent judged which claims say the same, without knowing who wrote them. `measure.py` counts how far the graphs agree.

## Second test: the guide of today against the guide before it

Two texts no reader had drawn before, each read with both guides by Claude Opus and Claude Sonnet:

- **Part IV** of the [sample chain](../../samples/holonic-practical-reasoning-chain.md), points 36 to 44
- **Mill**, a passage of 368 words from [On Liberty](mill/text.txt), 1859

| Opus and Sonnet | Part IV, old guide | Part IV, new guide | Mill, old guide | Mill, new guide |
|---|---|---|---|---|
| Steps the other reader drew the same | 2 of 14, 2 of 9 | **9 of 12, 9 of 12** | 2 of 14, 2 of 11 | **4 of 7, 4 of 6** |
| Claims the other reader made too | 14 of 25, 14 of 27 | 27 of 31, 27 of 32 | 6 of 16, 6 of 15 | 11 of 17, 11 of 16 |
| The same or nearly the same | 23 of 25, 24 of 27 | 31 of 31, 32 of 32 | 16 of 16, 14 of 15 | 16 of 17, 15 of 16 |

Not counted as steps: "the source says so". With this few readers, the numbers show a direction and are not exact.

- **What made the difference:** a step is drawn only where the text joins two claims, with the words that join them. The earlier guide let readers fill in steps, and each filled in others. So the new graphs also hold fewer steps to the answer, because these texts say little about it.
- **The smallest model does worse.** Claude Haiku, with the new guide, shared 3 of its 8 steps on Part IV and none of its 7 on Mill. It split claims more finely.
- **Where they still part:** what a "hence" points back to, whether a sentence is a reason or a detail, and whether two near wordings are one claim. People who mark arguments for research part there too, and differ more without training: [26 students](https://preview.aclanthology.org/moar-dois/W13-2324.pdf) reached 0.38 on a scale where 1 is full agreement and 0 is chance.
- **Merging now holds on to claims that stand alone.** Fewer steps left most claims without connections, and at first only 4 of 79 pairs that the judge called the same became one. Now having been read in the same passage of the same source counts as a connection. That gives 78 of 78 and 21 of 21, and 36 of 42 instead of 28 in Part I below. This was mended on these very texts, so it still needs a fresh one.
- **One slip in the set-up:** the readers were not told the name of the text, so each made one up. In the files here it is the same name for all, and nothing else is changed. The three pairs that asked about those names are gone from the judges' answers.

## There and back again

Two of these graphs were told in ordinary words by `python -m language words`. A fresh reader (Sonnet), who saw neither the text nor the graph, drew them again from that account. The files are in `there-and-back/`.

| | Part IV | Mill |
|---|---|---|
| Claims that came back word for word | 34 of 34 | 18 of 18 |
| Steps that came back the same | 28 of 28 | 19 of 19 |
| Ranges that came back the same | 34 of 35 | 20 of 20 |
| Added | nothing | nothing |

The missing range is how far the source is trusted. The reader left it out.

## First test

On Parts I and II of the sample chain, with the first guide. All readers were copies of one model. The files are what they wrote, unchanged. The steps are counted again with `measure.py`, which gives one more in Part I than first reported.

| | Part I, points 1 to 13 | Part II, points 17 to 25 |
|---|---|---|
| Readers | 3 | 2 |
| Claims per reader, without the answers | 21 or 22 | 23 or 24 |
| Of these, said the same by another reader | 76 to 82% | 58 to 61% |
| Said the same or nearly the same | 90 to 95% | 83 to 87% |
| Steps from claim to claim that another reader drew the same | 4 to 7 of 21 to 24 | 3 of 21 or 22 |
| Pairs the judge called the same, and that merged with the first version | 3 of 42 | 1 of 14 |
| The same after mending | 28 of 42 | **14 of 14** |

- **The verdicts lean the same way.** All three readers of Part I put "it depends" first, with low ends of 49, 63 and 79%. The two readers of Part II gave 23 to 83% and 8 to 96%.
- **The judge is steady.** A second judge, who sorted all claims of Part I into groups, agreed with all 42 pairs and added 5.
- **That mending was fitted to Part I.** Part II was the fair test of it: matching was frozen before its readers began.

What none of this shows: every reader was an AI from one company, so a person may agree less with them.
