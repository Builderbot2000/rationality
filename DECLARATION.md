# Declaration

The owner's picture of the project on one screen. Detail lives in [SPEC.md](SPEC.md).
*Generated from `spec/engine.json` (sha256 `503c4dba4ee1bdda1516498a48ea5e4528f0091d5bd2b5e3637425911e18d44a`), as of 2026-12-26. Do not edit by hand: edit the JSON and run `python3 tools/spec/build.py`.*

## Thesis

The engine, in the owner's words, "formalizes semantic content into proofs and runs those proofs against an existing universe of proven arguments and observed knowledge to form a rational verdict." The goal now is to **list every job that engine must do**, so that each job can be handed to an established theory someone else already built, and to list the machine parts those theories need in order to run. The owner does not develop a grand theory of their own.

## The jobs (found by walking examples by hand)

1. Take the words in.
2. Find the point and the reasons given for it.
3. Tell when two bits of wording mean the same thing.
4. Rewrite each statement in an exact form, and note which words became what.
5. Draw the map: each statement is a dot; each line between dots has a kind: *forces*, *lifts*, *rival* or *clash*.
6. Put the relevant items from the store onto the map, each with its own degree of faith.
7. Give each dot its starting faith from a declared commitment, and each *lifts* line its strength from an item in the store or a declared commitment; flag any that has none.
8. Let faith travel along the lines, both ways, until it settles. The answer must not depend on the order the lines are walked.
   - 8b. If it does not settle, or more than one answer is possible, say so instead of picking one.
9. If two dots held with indisputable faith clash, stop and report both.
10. Give the degree of faith in the point, and show the journey that produced it.

## Nouns (agreed readings)

| Term | Reading |
|---|---|
| Job | One thing the engine must be able to do. Written only in the owner's words or everyday words. |
| Slot | A job with a fixed input and output. Any theory that takes in the same and gives out the same can fill it, and can be swapped later. |
| Theory word | A word that belongs to one particular theory. It is flagged, and its assumptions enter only when that theory is matched to a job. |
| Verdict | A **degree of faith** in the point, given as a range, such as "between 0.3 and 0.8"; not a yes or no. |
| Store | What the engine already holds: proven arguments, things seen, general knowledge (common sense), and declared commitments. Items in it can be uncertain. |
| Commitment | Something someone openly declares they will go by (the Thesis's "normative"). Every starting faith traces back to one. |
| Dot / line | A statement on the map / a relationship between statements. Several reasons can share one line to the same point. |
| Forces / lifts | If all the reasons on the line are true, the point must be / the reasons on the line together make the point more believable. |
| Rival / clash | The two could both be true and share the credit / they cannot both be true. |
| Declared gap | Something known to be missing or unresolved, left for later on purpose. |
| Cold reader | A later session or another model with no chat history. It reads `spec/engine.json` first. |

## Flows

The one diagram is in [SPEC.md](SPEC.md#diagram); GitHub draws it.

1. **Find jobs:** walk a tiny example through the engine by hand; each thing that had to happen is a job. Add an example only for a new behaviour.
2. **Match:** for each established theory, note which jobs it covers, what it assumes, and what it needs from outside. Where theories don't fit together, declare a gap.
3. **Choose:** only at the end, with the whole table in view. Any chosen theory can be swapped later, because each job has a fixed input and output.

## Bounds

- **Scope: build the whole engine with the current picks and see how it comes out.** This replaces the earlier bound of choosing covers without building. The jobs stay fixed, and every pick can still be swapped.
- No grand theory of our own. Borrow established theories.
- Jobs use only the owner's words or everyday words; theory words are flagged.
- Nothing is chosen before the whole table is in view.
- Nothing enters undeclared: starting faith comes from declared commitments.
- Discussion and dev only. Regenerates freely.
- Fill-in method: stay as unopinionated as possible, declare every opinionated structure in public, and keep things atomic, so that no two separate things are only instances of one another.

## Milestone 4

The built engine passes performance criteria in how it follows nuances that are added to an argument one at a time: the verdict changes shape as it should. (The owner calls this the second milestone, counted from the built engine.) Closes when: the engine gets 9 in 10 remarks right on an argument that is new to the engine and to its readers. The owner set the mark, and told Claude to write the argument (2026-12-26).
Status: passed on 2026-12-26 at the second try, with all 16 types of remark: two fresh readers each got 16 of 16. The first try failed, with 12 and 15 of 16, and led to two mends (`tests/nuances/README.md`).
