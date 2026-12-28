# How often is a reading right?

Reading a text into exact statements is the one part of the engine that an AI does. This folder measures it.

- `cases.json` holds 18 short texts. Each has its right answer: the point, the reasons, and what the writer grants against the point. Four are the owner's own prose, the rest are made up for the test. The answers were written before anyone read the texts, apart from the changes named below.
- `score.py` compares a reading with its answer by fixed rules.
- `recorded/` holds the readings made so far. The engine can carry them out again.

```
python tests/readings/score.py tests/readings/recorded/*.json
```

## Run a new reader

Any AI app that speaks MCP can be the reader. The recorded ones were all Claude, so a reader from another company would add something new.

1. For each reader, make a new store and take in the `text` of each case. Keep the rest of `cases.json` away from the reader, because it holds the answers.
2. Start a fresh session that has only the engine's tools ([how to connect an app](../../engine/README.md#let-your-ai-app-read-for-it)). An agent that can hand work to helpers can start one helper for each reader. Otherwise start the sessions by hand.
3. Ask it to read the rules with `reading_rules`, and then to record a reading of every unread text.
4. Score the store: `python tests/readings/score.py STORE.db`.
5. Add the result below, with the name of the model.

## Results, 2026-12-25

The readers were fresh Claude subagents (the owner, 2026-12-25: "You can use your subagents as the reader"). Each saw only the engine's own tools and rulebook, over the same connection that an AI app uses.

| Round | Readers | Texts each | Right in every check | What went wrong |
|---|---|---|---|---|
| 1 | 3 | 10 | 27 of 30 | All three lost the "but" in one text: what the writer grants against the point had no place to go |
| 2 | 2 | 10, of which 5 new | 16 of 20 | Two texts, both readers: a writer who answers an objection was made to contradict themselves |
| 3 | 1 | 5, of which 3 new | 5 of 5 | |

The engine and the rulebook were changed after each round to mend what went wrong, so the rounds are not one score.

Things to know before relying on these numbers:

- **Changed after the readers were done:** in round 1 there was no way yet to record what the writer grants against the point, so the three misses there are the engine's fault, not the readers'. The check that an answered objection is recorded as answered was added because of round 2. Without it, round 2 has 20 of 20. In round 3 the text `hill` first had one right answer; the reader gave another that is just as good, and now both count. By the first answer, round 3 has 4 of 5.
- **The score does not compare exact forms**, because each reader picks their own words. Those were compared with the texts by hand. In round 1 all three readers turned "we should not" into the weaker "it is not so that we should"; after the rulebook named that mistake, nobody made it. Some narrowing remains, such as "a representation" becoming "a representation that our protocols provide".
- **Not tried by a fresh reader:** the last change to the rulebook, that a mere drawback is recorded without a link that the writer would deny.
- **The answers were written by Claude, and the readers were Claude too.** Nobody else has checked the answers.
- The texts are short. Long texts and other AI apps have not been tried.

## How far do readers agree on the degree of faith?

With the same example commitments, two readers of one text got the same range in 8 of the 10 texts of round 2. They differ where one adds more unsaid reasons than the other: each added reason lowers the bottom end.
