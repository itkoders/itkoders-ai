"""Small standard-library tests for the ITKODERS AI V2 network."""
import tempfile
import unittest
from pathlib import Path

from neural_network import NeuralNetwork


XOR_DATA = [
    ([0.0, 0.0], [0.0]),
    ([0.0, 1.0], [1.0]),
    ([1.0, 0.0], [1.0]),
    ([1.0, 1.0], [0.0]),
]


class NeuralNetworkTests(unittest.TestCase):
    def make_trained_model(self):
        model = NeuralNetwork(2, 4, 1, seed=42)
        model.train(XOR_DATA, epochs=12000, learning_rate=0.5, seed=42)
        return model

    def test_learns_xor(self):
        model = self.make_trained_model()
        for inputs, expected in XOR_DATA:
            probability = model.predict(inputs)[0]
            predicted = 1 if probability >= 0.5 else 0
            self.assertEqual(predicted, int(expected[0]))

    def test_save_and_load_keeps_predictions(self):
        model = self.make_trained_model()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "model.json"
            model.save(path)
            restored = NeuralNetwork.load(path)
            for inputs, _expected in XOR_DATA:
                self.assertAlmostEqual(
                    model.predict(inputs)[0],
                    restored.predict(inputs)[0],
                    places=12,
                )

    def test_rejects_wrong_input_size(self):
        model = NeuralNetwork(2, 4, 1)
        with self.assertRaises(ValueError):
            model.predict([1.0])

    def test_rejects_invalid_training_targets(self):
        model = NeuralNetwork(2, 4, 1)
        with self.assertRaises(ValueError):
            model.train([([0.0, 1.0], [2.0])], epochs=1)


if __name__ == "__main__":
    unittest.main()
