# Picking a cutoff when errors have different costs

A missed positive costs five units. A false alarm costs one. At what score should a detector trigger?

```py
from cutoff import choose
print(choose([(0.9,1), (0.8,0), (0.6,1), (0.4,0)], miss=5, alarm=1))
# (0.6, 1)
```

The result is the inclusive threshold and total validation cost. Positive infinity means reject everything. Tied scores move together and ties in cost favor fewer alerts. Select on validation data and measure final cost on a separate test set.

Run `python3 -m unittest`. The tests compare the sweep with exhaustive search.
