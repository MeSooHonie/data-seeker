# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Cross-check the reuse classifier independently of the paging experiment."""

import math
import unittest

from reuse_net import ReuseNet, _sigmoid, _bce


class ReuseNetTests(unittest.TestCase):
    def test_every_gradient_by_central_difference(self):
        net = ReuseNet()
        self.assertEqual(len(net._params), 81)
        x = (0.7, -0.2, 0.1, 0.65, -1.0, 0.3, 0.8, 0.14)
        h = 1e-5
        for y in (0, 1):
            grad = [0.0] * len(net._params)
            net._accumulate(x, y, grad)
            # Independently evaluate log loss through probabilities, avoiding
            # the internal loss helper and its logit-domain formula.
            def objective():
                p = net.predict(x)
                return -math.log(p if y else 1.0 - p)

            self.assertAlmostEqual(objective(), net.loss(x, y), places=13)
            for j, original in enumerate(net._params):
                net._params[j] = original + h
                plus = objective()
                net._params[j] = original - h
                minus = objective()
                net._params[j] = original
                self.assertAlmostEqual(grad[j], (plus - minus) / (2 * h), delta=1e-8)

    def test_stability_and_bounds(self):
        for z in (-1e6, -800.0, -50.0, 0.0, 50.0, 800.0, 1e6):
            self.assertTrue(0.0 <= _sigmoid(z) <= 1.0)
            self.assertAlmostEqual(_sigmoid(z) + _sigmoid(-z), 1.0)
            self.assertAlmostEqual(_bce(z, 0) - _bce(z, 1), z)
            self.assertTrue(0 <= _bce(z, 1) < math.inf)
        self.assertGreater(_bce(50.0, 1), 0)
        self.assertEqual(_bce(-1e6, 1), 1e6)
        self.assertEqual(_bce(0, 0), math.log(2))

    def test_learns_nonlinear_xor_reproducibly(self):
        cases = [((u, v), int(u != v)) for u in (-1, 1) for v in (-1, 1)]
        data = cases * 64
        a = ReuseNet(width=2).fit(data, epochs=16, batch_size=15)
        b = ReuseNet(width=2).fit(iter(data), epochs=16, batch_size=15)
        self.assertEqual(data, cases * 64)
        self.assertEqual(a._params, b._params)
        for x, y in cases:
            self.assertLess(a.loss(x, y), 0.1)
            self.assertLess(abs(a.predict(x) - y), 0.1)

    def test_one_adam_step_uses_mean_and_bias_correction(self):
        net = ReuseNet(width=1, hidden=1)
        net._params[:] = [0.0] * 4
        net.fit([((0,), 1), ((0,), 1), ((0,), 0)], epochs=1, batch_size=32)
        self.assertEqual(net._params[:-1], [0.0] * 3)
        self.assertAlmostEqual(net._params[-1], 0.01 / (1 + 6e-8), places=14)

    def test_rejects_invalid_data_before_training(self):
        net = ReuseNet(width=2)
        original = net._params[:]
        for x in [(), (1,), (0, math.inf), (math.nan, 0), (1e300, 2)]:
            with self.assertRaises(ValueError):
                net.predict(x)
        for options in [{"epochs": 0}, {"batch_size": -1}, {"epochs": True}]:
            with self.assertRaises(ValueError):
                net.fit([((0, 1), 1)], **options)
        for data in [[], [((0, 1), 1), ((1, 0), 0.5)]]:
            with self.assertRaises(ValueError):
                net.fit(data)
        self.assertEqual(net._params, original)


if __name__ == "__main__":
    unittest.main()
