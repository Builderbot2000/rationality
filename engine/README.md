# The engine

A machine that takes a text, turns it into exact statements, and says how much faith its point deserves, given what you have openly declared. Fixed rules do everything except the reading, which your own AI app does.

The jobs it does and the reasons behind each choice are in [DESIGN.md](DESIGN.md). It was built for the goal as it stood before 2026-12-28; the project's current design is in [DECLARATION.md](../DECLARATION.md).

## Start it

You need Python 3.10 or newer. From the repository folder:

```
pip install -e .
python -m engine --store my.db load examples/wet-road.json
python -m engine --store my.db page
```

The second line fills a new store with the wet road example. The third opens the page where you operate the machine. Everything stays in the one file `my.db` on your computer.

## Let your AI app read for it

The machine speaks MCP, an open standard for plugging tools into AI apps, so an app on a subscription works. For Claude Code, run this in the repository folder:

```
claude mcp add rationality -- python -m engine --store "$PWD/my.db" joint
```

For Codex, run this in the same folder:

```
codex mcp add rationality -- python -m engine --store "$PWD/my.db" joint
```

For another app, add a server with the command `python`, the arguments `-m engine --store <full path to my.db> joint`, and this folder as the working folder. Then ask the app to read a text with rationality. The page and the app can be open together; they share the same store.

## What it can do

| Command | What it does |
|---|---|
| `page` | Opens the page: see maps, change commitments, add what was seen, switch items off |
| `joint` | Serves the machine to an AI app |
| `load FILE` | Carries out a file of operations, such as those in `examples/` |
| `work-out N` | Works out argument N and prints it |
| `save-page FILE` | Saves all maps as one page for reading, which opens anywhere |
| `recount N` | Lets Agda count argument N again and compares (needs Agda) |

## How to read an answer

- **"72 to 100%"**: the low end is how far the backed reasons prove the point. The high end is how far nothing proves the opposite. So 100% at the top means only that nothing speaks against it.
- **What lies between the two ends is open**: neither proved nor disproved. "2.6 to 100%" means that hardly anything is left that speaks for the point, and that nothing speaks against it. It does not mean "probably".
- **No commitment behind it**: the item is shown but does not count. Until you declare a commitment, every answer is 0 to 100%.
- **Stop**: items you hold as certain (100 to 100%) clash. Both sides are named, and there is no answer until you change one.
- **Not worked out**: the limits were reached. This never means "not proven".

## Which file does which job

| Jobs | File | Uses |
|---|---|---|
| 1 | `machine.py` (`take_in`) | MarkItDown |
| 2, 4 | `joint.py`, with the rulebook `reading.md` | your AI app, over MCP |
| 3, 5, 9 | `exact.py` | Z3 |
| 6 | `machine.py`, `exact.py` | Z3; SQLite's word search only suggests |
| 7 | `machine.py` | the commitments in the store |
| 8, 9, 10 | `faith.py` | dd (decision diagrams), and a small search of our own for the lowest chance |
| all | `store.py`, `page.py`, `page.html` | SQLite |
| the rules themselves | `rules/Rules.agda`, with a plain copy in `rules/Rules.md` | Agda |

## Choices made while building

These were open, and each can be changed.

1. **An item with no commitment behind it has no number at all**, so it cannot count for or against anything. The other option was "any number from 0 to 100%". With that one, a writer merely saying "it rained" raised the top of the wet road answer from 93.1 to 100%.
2. **A commitment can back a whole kind of item**, such as every unsaid reason that the reading adds. Without it, each unsaid reason would need a commitment of its own.
3. **Who said something is the item's source**, not part of the exact statement. "A neighbour saw it rain" is the statement "it rained" with the source "a neighbour".
4. **An argument kept in the store is proved again each time** from its reasons. Its point never becomes a fact of its own, so its doubts travel with it.
5. **A reading is recorded as soon as it passes the fixed checks.** Nobody has to accept it first. Every change is logged with who made it: page, AI app or file.
6. **What a writer grants against their own point has a place of its own.** "The ferry is often late, but the train waits" records the late ferry as speaking against the point, and as answered. It takes something from the point only if it proves the opposite.
7. **What a reading puts in no step counts for nothing**, such as an aside or a repetition. It stays in the rewrite log.
8. **When an observation contradicts the store, the store does not change.** The two are weighed against each other in every answer.
9. **An item can be spoken against as an item**: "item 7 cannot be relied on here". So an exception, such as a roof over the road, sets back the one reason it hits. It is no evidence that the road is dry, and it casts no doubt on the rain. If the exception falls in turn, the reason counts again. This is how the argumentation theory already picked treats such attacks (its *grounded semantics*); the first build had left it out.
10. **How much a drawback weighs is declared by the user.** Until then it is shown and not counted, by the same rule as choice 1.
11. **One source that says the same thing twice counts once.**

## Known limits

- Readings have been measured on 18 short texts, and seven arguments that grew by 11 to 16 remarks, read by Claude subagents: [readings](../tests/readings/README.md), [nuances](../tests/nuances/README.md). Long texts and the owner's own AI app have not been tried.
- How low the bottom end is depends on how many unsaid reasons the reader adds, so two good readings of one text can give different ranges.
- An added reason holds both the link and "nothing stops it". The two cannot be backed or doubted apart.
- How many uncertain items can bear on one answer depends on how they hang together, not only on how many there are. When it gets too much, the engine says "not worked out". The largest map from a real reading had 33 items and took about 10 seconds; 60 items that hang together simply take less than a second.
- Nothing is half true. "The part under the trees never got wet" goes in as a ground against "the road is wet" that counts only in part, and how much is for you to declare.
- When a ground against the point meets the reasons for it, the engine also comes to doubt facts that nobody disputed, because the situations in which all of them hold are thrown out.
- The size of a change can be odd even where its direction is right. "We are free to do it" counts as a small extra backing, so when only that is taken back, the answer hardly falls.
- The engine has no clock. That something came later has to be said as "this no longer holds".
- An objection that was taken back leaves a small dent, because taking it back is itself only as sure as the commitment behind it. Declare that commitment as certain, and the dent is gone.
- Z3 gets 5 seconds per question and 60 seconds per search.
- "If a, then b" also counts as proved when b is proved by other means. That is how first-order logic reads "if". Such links are not drawn, but they do count in that statement's own faith, so the faith shown for a link can rise when its conclusion gains support from elsewhere.
- Agda recounts maps of up to 10 items. It takes the proofs that Z3 found as given.

## Tests

```
pip install -e ".[test]"
python -m pytest tests/engine
python tests/readings/score.py tests/readings/recorded/*.json
python tests/nuances/score.py
```

The second line scores the recorded readings; see [how often a reading is right](../tests/readings/README.md). The third scores the arguments that grew one remark at a time; see [does the answer follow a nuance](../tests/nuances/README.md).
