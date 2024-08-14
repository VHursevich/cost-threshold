# Twenty-six minutes in the bike workshop

Different inspection queues share one mechanic. The scores come from different instruments. A high score for a lamp and a high score for a wheel can imply quite different costs.

~~~sh
python3 -m inspection samples/validation.csv samples/next.csv --minutes 26
~~~

In this invented allocation problem the best validation plan uses 24 minutes. The two remaining minutes cannot buy another inspection. Both cases at a brake score of 0.68 move together. On the following shift the same policy needs 29 minutes.

| Policy | Validation loss | Next shift loss | Next shift overrun |
| --- | ---: | ---: | ---: |
| Shared threshold of 0.80 | 81 | 43 | 3 min |
| Brake 0.68, wheel 0.87, lamp queue off | 29 | 29 | 3 min |

This is a cost-model exercise using fictional numbers. A cutoff learned on one shift cannot enforce a hard deadline on future arrivals. Both policies report their overruns without changing decisions after seeing the answers.

## Inputs and outputs

Each CSV row gives queue, score, binary fault indicator, positive inspection minutes, loss for a missed fault and loss for a false alarm. Times and losses are integers and losses cannot be negative. Correct decisions cost zero loss. Every selected item uses time. Add --json for counts, thresholds, time and the entire efficient budget curve.

## Why dynamic programming?

Each queue offers exactly one choice for each tied score block, plus the choice to inspect nothing. Sweeping the blocks produces candidate pairs of minutes and loss. Combine one queue at a time, keeping the cheapest plan for each attainable minute count. Discard a plan if a faster plan already costs the same or less. Any later choice can be added to that faster plan, so discarding the slower one is safe.

This is a multiple-choice knapsack problem. Work grows with the integer time budget and number of candidate cutoffs. The pruning only helps when many choices are dominated. For a single unbudgeted queue, cutoff.choose still returns a threshold and total loss directly.

Run `python3 -m unittest` to compare the optimizer with exhaustive search over 60 seeded queue sets and 36 budgets per set. Python 3.10+ and the standard library suffice.
