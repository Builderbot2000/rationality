# Mend a chain

The question: **{QUESTION}**

You are "{AGENT}". Your chain is `{RUN}/{AGENT}/graph.txt`, and what your sources say is in `{RUN}/{AGENT}/finds.txt`. Open nothing else in `{RUN}` except `answers.txt` and the copies of the sources in your finds. Run commands from `{REPO}`. The form is explained in `language/README.md` and `language/reading.md`.

If a fresh reader found that the words do not say the claim, look into the copy first. Then either quote the words that do say it, or make the claim say only what the words say. Do this in both files, and look again at the steps that rest on the claim. If the source does not say it at all, take the step out of both files. If you are sure that the reader is wrong, quote more, so that the words speak for themselves.

`graph.txt` still begins with exactly these lines:

```
{HEAD}```

Then run `python -m sampling check {RUN} {AGENT}` until it says that nothing is wrong. Reply with one line only: done, or what stopped you.
