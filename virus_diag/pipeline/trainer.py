"""Coordination de l'apprentissage, indépendante du diagnostic."""

from virus_diag.core.optimizer import GradientDescent
from virus_diag.pipeline.builder import VirusModelBuilder


class Trainer:
    def __init__(self, model, optimizer=None):
        self.model = model
        self.optimizer = optimizer if optimizer is not None else GradientDescent()

    def build_system(self, dataset, epochs=1500, builder=None):
        """Directeur : ordonner les étapes de construction."""
        if builder is None:
            builder = VirusModelBuilder()
        return (builder.reset()
                .with_data(dataset)
                .with_model(self.model)
                .with_optimizer(self.optimizer)
                .build(epochs))

    def train(self, dataset, epochs=1500):
        """Conserver le retour historique pour les clients existants."""
        self.build_system(dataset, epochs)
        return self.model
