from inspection.solver import Case, frontier, choices, replay, experiment
from inspection.__main__ import load
from itertools import product
import random, unittest


class Plans(unittest.TestCase):
    def setUp(self):
        self.t = load("samples/validation.csv")
        self.l = load("samples/next.csv")

    def test_budget(self):
        r = experiment(self.t, self.l, 26)
        self.assertEqual(r["by_queue"]["validation"]["loss"], 29)
        self.assertEqual(r["shared"]["validation"]["loss"], 81)
        self.assertEqual(r["by_queue"]["later"]["overrun"], 3)

    def test_tied_block(self):
        self.assertEqual([x.minutes for x in choices(self.t["brake"])], [0, 8, 18, 25])

    def test_off(self):
        p = frontier(self.t, 0)
        self.assertEqual(p[0][0], 110)
        self.assertTrue(all(v.cutoff is None for v in p[0][1].values()))

    def test_later_labels_do_not_choose_cutoffs(self):
        self.assertEqual(
            experiment(self.t, self.t, 26)["by_queue"]["validation"],
            experiment(self.t, self.l, 26)["by_queue"]["validation"],
        )

    def test_exhaustive(self):
        rng = random.Random(23)
        for _ in range(60):
            q = {
                k: [
                    Case(
                        rng.randrange(4),
                        rng.randrange(2),
                        rng.randint(1, 9),
                        rng.randint(1, 15),
                        rng.randint(0, 4),
                    )
                    for i in range(5)
                ]
                for k in "abc"
            }
            plans = frontier(q, 35)
            brute = [
                (sum(x.loss for x in combo), sum(x.minutes for x in combo))
                for combo in product(*(choices(rows) for rows in q.values()))
            ]
            for limit in range(36):
                spent = max(m for m in plans if m <= limit)
                self.assertEqual(
                    (plans[spent][0], spent), min(p for p in brute if p[1] <= limit)
                )

    def test_replay(self):
        for group in self.t.values():
            for p in choices(group):
                self.assertEqual(replay(group, p.cutoff), p)

    def test_reject(self):
        with self.assertRaises(ValueError):
            Case(1, 0, 0, 1, 1)
        with self.assertRaises(ValueError):
            frontier(self.t, -1)
        with self.assertRaises(ValueError):
            experiment(self.t, {}, 1)
