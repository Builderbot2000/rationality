# Writing a text, or your own thinking, in the language

For a person or an AI. Follow it alone: do not look at another agent's graph of the same question first.

The aim is that two people who read one text write the same graph. So write down **what the text says, and how it joins it**. Do not improve it, complete it or judge it. A weak argument stays weak. Read the whole text once. Then go through it from the first sentence to the last three times: for claims, for steps, for faith. There is an example at the end.

## 1. Claims

1. **Take over the question and its answers exactly as given.** They are the same for everyone. If the name of the text comes with them, use that name for the source, letter by letter.
2. **Make one claim of each thing the text asserts**, in the order of the text. Usually that is one main clause. "It is old and it leaks" is two claims. A list under one verb, "it costs time, money and attention", stays one. So does a sentence that tells how one thing goes from stage to stage, "first the roof leaks, then the beams rot, then it falls in".
3. **Keep the text's own words**, and change only what is needed for the sentence to make sense by itself: say what "it", "this" and "these" stand for. Put the original words after the claim, copied letter by letter: `claim old "The roof of the barn is old." "It is old"`.
4. **Say a thing once.** If the text says it again in other words, as a heading, a summary or an "in other words", it is the same claim. Take the fullest wording. If the original words come from two places, join them with ` ... `.
5. **Leave out** remarks about the text itself ("we now turn to"), mere names for things ("this is called X"), and examples and comparisons that nothing is drawn from.
6. **"May", "often", "can", "partly"** stay out of the claim if they say how sure or how often, and go into the range (part 3). They stay in if they are what is claimed: "partly architectural".

## 2. Steps

7. **Draw a step only where the text joins two claims.** Two signs count:
   - *A linking word:* because, since, as, so, therefore, thus, hence, that is why, this means, this motivates. Also a verb that says one brings about the other, such as creates, leads to or makes, when its subject takes up an earlier claim: after "The roof is old", the sentence "Its age creates a danger" is a step from "The roof is old" to "The roof is a danger". If the subject takes up nothing said before, "X creates Y" is one claim.
   - *If X, Y:* a step from X to Y, with X left `open` unless the text also says that it holds. *Without X, Y:* a step from `not X` to Y, where X is written as if it held.
   - *No word, but a reason all the same:* only between two sentences next to each other, or between a heading and the text under it. Put "because" or "so" between them. If the text would then say what it says now, draw the step. If the second sentence only adds detail, repeats, or is the next point in a row, do not.
   - That one claim *would* support another is no sign. What counts is that the text offers it as a reason.
8. **Take in exactly the claims that the linking word joins**, no others, even if others would help. Words such as "therefore" and "this" at the start of a sentence point to the claim just before. At the start of a new section or numbered point, they point to the main claim of the one before.
9. **Join with `+` only if the text names the reasons in one breath**, as in "because it is old and leaks". Reasons given in separate sentences are separate rules.
10. **Copy the words that make the join** as the rule's second text: `rule r: old so leaks "" "Because it is old, it leaks"`.
11. **A claim that a step leads to gets no source.** Every other claim gets one rule from the text: `rule says-old: text so old`.
12. **What speaks against something** is marked by but, yet, however, although, not free, does not necessarily. Decide what it hits:
    - It makes a claim false, so that nobody could hold both: `rule r: A so not CLAIM`.
    - It only stops a step from working, such as a roof over the road: `rule r: A so not STEP`. If it weakens the step without defeating it, as in "valuable, but not free", give it a low range, such as 10-40.
    - It only makes a source unreliable: `rule r: A so not SOURCE`.
    - "But" between two claims that are both true and do not touch each other is no objection.
13. **Fill in only the last step.** If the text joins nothing to any answer, draw that step from the claims that bear on the answer most directly, and begin its note with "Unsaid:". Nothing else may be unsaid. If your own thinking is what you write down, this limit does not hold.

## 3. Faith

14. **Hold each thing as firmly as the text does.** The low number is how far it is held. 100 minus the high number is how far the opposite is held. What is left is "I don't know".

| The text says | Range |
|---|---|
| It is so, or it must follow | 90-98 |
| Usually, often, tends to, likely | 70-90 |
| Can, may, sometimes | 40-90 |
| Rarely, hardly | 5-30 |
| Only considers it, asks it, or puts it as an "if" | `open` |

15. **Put the range on the source and the rules**, and on a claim only if nothing in the graph supports it. A claim that is only considered gets no rule from the text, only a line such as `lee: NAME open`, where `lee` is the agent.
16. For your own thinking, ask what would change your mind before you write the high number.

## 4. Things that need a form of their own

