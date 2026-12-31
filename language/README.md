# The common language

A way to write reasoning down as a graph, so that yours, a machine's and a book's can be read, run, joined and compared in one form. Why it is made this way: [SPEC.md](../SPEC.md). How to turn a text into it: [reading.md](reading.md).

It needs Python 3.10 or newer and nothing else. It uses no AI and no network. Run the commands from the repository folder.

## What it looks like

```
question road "Is the road wet?" asks wet
claim wet "The road is wet."

agent ana "Lives nearby"
source neighbour "The neighbour across the street"
claim rain "It rained last night."
rule told: neighbour so rain
rule wets: rain so wet "Rain wets an open road."

ana: neighbour 80-95
ana: told 95-100
ana: wets 90-100
```

| Line | Meaning |
|---|---|
| `question NAME "text" asks A, B` | What everyone is asked, and its possible answers. With two or more answers, exactly one holds. With one, it is a yes or no question |
| `claim NAME "text" "original words"` | Something said. The original words are optional |
| `source NAME "text"` | Where something was heard or read. Name it fully: two sources with the same text count as one |
| `agent NAME "text" from SOURCE` | Who is reasoning. `from` is optional: several agents who stand on one source, such as AI models that learned from the same texts, fail together |
| `rule NAME: A + B so C "why"` | A and B together are a reason for C |
| `must NAME "text"` | A claim about what should be. It never becomes one with a claim about what is, and no outcome settles it |
| `rule NAME: A + not B so C` | A, together with B not holding, is a reason for C |
| `rule NAME: A tells C` | How often C goes with A. Where the rule holds, C holds, and where it fails, C does not. With `so`, a failure says nothing for the opposite |
| `rule NAME: A so not C` | A is a reason against C. If C is a rule or a source, it is set aside, not called false |
| `rule NAME: A so not ANA on B` | A sets aside only Ana's faith in B |
| `rule NAME by OTHER: A so C` | One more use of the rule OTHER, with the same weight and the same record |
| `rule NAME: A same B` | A and B say the same. Merging writes these |
| `ANA: NAME 80-95 "why"` | Ana's faith in a claim, rule or source |
| `ANA: NAME open` | Ana only considers it. The same as 0-100 |
| `declared: ANA 90-99` | How far an agent counts in a federation. Merging writes 90 to 99. Change it as you like. An agent alone in a file needs none |
| `declared: word 60-95` | How far a claim counts that rests on somebody's word alone, with no source. Merging writes it, and it holds for every agent alike. Change it as you like |
| `outcome: NAME no` | What turned out |
| `record: NAME 5.3 held 0.3 failed` | The cases a rule, source or agent has behind it |

A range `80-95` means: 80 in 100 for, 5 in 100 against, and 15 in 100 "I don't know". `0-100` is "no idea". A lone `100-100` on a claim is certain.

Whatever does not fit together is rejected, with the reason: an agent's faith in an agent, a claim pointing straight at a claim, a rule that points at nothing, or faith that comes from nobody.

## Running it

```
python -m language check   language/examples/wet-road/ana.txt
python -m language words   language/examples/wet-road/ana.txt
python -m language trace   GRAPH TEXT
python -m language merge   road.txt language/examples/wet-road/ana.txt language/examples/wet-road/bo.txt
python -m language ask     road.txt
python -m language answer  road.txt language/examples/wet-road/reader-answers
python -m language verdict road.txt
python -m language compare road.txt ana bo
python -m language outcome road.txt wet no
python -m language draw    road.txt
```

- **words** tells a graph in ordinary words, as numbered points. Every claim, step, objection and range is in it, so the graph can be drawn again from it.
- **trace** holds a graph against the text it was drawn from: quotes that are not in the text, steps without original words, and sentences that nothing quotes.
- **merge** lays the graphs side by side in one file, the federation. Nobody's faith changes, and each graph can still be read back out of it. A federation can be merged with further graphs.
- **ask** lists pairs of claims that may be one. A person or an AI answers for each pair. They see the two texts, but not who wrote them or how far they are believed.
- **verdict** gives the answer of the federation and of each agent alone. Add `--wider 5` to let it skip weak branches, as long as the answer widens by no more than about 5 points.
- **align**, **join** and **together** make one chain out of several, see below.
- **compare** shows where two agents part, with the parting that matters most first.
- **outcome** runs the same pass from the other end, shares out the blame and changes the records.
- **draw** writes a diagram that GitHub shows as a picture.

