# Settle the possible answers

The question: **{QUESTION}**

Several people looked into this separately. Below is every answer that their sources led them to, in random order. Judge only the words: do not search, and do not open any other file in `{RUN}`.

{ANSWERS}

Write `{RUN}/answers.txt` with the shared list of answers, in this form:

```
question q "{QUESTION}" asks more, less, neither
claim more "One full sentence."
claim less "One full sentence."
claim neither "One full sentence."
```

- Whatever turns out, **exactly one** of them must hold. So no two may hold together, and nothing may fall between them.
- Every answer above must have its place under one of them. If two above say the same, make them one. If two can hold together, they answer different questions: keep to what the question asks.
- Use as few as that allows, and no more than five. Say in each sentence where its border to the next one lies.
- If the question can only be answered with yes or no, write one claim, and it stands for yes.

Check it with `python -m language check {RUN}/answers.txt`. Reply with one line only: done.
