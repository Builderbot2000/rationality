# Writing a text, or your own thinking, in the language

For a person or an AI. Follow it alone: do not look at another agent's graph of the same question first.

1. **Take over the question and its answers exactly as given.** They are the same for everyone.
2. **Find what is claimed.** One claim per line, one thing per claim, in a full sentence that makes sense by itself: "It rained in Delft on 3 May", not "it rained". If you read it somewhere, add the original words after it.
3. **Find what leads to what.** Look for "because", "so", "therefore", and for steps left unsaid. Each step is a rule. Join two reasons with `+` only if neither is enough without the other. If each is enough by itself, write two rules.
4. **Find what speaks against.** Decide what it hits. If it makes a claim false, aim at the claim. If it only means that a step does not work here, such as a roof over the road, aim at the rule. If it only means that a source cannot be relied on, aim at the source.
5. **Name where it comes from.** A report, a book or a witness is a source, with a rule from it to what it says. Give its full name, so that others who use it can be seen to use the same one.
6. **Do not turn the text into your own view.** A text gets an agent of its own. What you think goes in a graph of yours.
7. **Put a range on each source and rule, and on a claim only if nothing in the graph supports it.** The low number is how far you hold it. 100 minus the high number is how far you hold the opposite. What is left is "I don't know". Before you write the high number, ask what would change your mind.
8. **Run `python -m language check FILE`** and mend what it names.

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
