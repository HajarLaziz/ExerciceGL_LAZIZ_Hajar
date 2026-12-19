"""Produit du Builder et contexte du patron Strategy."""

from virus_diag.core.model import Model
from virus_diag.pipeline.evaluator import Evaluator
from virus_diag.pipeline.predictor import ClinicalPredictor


class VirusDiagnosisSystem:
    def __init__(self, strategy: Model):
        self.set_strategy(strategy)

    def set_strategy(self, strategy: Model):
        """Installer une stratégie déjà entraînée, sans relancer son apprentissage."""
        if not callable(getattr(strategy, "predict", None)):
            raise TypeError("La stratégie doit fournir predict().")
        self._strategy = strategy

    def predict(self, patient_data):
        return self._strategy.predict(patient_data)

    def diagnose(self, patient_data):
        return ClinicalPredictor(self).diagnose(patient_data)

    def evaluate(self, dataset):
        return Evaluator().evaluate(self, dataset)
