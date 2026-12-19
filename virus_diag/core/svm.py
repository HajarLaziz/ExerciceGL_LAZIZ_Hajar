"""SVM linéaire à marge souple, entraîné par sous-gradient."""

from virus_diag.core.model import Model, sigmoid
from virus_diag.utils.preprocessing import preprocess


class LinearSVM(Model):
    def __init__(self):
        super().__init__()
        self._weights = [0.0] * 3
        self._bias = 0.0

    def _margin(self, values):
        return sum(w * x for w, x in zip(self._weights, values)) + self._bias

    def train(self, dataset, optimizer, epochs):
        features = [preprocess(patient) for patient in dataset.patients]
        for _ in range(epochs):
            for values, label in zip(features, dataset.labels):
                y = 2 * label - 1
                # La perte hinge intervient uniquement sous la marge unitaire.
                active = y if y * self._margin(values) < 1 else 0
                self._weights = [
                    optimizer.update(w, 0.001 * w - active * x)
                    for w, x in zip(self._weights, values)
                ]
                self._bias = optimizer.update(self._bias, -active)

        self._trained = True

    def predict(self, patient_data):
        self._require_trained()
        # Score non calibré : une marge nulle correspond au seuil 0.5.
        return sigmoid(self._margin(preprocess(patient_data)))
