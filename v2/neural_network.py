"""ITKODERS AI V2: a tiny neural network implemented from scratch.

Only Python's standard library is used. No PyTorch, TensorFlow, or external AI API.
This educational MLP uses one tanh hidden layer and sigmoid output units.
"""
import json
import math
import random
from pathlib import Path


class NeuralNetwork:
    """Fully connected MLP with manual forward/backward propagation."""

    FORMAT_VERSION = 1

    def __init__(self, input_size, hidden_size, output_size, seed=42):
        for name, value in (
            ("input_size", input_size),
            ("hidden_size", hidden_size),
            ("output_size", output_size),
        ):
            if not isinstance(value, int) or value < 1:
                raise ValueError(name + " must be a positive integer")

        self.input_size = input_size
        self.hidden_size = hidden_size
        self.output_size = output_size
        rng = random.Random(seed)

        scale1 = math.sqrt(2.0 / (input_size + hidden_size))
        scale2 = math.sqrt(2.0 / (hidden_size + output_size))
        self.weights1 = [
            [rng.uniform(-scale1, scale1) for _ in range(input_size)]
            for _ in range(hidden_size)
        ]
        self.biases1 = [0.0 for _ in range(hidden_size)]
        self.weights2 = [
            [rng.uniform(-scale2, scale2) for _ in range(hidden_size)]
            for _ in range(output_size)
        ]
        self.biases2 = [0.0 for _ in range(output_size)]

    @staticmethod
    def _sigmoid(value):
        if value >= 0:
            return 1.0 / (1.0 + math.exp(-value))
        exp_value = math.exp(value)
        return exp_value / (1.0 + exp_value)

    def _check_vector(self, values, expected, name):
        if len(values) != expected:
            raise ValueError(name + " must contain " + str(expected) + " numbers")
        result = [float(value) for value in values]
        if not all(math.isfinite(value) for value in result):
            raise ValueError(name + " must contain finite numbers")
        return result

    def _forward(self, inputs):
        x = self._check_vector(inputs, self.input_size, "inputs")
        hidden = []
        for neuron in range(self.hidden_size):
            total = self.biases1[neuron]
            for i in range(self.input_size):
                total += self.weights1[neuron][i] * x[i]
            hidden.append(math.tanh(total))

        outputs = []
        for neuron in range(self.output_size):
            total = self.biases2[neuron]
            for j in range(self.hidden_size):
                total += self.weights2[neuron][j] * hidden[j]
            outputs.append(self._sigmoid(total))
        return x, hidden, outputs

    def predict(self, inputs):
        """Return output probabilities (one value per output neuron)."""
        return self._forward(inputs)[2]

    def train(self, samples, epochs=1000, learning_rate=0.3, seed=123):
        """Train with manual backpropagation and stochastic gradient descent."""
        if not isinstance(epochs, int) or epochs < 1:
            raise ValueError("epochs must be a positive integer")
        if not math.isfinite(float(learning_rate)) or learning_rate <= 0:
            raise ValueError("learning_rate must be a positive finite number")

        prepared = []
        for inputs, targets in samples:
            x = self._check_vector(inputs, self.input_size, "sample inputs")
            y = self._check_vector(targets, self.output_size, "sample targets")
            if any(value < 0.0 or value > 1.0 for value in y):
                raise ValueError("targets must be between 0 and 1")
            prepared.append((x, y))
        if not prepared:
            raise ValueError("at least one training sample is required")

        rng = random.Random(seed)
        history = []
        for _ in range(epochs):
            rng.shuffle(prepared)
            total_loss = 0.0
            for inputs, targets in prepared:
                x, hidden, outputs = self._forward(inputs)
                output_deltas = []
                for k in range(self.output_size):
                    error = outputs[k] - targets[k]
                    total_loss += 0.5 * error * error / self.output_size
                    output_deltas.append(error * outputs[k] * (1.0 - outputs[k]))

                # Compute hidden gradients before changing output weights.
                hidden_deltas = []
                for j in range(self.hidden_size):
                    downstream = 0.0
                    for k in range(self.output_size):
                        downstream += self.weights2[k][j] * output_deltas[k]
                    hidden_deltas.append(downstream * (1.0 - hidden[j] * hidden[j]))

                for k in range(self.output_size):
                    for j in range(self.hidden_size):
                        self.weights2[k][j] -= learning_rate * output_deltas[k] * hidden[j]
                    self.biases2[k] -= learning_rate * output_deltas[k]

                for j in range(self.hidden_size):
                    for i in range(self.input_size):
                        self.weights1[j][i] -= learning_rate * hidden_deltas[j] * x[i]
                    self.biases1[j] -= learning_rate * hidden_deltas[j]

            history.append(total_loss / len(prepared))
        return history

    def save(self, path):
        """Save learned parameters as a portable JSON file."""
        data = {
            "format_version": self.FORMAT_VERSION,
            "architecture": {
                "input_size": self.input_size,
                "hidden_size": self.hidden_size,
                "output_size": self.output_size,
            },
            "weights1": self.weights1,
            "biases1": self.biases1,
            "weights2": self.weights2,
            "biases2": self.biases2,
        }
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path):
        """Load a model saved by save()."""
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("format_version") != cls.FORMAT_VERSION:
            raise ValueError("unsupported model file version")
        architecture = data["architecture"]
        model = cls(
            architecture["input_size"],
            architecture["hidden_size"],
            architecture["output_size"],
        )
        model.weights1 = data["weights1"]
        model.biases1 = data["biases1"]
        model.weights2 = data["weights2"]
        model.biases2 = data["biases2"]
        if (
            len(model.weights1) != model.hidden_size
            or any(len(row) != model.input_size for row in model.weights1)
            or len(model.biases1) != model.hidden_size
            or len(model.weights2) != model.output_size
            or any(len(row) != model.hidden_size for row in model.weights2)
            or len(model.biases2) != model.output_size
        ):
            raise ValueError("model parameter dimensions are invalid")
        return model
