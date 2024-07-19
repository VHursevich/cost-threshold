import unittest, random, math
from cutoff import choose


class Costs(unittest.TestCase):
    def test_exhaustive(self):
        r = random.Random(18)
        for _ in range(80):
            a = [(r.randrange(7), r.randrange(2)) for _ in range(16)]
            expected = min(
                (sum(5 * (x < t and y == 1) + (x >= t and y == 0) for x, y in a), -t)
                for t in [math.inf, *range(7)]
            )
            t, c = choose(a, miss=5, alarm=1)
            self.assertEqual((c, -t), expected)

    def test_all_negative(self):
        self.assertTrue(math.isinf(choose([(1, 0)], miss=4, alarm=1)[0]))
