"""Train the first ITKODERS AI V2 network on the XOR logic task."""
from pathlib import Path

from neural_network import NeuralNetwork


TRAINING_DATA = [
    ([0.0, 0.0], [0.0]),
    ([0.0, 1.0], [1.0]),
    ([1.0, 0.0], [1.0]),
    ([1.0, 1.0], [0.0]),
]


def main():
    model = NeuralNetwork(input_size=2, hidden_size=4, output_size=1, seed=42)
    history = model.train(
        TRAINING_DATA,
        epochs=12000,
        learning_rate=0.5,
        seed=42,
    )

    model_path = Path(__file__).with_name("xor_model.json")
    model.save(model_path)

    print("ITKODERS AI V2 — birinchi neyron tarmoq")
    print("O‘qitish tugadi.")
    print("Boshlang‘ich xato:", round(history[0], 6))
    print("Yakuniy xato:", round(history[-1], 6))
    print()
    print("Sinov natijalari:")
    for inputs, expected in TRAINING_DATA:
        probability = model.predict(inputs)[0]
        predicted = 1 if probability >= 0.5 else 0
        print(
            str(inputs),
            "->",
            predicted,
            "| ehtimollik:",
            round(probability, 4),
            "| kutilgan javob:",
            int(expected[0]),
        )

    print()
    print("Model saqlandi:", model_path)


if __name__ == "__main__":
    main()
