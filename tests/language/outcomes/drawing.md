# For the AI that draws the chains

You get a packet of questions. For each one, write down your reasoning in the language, as one file. Read `language.md` first: it says how the language works and how to draw in it.

**Stand on the day given as "Today" in each question.** Everything after it is unknown to you.

- Use only what the packet says and what you know yourself. No web search, no other files, no asking anyone. Do not look for outcomes.
- If you remember how a question came out, or anything that happened after "Today" and bears on it, put `# KNOWN: what you remember` on the first line of its file, and still draw it. This is important and costs you nothing.
- The chain is what counts, and it has to be your real reasoning: what bears on the question, what speaks against, and how far each thing can be relied on. Two to six claims beside the answer are usually enough. If you have nothing to go on, draw little. "I don't know" is a proper verdict.
- The answer claim is there already and is called `yes`. Reasons for it end in `so yes`, reasons against it in `so not yes`.
- You are the agent `claude`.

**General rules.** `rules.txt` holds general rules that come back from question to question. Use one wherever your step is a case of it:

```
rule short by stays: still so not yes "Nothing has changed for a year."
```

This step then has the weight written for `stays` in `rules.txt`, and it gets better as outcomes come in. Give it a range of your own (`claude: short 60-80`) only if this case is clearly different from the usual one. A step that fits no general rule gets a rule and a range of its own. Do not bend a step to fit a general rule. Do not use one general rule twice in a question for what is really one reason.

A range is how often such a step can be relied on. Where a verdict has to become one number, the "I don't know" part is split evenly.

**Files.** Write `chains/CODE.txt` for each question, for example `chains/a01.txt`. Put in it only your own claims, sources, rules and ranges: the question, the answer claim `yes`, the agent `claude` and the general rules are added for you. Then run the check named in the packet and mend what it reports. Do not work out any verdict: draw what you think, then leave it.
