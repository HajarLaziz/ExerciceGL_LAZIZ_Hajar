"""Erreur volontaire du chapitre 7, à retirer après observation du pipeline."""

from virus_diag.pipeline.predictor import ClinicalPredictor


def test_demonstration_echec_volontaire():
    class ModelAtThreshold:
        def predict(self, patient_data):
            return 0.5

    # Attente volontairement fausse : le cours exige Infecté au seuil 0.5.
    assert ClinicalPredictor(ModelAtThreshold()).diagnose({}) == "Sain"
