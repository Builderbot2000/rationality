# A page to walk a chain on

This makes a page out of files in the [common language](../language/README.md). On it you can open a chain of reasoning part by part, watch the answer build up step by step, see where two people's chains part, and see what would be to blame if things turned out otherwise.

```
python -m language merge  road.txt language/examples/wet-road/ana.txt language/examples/wet-road/bo.txt
python -m language answer road.txt language/examples/wet-road/reader-answers
python -m visual road.txt --out road.html
```

Then open `road.html` in a browser. Several files can be named at once, and the page then lets you pick between them. It needs Python 3.10 or newer and nothing else. The page is one file and works without a network, except that its typeface comes from Google Fonts and is replaced by a similar one when offline.

## What is on it

The answer stands in the violet zone on the right. The reasons run into it from the left. On some chains everything runs downwards instead, when that lets more be read at once.

| You see | It means |
|---|---|
| A round box | A claim |
| A box with a thick left edge | A source, where a chain begins |
| **so** | A step from reasons to what follows |
| **but**, with a red stop at the end of its line | Speaks against a claim, or sets a step or a source aside |
| **tells** | Tells how often two things go together. Where it fails, the opposite holds |
| **not** on a line | The step counts where that reason does not hold |
| A bar | How far something is believed. Filled from the left: shown to hold. Red from the right: shown not to. Empty: nobody knows |
| The thickness of a line | How much the answer hangs on that step |
| The colour of a line | Whose step it is |
| A dotted line | Somebody else takes the same step the longer way round |
| **+5** beside a box | Five more claims and sources are behind it. Press it to open them, and **−** to close |

Pressing a box shows everything written about it: the original words, who trusts it how far and why, what rests on it, and what the answer would be without it.

There are three views:

- **How the answer came about.** All agents together, or one alone. *Play how it came about* puts in one step after another and shows the state after each, so the verdict grows before your eyes.
- **Where two part ways.** Two chains laid over each other. The places where they part are numbered, the one that would move your answer most first, and each says what your answer would become if you took it over.
- **If it turns out otherwise.** The same chain run backwards from an outcome that you suppose. Red lines lead to what would be to blame.

The arrow keys walk from box to box, Enter opens the words about one, and Escape closes them.

## Where the numbers come from

`gather.py` asks the language for every number, and `page.html` only draws them.

- *Without a step* is the verdict of the same chain as if that step had not been drawn, or as if nobody trusted that claim or source. What counts as one claim is settled by the whole chain first and stays so.
- *The state after a step* is the verdict of the chain drawn up to there. A branch is finished before the next begins, and objections come after what they hit.
- *Where two part* and *what would be to blame* are the language's `compare` and `outcome`.

## Why it looks like this

These are Claude's choices, made on 30 December 2026. The owner asked for a chain that can be walked through, something like a drawn Lean proof, with parts that open and close and with the process in motion. The owner has not reviewed the rest.

| Choice | Why |
|---|---|
| Words beside the picture, always both | For some kinds of question they help people more together than either does alone ([study](https://arxiv.org/html/2511.16961v1)) |
| A key, and every mark explained in words | People ask first what the arrows, colours and percentages of such pictures mean ([study](https://arxiv.org/pdf/2110.01322)) |
| Begins with a part, says how much is hidden, opens on request | The usual advice for graphs too big to show at once ([paper](https://aviz.fr/wiki/uploads/Teaching2015/SearchShowContextArticle.pdf)) |
| Boxes keep their order when parts open and close | People find their way back more easily if the picture in their head still fits ([study](https://rd.springer.com/chapter/10.1007/978-3-642-36763-2_42)). The order is taken from the fully opened chain, a method called [foresighted layout](https://www.st.uni-trier.de/diehl/pubs/GD02_LNCS.pdf) |
| Two chains drawn over each other with the differences marked, not side by side | Of the known ways to compare, these two together ask least of memory ([overview](https://pages.graphics.cs.wisc.edu/VisSnacks/papers/comparison)) |
| Red only for what speaks against | Nearly a convention already: most argument diagrams that people drew in one study used green for, red against, or both ([study](https://link.springer.com/content/pdf/10.1007/s11251-016-9378-9.pdf)) |
| The state after every step | As in Lean, and as [Paperproof](https://github.com/Paper-Proof/paperproof) draws it |
| Levels that open down to the evidence, and how much a link matters kept apart from how sure it is | Taken from the owner's reference, the viewer of [reasoning-map](https://github.com/simoncelinder/reasoning-map) |

The layout is worked out by a finished program, the [Eclipse Layout Kernel](vendor/README.md). In a trial on 156 boxes, another common one ran 46 lines through boxes, and this one none.

## Known limits

- **Nobody but its maker has used it yet.**
- **The page is a print of the files.** It changes nothing in them. After a change in a file, make the page again.
- **Big chains take a while to prepare.** Three readers' graphs of one text, 146 boxes with 105 steps, took about a minute, and small ones under a second. The first [chain with sources](../sampling/examples/later-start/), about 800 parts by three agents, took a quarter of an hour on four processors. When a chain is too big to count every case, *without a step* and the player are counted from 100,000 random cases instead of a million, so they may be off by a point or so. The page says so.
- **In a big chain the player shows the 14 steps that matter most** and says how many smaller ones it passed over. All of them count.
- **Two wordings joined as one claim are one box.** If they are believed to different degrees, because the match is not certain, the box shows the one about which more is known.

## Tests

`python -m pytest tests/visual`, about half a minute. The first half works the numbers out a second time and checks that nothing in a file is missing from the page or added to it. The second half opens the page in a browser and compares what stands in every box with the language's own numbers. It needs `pip install playwright` and Chrome or Chromium, and is skipped without them.