For the example, `compare road.txt ana bo` says:

```
ana now: "The road is wet" 68.4 to 100%
1. bo also draws: "A roof covers this stretch of road", which sets aside ("Rain fell during the night", so "Water settled on the surface of the road").
   Taking this over would give ana 18.7 to 100%.
2. bo also draws: "The town's weather station", so "Rain fell during the night".
   Taking this over would give ana 87.9 to 100%.
```

## Two chains into one

Two people, or a person and a machine, seldom say the same things on their way to an answer. Often they do not even ask the question in the same words. Then no claims match, and merging alone leaves the chains lying side by side. What joins them is a reader who draws the steps between them:

```
python -m language merge    library.txt language/examples/library/ana.txt language/examples/library/bo.txt
python -m language align    library.txt
python -m language join     library.txt language/examples/library/steps
python -m language together library.txt
```

- **align** shows all chains as numbered claims and steps, with what the reader has to do. It does not say whose they are, how far they are believed or where anything was heard.
- **join** takes in the reader's lines, such as `6 so not 4a 70-90 "why"`. They are ordinary rules that belong to the reader. Of claims the reader may write only two kinds. One says what only shows when the chains are taken together, such as an answer without the part that did not hold up, and needs a step that leads to it from claims of the chains. The other says what is wrong with a step, and can be used for nothing else. A line such as `n1 instead of 1 60-85 "why"` puts right a claim that says more than its reasons show: they then lead to the reader's narrower claim and no longer to the old one, with every objection to them. If the old claim was an answer, the narrower one becomes one more.
- **together** tells the one chain that comes out, from the answer down to what it rests on. Each claim shows whose it is, how it stood alone and how it stands now. What holds back a step stands right under it, as the condition under which it does not carry. At the end come the parts that gave way, and those that hold up but lead nowhere yet. It is a short version: `--down 4` goes further down, and `--full` leaves nothing out.

In the example, Ana says that Sunday opening brings more visits because people have time on Sundays. Bo's visitor counts hold that step back, since most Sunday visitors only changed the day. But Bo also found that families came who had never come before, which is a better reason for the same claim. And Ana's step explains why those families came:

```
2. **Opening on Sundays brings more visits in the week as a whole.** 54.1 to 100%
   From ana. ana alone 72.2 to 100%.
   - Because 5. Visits that nobody made before. [joins the chains, 41%]
   - Because "Most people have time on Sundays" (ana, 45.9 to 97.3%). Who has time comes. [ana, 24%]
      - Not where this holds: "Most Sunday visitors used to come on another day before" (bo, S1). ...
```

What is strong and what is weak is not judged by anyone separately. A claim stands if more speaks for it than against it. A step stands unless it is set aside in most cases. Nor are answers counted: a claim that only one agent makes can carry the whole. `compare` takes the steps between the chains into account too.

## The examples

All faiths in them are made up or are Claude's.

| Folder | What it shows |
|---|---|
| [wet-road](examples/wet-road) | Two wordings of one claim become one, and a step one agent draws in one go is matched to the other's longer way |
| [law](examples/law) | "This is a law", said by a clerk and by a physicist in the same words, stays two claims, even though the reader said they are the same |
| [library](examples/library) | Two chains on differently asked questions, joined into one |
| [options](examples/options) | Points 1 to 13 of the [sample chain](../tests/samples/holonic-practical-reasoning-chain.md) beside a chain by Claude on the same question |

## How it decides

