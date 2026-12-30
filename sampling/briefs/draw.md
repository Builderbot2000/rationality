# Reason from the finds to the answers

The question: **{QUESTION}**

You are "{AGENT}". `{RUN}/{AGENT}/finds.txt` holds what your sources say. Now draw the chain from there to the answers, in `{RUN}/{AGENT}/graph.txt`. Work alone: open nothing else in `{RUN}` except `answers.txt`, `searches.txt` and the copies of the sources in your finds. Run commands from `{REPO}`. Read `language/README.md` up to "Running it", and `language/reading.md`, if you have not yet.
{UNTIL}
`graph.txt` begins with exactly these lines:

```
{HEAD}```

Then come all lines of `finds.txt`, unchanged. Then your reasoning:

1. **Reason upwards**, from what was found to what it means for the answers. Every find that has a bearing gets a step, whichever way it points. A find with no bearing stays in the graph, without a step from it.
2. **A shared weakness counts once.** If several finds lead to an answer by the same kind of step, such as from the people studied to people in general, first gather them in one claim, then take that step once. Otherwise a doubt that hits all of them at once would look like many separate reasons.
3. **Finds that point different ways are one body of evidence.** Draw them for and against one and the same claim. Do not draw a second general claim that only denies the first. What one place shows is one case of what holds in general, so a step from it alone carries little, whichever way it points.
4. **What rests on the same facts counts once.** A review and a study it includes, or two papers on the same people, are not two reasons. `check` names sources that cite each other. Use the more complete one for the shared point, or draw the original as the reason for the one that repeats it.
5. **Ask of every step that carries weight: what would set it aside?** The sample was unusual, the change did not last, something else changed at the same time, the source has a stake in it. If you do not know, search again as in the search brief, with an open question. Add new finds to both files, and to `searches.txt` a line such as `searched "words" found 8 read 2 for step NAME`. Draw the objection if there is something to it. Stop when every such spot has been asked about, or after {MORE} further searches. Never stop because of how the answer looks.
6. **Put your ranges on** every publisher, every source, every step, and every claim that has nothing behind it. On a publisher: how far one can rely on what appears there. On a source: how far this one can be relied on, given who publishes it. On a step from words to a claim: 95-100 if the words simply say it. On a step of reasoning: how often a step like this one can be relied on. If the high number is under 100, you hold that the opposite is so in that share of cases. Mere doubt lowers only the low number.
7. **What you know without a source** may be a claim of yours with a range on it. Write "my own word" as the reason, and keep the range as wide as an unsourced word deserves.

Do not work out a verdict and do not adjust ranges to reach one. Run `python -m sampling check {RUN} {AGENT}` and mend what it names, until it says that nothing is wrong. Reply with one line only: done, or what stopped you.
