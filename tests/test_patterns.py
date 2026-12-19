from unittest.mock import Mock

import pytest

from tests.test_pipeline import DATA, HEALTHY, INFECTED
from virus_diag.app.interface_clinique import MODELS
from virus_diag.core.dataset import Dataset
from virus_diag.pipeline.builder import VirusModelBuilder
from virus_diag.pipeline.system import VirusDiagnosisSystem
from virus_diag.pipeline.trainer import Trainer


def test_builder_requires_data_and_model():
    builder = VirusModelBuilder()
    with pytest.raises(ValueError):
        builder.build()
    with pytest.raises(ValueError):
        builder.with_data(Dataset.from_csv(DATA)).build()


def test_builder_resets_and_passes_configuration():
    builder = VirusModelBuilder()
    model, optimizer = Mock(), Mock()
    dataset = Dataset.from_csv(DATA)
    system = Trainer(model, optimizer).build_system(dataset, 3, builder)
    assert isinstance(system, VirusDiagnosisSystem)
    model.train.assert_called_once_with(dataset, optimizer, 3)
    with pytest.raises(ValueError):
        builder.build()


def test_switch_preserves_context_and_does_not_retrain():
    first, second = Mock(), Mock()
    first.predict.return_value = 0.1
    second.predict.return_value = 0.5
    system = VirusDiagnosisSystem(first)
    assert system.diagnose(HEALTHY) == "Sain"
    system.set_strategy(second)
    assert system.diagnose(HEALTHY) == "Infecté"
    with pytest.raises(TypeError):
        system.set_strategy(None)
    assert system.predict(HEALTHY) == 0.5
    first.train.assert_not_called()
    second.train.assert_not_called()


@pytest.mark.parametrize("name", ["logistic", "neural", "svm"])
def test_strategy_pipeline(name):
    model = MODELS[name]()
    with pytest.raises(RuntimeError):
        model.predict(HEALTHY)
    system = Trainer(model).build_system(Dataset.from_csv(DATA))
    assert system.diagnose(HEALTHY) == "Sain"
    assert system.diagnose(INFECTED) == "Infecté"
    assert system.evaluate(Dataset.from_csv(DATA, "test"))["accuracy"] >= 0.75