| What | How to write it |
|---|---|
| **What should be** ("must", "should", "ought") | `must keep "Different kinds of likeness must be kept apart."` It never counts as the same as a claim about what is, and no outcome can settle it. "Must" in the sense of "it cannot be otherwise" is an ordinary claim |
| **Only considered**, or "if" | `lee: NAME open`, where `lee` is the agent. Steps from it are drawn as usual, so what would follow stays visible |
| **How often** one thing goes with another, as counted or known from experience | `rule often: clouds tells rain`, with the share as its range. Where it holds, there is rain, and where it fails, there is none. A cause or a reason is written with `so`: if it fails once, that says nothing for the opposite |
| **A reason that something is not so** | `rule r: not rain so dry` |
| **The more, the more** | Two rules with one weight: `rule up: complex so hard`, then `rule down by up: not complex so not hard`. For "the more, the less": `rule up: open so not depth` and `rule down by up: not open so depth` |
| **How much** | One claim for each level the text tells apart, each saying "at least": "The road is at least damp", "The road is flooded". Then a step from each level to the one below it: `rule level: flooded so damp` |
| **A trade-off** | "The more of one, the less of the other", as above. Then a step from each side to the answer it speaks for. What tips the balance in some case is a claim that sets the other side's step aside: `rule tips: stable so not flexible-pays` |

## 5. Check

17. **Run `python -m language check FILE`** and mend what it names. A word that starts a line in the language, or joins two names, cannot be a name. If it says that a "should" rests on what is, alone, look whether the text names an aim. If not, leave it so.
18. **Run `python -m language trace FILE TEXT`.** It lists original words that are not in the text, steps without original words, and sentences that nothing quotes. Look at each such sentence once more. It may be left out only for a reason in point 4 or 5.

## An example

> Our library should stay open on Sundays. Many people work all week, so Sunday is the only day they can come. It is true that Sunday opening costs money, though the town has set some aside for it. The longer the library is open, the more books are lent. Could volunteers run it? Perhaps.

```
question sunday "Should the library open on Sundays?" asks stay
must stay "The library should stay open on Sundays."
agent lee "A reader of the letter"
source letter "A letter to the town about the library"
claim work "Many people work all week." "Many people work all week"
claim only "Sunday is the only day on which many people can come to the library." "Sunday is the only day they can come"
claim costs "Opening the library on Sundays costs money." "Sunday opening costs money"
claim money "The town has set some money aside for opening the library on Sundays." "the town has set some aside for it"
claim longer "The library is open longer." "The longer the library is open"
claim lent "More books are lent." "the more books are lent"
claim helpers "Volunteers could run the library on Sundays." "Could volunteers run it?"
rule says-work: letter so work
rule says-costs: letter so costs
rule says-money: letter so money
rule week: work so only "" "Many people work all week, so Sunday is the only day they can come."
rule need: only so stay "" "Our library should stay open on Sundays. Many people work all week, so Sunday is the only day they can come."
rule price: costs so not need "" "It is true that Sunday opening costs money"
rule paid: money so not price "" "though the town has set some aside for it"
rule up: longer so lent "" "The longer the library is open, the more books are lent."
rule down by up: not longer so not lent
lee: letter 90-98
lee: says-work 90-98
lee: says-costs 90-98
lee: says-money 90-98
lee: week 90-98
lee: need 90-98
lee: price 10-40
lee: paid 90-98
lee: up 90-98
lee: longer open
lee: helpers open "Asked, and answered with perhaps."
```

- `need` has no linking word, but "because" fits between the first two sentences.
- `price` is a concession, "it is true that", so it weakens the step and does not make the claim false.
- Nothing joins lending or volunteers to the answer. The text does not say what they speak for, and an answer already has its reasons, so they stay loose.

## Where these rules come from

People who mark arguments in texts for research have met the same trouble, and points 7 to 12 follow what worked for them.

| Taken over | From |
|---|---|
| Mark linking words first. Without one, try a "because", and only between neighbouring sentences | [Penn Discourse Treebank](https://catalog.ldc.upenn.edu/docs/LDC2008T05/papers/lrec04.pdf) |
| Draw what the writer offers as a reason, not what would be a good one. A claim must make sense by itself. The test for "nobody could hold both" | [Guidelines of Inference Anchoring Theory](https://www.arg.tech/f/IAT_guidelines_and_tutorials-2023-10.pdf), one of the four theories this language stands on |
| Whether two reasons belong together is where markers differ without either being wrong, so it is settled here by the wording alone | [Study of 1,402 differences](https://preview.aclanthology.org/fix_video/2022.nlperspectives-1.1.pdf) |
| "The more, the more" as a step that also runs in reverse | [Qualitative probabilistic networks](https://arxiv.org/pdf/1304.3115v1.pdf) |

## Comparing pairs for a merge

`ask` shows two texts. Judge only what the words say.

| Answer | When |
|---|---|
| `same` | If either is true, so is the other |
| `first` | If the first is true, so is the second, but not the other way round |
| `second` | If the second is true, so is the first, but not the other way round |
| `clash` | They cannot both be true |
| `neither` | None of these. Being about the same thing is not enough |

Add a range if you are not sure, such as `same 70-90`. Without one, 90 to 100 is taken.
