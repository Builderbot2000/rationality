# From a question to a verdict with sources

This takes a question in ordinary words. Several AI agents each look for sources and draw their reasoning alone, in the [common language](../language/README.md). Their chains are then merged into one verdict, and every part of it can be followed back to the exact words of a source. It is the Sampling Engine: each agent's own collection of sources, and the way they are gathered.

The program itself uses no AI and costs nothing. It writes down what an AI has to do next, checks what comes back, and works out the verdict.

## Running it

```
python -m sampling start runs/sleep "What happens to pupils' sleep when school starts later?" --model "Claude Opus 5.6"
python -m sampling next runs/sleep
```

`next` writes one file for each job that is open. Give each to a fresh AI agent that can search the web and run commands, all at once, and call `next` again. When nothing is left, it writes `report.md`, which is for people, and `federation.txt`, which is the merged chain. `python -m visual runs/sleep/federation.txt --out sleep.html` makes a page of it that can be walked through.

An AI app can do all of this from one sentence, such as: "Follow `sampling/README.md` for this question: …"

| Option of `start` | What it does |
|---|---|
| `--answer yes1="It will rain."` | Gives an answer, as often as needed. Without any, the answers come out of the sources. One alone makes it a yes or no question |
| `--agent papers="research papers"` | An agent and what it reads. Without any there are three: papers, records and voices |
| `--until 2026-12-30` | Nothing published later is let in, for questions about what was still to come |
| `--sources 10 --searches 12` | The most that one agent may use |
| `--with rules.txt` | Lines in the language that every chain begins with, such as general rules |

`next` takes several runs at once and puts the same step of all of them into one job, which costs less. It needs Python 3.10 or newer and nothing else. PDF files are read if `pdftotext` is installed.

## The steps

| Step | Who | What happens |
|---|---|---|
| Search | Each agent alone | Collects what sources say, in every direction, before anyone has named an answer. Each find carries exact words, and the program checks that these words stand in the source |
| Settle | One fresh agent | Turns the answers that the sources led to into a few of which exactly one must hold. It does not see who wrote what |
| Draw | Each agent alone | Reasons from the finds to the answers, asks of every step what would set it aside, searches again there, and puts ranges on everything |
| Audit | Fresh readers | Judge for every quote whether the words say the claim. They do not know whose it is |
| Mend | Each agent alone | Quotes better words, or makes the claim say only what the words say |
| Alike | One fresh reader | Names the claims and sources in all chains that say the same |
| Verdict | The program | Merges the chains, works out the verdict and writes the report |

If the answers are given from the start, searching and drawing are one job.

The report shows the verdict of all together and of each agent alone, where the reasons disagree, every step down to the quoted words, what changes without each source, what was found but not used, and how far all this was checked.

## An example

[examples/later-start/report.md](examples/later-start/report.md) is the first full run, made on 30 December 2026: what happens to pupils' sleep when school starts later. Three agents made 45 searches and quoted 29 sources 206 times. The sources led to four answers. That the gain in sleep lasts got 61 to 92%, and that it fades 7 to 38%. The report stands as it was made. Since 31 December contradictions are weighed in another way ([why](../language/README.md#how-it-decides)), and the same chains now give 67 to 91% and 7 to 33%.

It took about 20 agents and 2.3 million tokens, which is a large part of what a subscription allows in five hours. Fewer agents, fewer sources and several questions at once make it cheaper.

## What it takes from others

| Practice | From |
|---|---|
| Nobody names an answer before the sources are read, and no job suggests one | The owner's rule. A suggested wrong answer cost AI models up to 43.5 points of accuracy ([study](https://arxiv.org/pdf/2611.05720)) |
| Few sources read well | With many tool calls, AI researchers cited correctly far less often ([study](https://arxiv.org/pdf/2605.06635)) |
| Exact words for every find, checked by the program, and a fresh reader for their meaning | In the same study, the pages cited by leading models really supported the claim in only 39 to 77% of cases |
| The reader sees the words in their setting. What fails is mended and not quietly dropped | Judges agree little on what to flag ([study](https://arxiv.org/pdf/2607.20527)) |
| A claim, who says it, and the way to the first evidence, as one unit | [Micropublications](https://arxiv.org/pdf/1305.3506) |
| Sources that name each other are pointed out, and the verdict is also given with them as one | Overlapping reviews count the same studies twice ([study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8265144)), and copies are no separate votes ([study](https://lunadong.com/publication/dependence_vldb.pdf)) |
| Finds that point different ways are weighed as one body of evidence | [GRADE](https://bestpractice.bmj.com/info/evidence/learn-ebm/what-is-grade/), the usual way in medicine |
| Different results in different places are no contradiction, and a guess at a contradiction does not count | Most contradictions between medical papers vanish once patients, dose or place are looked at ([study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7001095)) |
| Search again where the chain is weakest | [EviGraph](https://arxiv.org/pdf/2608.04738) |

Not one of these is our invention. Which to take, and how they are joined, are Claude's choices, not reviewed by the owner.

## Known limits

- **All agents are copies of one AI model.** What it misunderstands, all of them may misunderstand. The verdict takes this into account by letting them fail together, but cannot find such a mistake.
- **The ranges are the agents' own judgement.** Whether they are any good only shows once outcomes are known.
- **A chain shows how a verdict came about, not that nothing was missed.** Read "what was found but not used" in the report. In the example, one agent found a cautious review and did not use it.
- **Not every page can be copied.** Open papers in PubMed Central and many web pages can. For the rest, the quote is what an AI read from the page, and the report says so. It was 97 of the 206 quotes in the example.
- **Keeping later news out works only for the sources.** Search results give away much of what happened later ([study](https://arxiv.org/html/2602.00758v1)). So a question about the past is no fair test, whatever `--until` says.
- **The words of sources belong to their authors.** A run keeps full copies so that quotes can be checked. Do not publish these.

## Which file does what

| File | Job |
|---|---|
| `run.py` | What has to be done next, and what is wrong with what came back |
| `keep.py` | Keeps sources and finds quotes in them. A new kind of place is one function here |
| `follow.py` | The report |
| `briefs/` | The jobs in words. To change how the agents work, change these |

## Tests

`python -m pytest tests/sampling` takes a second and needs only pytest. The sources in it are made up, and nothing is fetched.
