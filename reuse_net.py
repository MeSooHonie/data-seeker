# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Small binary classifier for short-term expert reuse, in pure Python.

Features must be available when choosing a victim. Only the training labels
may look ahead. The network estimates a reuse probability for one candidate
at a time. It never changes the router's chosen experts or their outputs.
"""

import math
import random


def _positive_int(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive integer.")
    return value


def _sigmoid(z):
    tail = math.exp(-abs(z))
    return (1.0 if z >= 0 else tail) / (1.0 + tail)


def _bce(z, label):
    """Binary cross-entropy directly from a logit, stable even for |z| >> 1."""
    margin = -z if label else z
    return max(0.0, margin) + math.log1p(math.exp(-abs(margin)))


class ReuseNet:
    """One tanh layer and one sigmoid output. Default size is 81 scalars."""

    def __init__(self, width=8, hidden=8, seed=27):
        self.width = _positive_int(width, "width")
        self.hidden = _positive_int(hidden, "hidden")
        self._rng = random.Random(seed)
        self._head = (width + 1) * hidden
        # Glorot uniform weights. A bias follows each neuron's weights.
        self._params = []
        for fan_in, fan_out in ((width, hidden), (hidden, 1)):
            limit = math.sqrt(6.0 / (fan_in + fan_out))
            for _ in range(fan_out):
                self._params.extend(self._rng.uniform(-limit, limit) for _ in range(fan_in))
                self._params.append(0.0)

    def _features(self, x):
        values = tuple(float(value) for value in x)
        if len(values) != self.width or not all(abs(v) <= 1e100 for v in values):
            raise ValueError(f"Expected {self.width} finite, scaled features.")
        return values

    @staticmethod
    def _label(y):
        if y not in (0, 1):
            raise ValueError("Expected a binary reuse label.")
        return int(y)

    def _forward(self, x):
        p, width = self._params, self.width
        activations = []
        z = p[-1]
        for j in range(self.hidden):
            start = j * (width + 1)
            s = p[start + width]
            for k, value in enumerate(x):
                s += p[start + k] * value
            a = math.tanh(s)
            activations.append(a)
            z += p[self._head + j] * a
        return activations, z

    def predict(self, x):
        """Predict P(reused within the horizon specified by the training labels)."""
        return _sigmoid(self._forward(self._features(x))[1])

    def loss(self, x, y):
        """Binary cross-entropy for a single labeled example."""
        return _bce(self._forward(self._features(x))[1], self._label(y))

    def _accumulate(self, x, y, gradient):
        activations, z = self._forward(x)
        # d(BCE)/dz = sigmoid(z) - y. Preserve small derivatives for y=1.
        delta = -_sigmoid(-z) if y else _sigmoid(z)
        gradient[-1] += delta
        for j, a in enumerate(activations):
            gradient[self._head + j] += delta * a
            local = delta * self._params[self._head + j] * (1.0 - a * a)
            start = j * (self.width + 1)
            gradient[start + self.width] += local
            for k, value in enumerate(x):
                gradient[start + k] += local * value

    def fit(self, examples, epochs=8, batch_size=32):
        """Train on shuffled minibatches using Adam. Each fit resets moments."""
        _positive_int(epochs, "epochs")
        _positive_int(batch_size, "batch_size")
        data = [(self._features(x), self._label(y)) for x, y in examples]
        if not data:
            raise ValueError("Provide at least one training example.")
        size = len(self._params)
        first = [0.0] * size
        second = [0.0] * size
        beta1, beta2, rate, eps = 0.9, 0.999, 0.01, 1e-8
        step = 0
        for _ in range(epochs):
            self._rng.shuffle(data)
            for start in range(0, len(data), batch_size):
                batch = data[start:start + batch_size]
                gradient = [0.0] * size
                for x, y in batch:
                    self._accumulate(x, y, gradient)
                step += 1
                c1, c2 = 1.0 - beta1 ** step, 1.0 - beta2 ** step
                for j, total in enumerate(gradient):
                    g = total / len(batch)
                    first[j] = beta1 * first[j] + (1.0 - beta1) * g
                    second[j] = beta2 * second[j] + (1.0 - beta2) * g * g
                    self._params[j] -= rate * (first[j] / c1) / (math.sqrt(second[j] / c2) + eps)
        return self