1. **Two claims are one** if a reader finds that each follows from the other, and their places in the graphs agree. Place is measured by how much shorter the description gets when the two are written as one. A shared connection saves more the rarer it is. Having been read in the same passage of the same source counts as a shared connection. An unshared one costs more the more agents usually share, which is learned from the answers and sources that are certainly the same for all.
2. **What does not speak against a match:** different sources for the same claim, an agent who stopped drawing earlier, one step where the other has several, an objection aimed at a step instead of its claim, and neighbours that say nearly the same or have not been matched yet.
3. **Faith adds up across separate sources and rules, never across agents looking at the same one.** Five agents who trust one report count as one report.
4. **A match has a weight.** With few connections it is low, and it can grow or vanish as the graphs grow.
5. **One outcome is one case, shared out** between the rules and sources that led there. The part that shows nothing is not counted, and however often a source, a rule or an agent had a hand in it, it gets no more than one case. A rule set aside by an exception gets no blame for it.
6. **A contradiction costs the claims it is about, and nothing else.** Otherwise the agents as a whole would be to blame: the more someone said, the more often they would be contradicted somewhere, and the less all they said would count, also what nobody disputes. So for every way in which the agents may count, the cases that contradict themselves are left out and made up for. That how far a source can be trusted depends on what it speaks about is known in the theory of evidence as [contextual discounting](https://arxiv.org/pdf/1312.5515). How far an agent counts changes only with outcomes.
7. **An agent's record** uses Brier's score, the usual one for forecasts, so agents do best by saying what they really believe.

## Which file does what

| File | Job |
|---|---|
| `form.py` | Reads, writes and rejects |
| `merge.py` | Lays graphs side by side, asks the reader, judges places, finds longer ways |
| `join.py` | Shows all chains to a reader, takes in the steps between them, and tells the one chain they make |
| `words.py` | A graph in ordinary words, and a graph beside its text |
| `passes.py` | The pass, forwards and backwards, and the cut-off |
| `diagram.py` | Exact chances without listing every case, or random cases when that gets too big |
| `lesson.py`, `say.py` | Where two chains part, and everything in words or as a diagram |

## Known limits

- **How firmly something is said is not how often it holds.** A claim that rests on somebody's word alone therefore counts for less, 60 to 95, in every chain alike. A claim or step with a source keeps its full weight. The number is Claude's choice, is not measured, and stays until somebody changes it.
- **The language does not read for you.** Someone, a person or an AI, writes the graph and compares the pairs.
- **Separate readers still differ in some steps.** Two AI models drew 9 of 12 steps of one text the same, and 4 of 6 or 7 of a harder one. The smallest model did much worse. See [the test](../tests/language/readers/README.md). A person's reasoning beside a machine's was compared once, and the two shared no claim. Steps drawn between them joined them.
- **The joined chain is only as good as the steps between the chains.** Whether separate readers would draw the same ones is untested. And if one chain says nearly the same thing in several ways, each way still counts as a reason of its own, unless the reader speaks against it.
- **Matching is sometimes too careful.** In the options example, two claims that both say time and money are limited stay apart, because each agent draws something else from them.
- **Degrees and trade-offs take several lines:** a claim for each level, or a pair of rules for "the more, the less". [reading.md](reading.md) shows how. No exact amounts can be written, only levels.
- **Answers that exclude each other need care.** If one answer is "it depends", every reason for another answer counts against it.
- **A drift in meaning that every agent shares stays hidden.**
- **An objection to a claim also casts some doubt on the reasons for it**, as in the theory it follows, even if nobody disputed them. An objection to a rule does not.
- **The share of cases that contradict themselves grows with the size of a graph**, because one contradiction anywhere is enough. A large share is no sign that something is wrong.
- **The low ends of several answers need not add up to 100%.** What is missing is "I don't know".
- **Size:** when too much hangs together to count every case, it takes a million random cases instead, and says so with how far the numbers may be off. The same graph always gives the same numbers. The three readers' graphs, 64 claims together, took 6 seconds.
- **A question's answer leaves out what the same agents said on unrelated questions.** That reaches it only through their records.

## Tests

`python -m pytest tests/language`, which takes a few seconds. Among others, 120 random graphs are worked out a second time by listing every possible draw, and the two must agree.
