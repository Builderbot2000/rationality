# The rain example, in plain language

> **Reading copy of [`Rain.agda`](Rain.agda).** The Agda file is the authority; if the two ever disagree, the Agda file is right and this one is out of date.
> Translates `Rain.agda` with SHA-256 `c06706f58a9875565a9c7490e0da0d065e426f61118194699bc9429eb90791ee`.

## What this file does

It passes the rain example through all three layers of [the core](Core.md). Each result is a test: Agda works out the answer itself and rejects the file if the written answer differs. The starting ranges are made up for the test.

## The exact statements

Things are days, and day 0 is today. The statements are: it rained today; a cleaner passed today; the road is wet today; the road is not wet today; on every day, if it rained the road is wet; on every day, if a cleaner passed the road is wet. Any other number means a contradiction.

## What is proved

- "It rained" together with "rain wets the road every day" forces "the road is wet". The same goes for the cleaner.
- "Wet" together with "not wet" forces a contradiction. This is the clash.
- "The road is wet" together with "rain wets the road" does **not** force "it rained". The file gives a world that shows it: a wet road and no rain.

## The map

Rain starts at 20 to 40%, the cleaner at 5 to 15%, and anything else that wets roads at 0 to 10%. The two general rules are certain. The lines from rain to wet and from cleaner to wet are proved rules, carrying the proofs above.

## What the tests show

| Test | Faith in "it rained" |
|---|---|
| Before looking | 20 to 40% |
| The road is wet | 51.5 to 93.1% |
| The road is wet and a cleaner passed | 20 to 40% |
| The road is wet, with the map written in another order | 51.5 to 93.1% |
| One witness (80 to 95%) saw rain, another (60 to 90%) saw a dry road | 28.5 to 89% |
| Rain and cleaner each rest only on the other | 0% |
| Rain starts at "no idea" (0 to 100%), and the road is wet | 0 to 100% |

The last row shows that a "no idea" start learns nothing from the wet road.

When rain and a dry road are both held as certain, the answer is **impossible**. The file names five culprits: the two certain items and the three rules that join them. An unrelated item about cleaners is not named.
