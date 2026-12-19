"""Construction progressive du système de diagnostic."""

from virus_diag.core.optimizer import GradientDescent
from virus_diag.pipeline.system import VirusDiagnosisSystem
from virus_diag.utils.preprocessing import preprocess


class VirusModelBuilder:
    def __init__(self):
        self.reset()

    def reset(self):
        self._dataset = None
        self._model = None
        self._optimizer = None
        return self

    def with_data(self, dataset):
        if not dataset.patients or len(dataset.patients) != len(dataset.labels):
            raise ValueError("Les patients et étiquettes doivent être non vides et alignés.")
        for patient, label in zip(dataset.patients, dataset.labels):
            preprocess(patient)
            if label not in (0, 1):
                raise ValueError("L'étiquette doit valoir 0 ou 1.")
        self._dataset = dataset
        return self

    def with_model(self, model):
        self._model = model
        return self

    def with_optimizer(self, optimizer):
        self._optimizer = optimizer
        return self

    def build(self, epochs=1500):
        if self._dataset is None or self._model is None:
            raise ValueError("Données et modèle requis.")
        if isinstance(epochs, bool) or not isinstance(epochs, int) or epochs <= 0:
            raise ValueError("Le nombre d'époques doit être un entier positif.")
        optimizer = self._optimizer if self._optimizer is not None else GradientDescent()
        self._model.train(self._dataset, optimizer, epochs)
        system = VirusDiagnosisSystem(self._model)
        self.reset()
        return system
