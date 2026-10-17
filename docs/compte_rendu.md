# Compte rendu — Exercice ClinicalPredictor

**Module :** Génie logiciel et IA — FSSM  
**Support :** Pr. Soukaina Mjahed, chapitre 5, exercice page 147.

## 1. Implémentation de ClinicalPredictor

La solution minimale demandée par l'énoncé est :

```python
class ClinicalPredictor:
    def __init__(self, model):
        self._model = model

    def diagnose(self, patient_data):
        prediction = self._model.predict(patient_data)
        return "Infecté" if prediction >= 0.5 else "Sain"
```

Le constructeur reçoit une dépendance : le modèle déjà entraîné. Il ne le crée
pas et ne l'entraîne pas. La méthode `diagnose` lui transmet les données d'un
patient puis transforme son score en une étiquette. L'égalité au seuil est
incluse dans « Infecté » : `0.5` donne bien « Infecté ».

La version du dépôt ajoute des validations : `predict` doit être appelable et
son résultat doit être un nombre réel scalaire, fini et compris entre 0 et 1.
Un résultat invalide provoque une erreur explicite au lieu d'un diagnostic
trompeur. La disponibilité de paramètres déjà entraînés relève du modèle :
les deux modèles fournis refusent une prédiction avant leur entraînement.
Le prédicteur n'exige pas un attribut particulier tel que `is_trained` pour
rester compatible avec d'autres implémentations.

### Contrat de predict

Dans ce projet, `predict(patient_data)` reçoit **un seul patient** et renvoie
**un score scalaire associé à la classe infectée**, entre 0 et 1.
La présence d'une méthode appelée `predict` ne suffit pas si son contrat diffère :
certains modèles externes renvoient des classes ou des tableaux. Il faudrait
alors un adaptateur qui extrait le score de la classe positive d'un seul patient.
Cet adaptateur n'est pas nécessaire aux deux modèles de la démonstration.

## 2. Concept POO : polymorphisme

Le **polymorphisme** permet d'utiliser une interface commune avec des objets de
classes différentes. `ClinicalPredictor` appelle toujours `predict`, alors que
le calcul dépend du modèle concret : régression logistique ou réseau de neurones.

```python
from virus_diag.core.dataset import Dataset
from virus_diag.core.logistic_regression import LogisticRegression
from virus_diag.core.neural_network import NeuralNetwork
from virus_diag.pipeline.predictor import ClinicalPredictor
from virus_diag.pipeline.trainer import Trainer

dataset = Dataset.from_csv("virus_diag/data/patient_data.csv")
patient = {"temperature": 39.1, "toux": 1, "fatigue": 1}

for model in (LogisticRegression(), NeuralNetwork()):
    Trainer(model).train(dataset)
    predictor = ClinicalPredictor(model)
    print(predictor.diagnose(patient))
```

Les modèles fournis héritent de la classe abstraite `Model`, ce qui formalise
leurs méthodes communes. Toutefois, `ClinicalPredictor` ne vérifie pas
`isinstance(model, Model)` : le **duck typing** de Python autorise aussi un objet
indépendant possédant une méthode `predict` compatible. Le test
`test_duck_typing_without_inheritance_or_train` démontre ce cas.

Il faut distinguer trois notions :

| Notion | Application dans le projet |
| --- | --- |
| Polymorphisme | Même appel `predict`, calcul différent selon le modèle |
| Injection de dépendance | Le modèle est fourni au constructeur du prédicteur |
| Abstraction | `Model` décrit l'interface commune des modèles de démonstration |

## 3. Pourquoi séparer prédiction et entraînement ?

Cette séparation applique le **principe de responsabilité unique** : chaque
classe a une raison principale de changer.

| Composant | Responsabilité | Ce qui peut évoluer |
| --- | --- | --- |
| `Trainer` | Coordonner l'apprentissage à partir des exemples étiquetés | Nombre d'époques, optimiseur, validation des données |
| Modèle | Calculer les scores et apprendre ses paramètres | Algorithme et architecture |
| `ClinicalPredictor` | Convertir un score en diagnostic selon la règle de l'énoncé | Règle de décision ou présentation du résultat |
| `Evaluator` | Mesurer les résultats sur des données distinctes | Métriques utilisées |

Cette conception apporte :

- **Maintenabilité :** modifier la procédure d'entraînement n'impose pas de
  modifier le code du diagnostic.
- **Testabilité :** un petit objet renvoyant un score connu permet de tester la
  règle de décision, notamment le seuil, sans lancer un apprentissage.
- **Réutilisation :** le même prédicteur accepte plusieurs modèles compatibles.
- **Efficacité :** un modèle entraîné peut servir à plusieurs diagnostics ;
  chaque appel ne recommence pas l'apprentissage.
- **Déploiement :** dans une application plus complète, l'entraînement peut être
  exécuté hors ligne et le modèle chargé dans un service de prédiction.
- **Stabilité :** l'inférence ne met pas à jour les paramètres ; une nouvelle
  version du modèle peut être évaluée avant son remplacement.

La démonstration exécute les deux phases successivement dans le même programme
pour être reproductible. Cela ne les couple pas : `DiagnosisAPI` reçoit le
modèle déjà entraîné et ne connaît pas `Trainer`. La sauvegarde et le chargement
des paramètres seraient une extension ; ils ne sont pas implémentés ici.

## 4. Architecture

```mermaid
classDiagram
    class Model {
        <<abstract>>
        train(dataset, optimizer, epochs)
        predict(patient_data)
    }
    class LogisticRegression
    class NeuralNetwork
    class Trainer {
        train(dataset, epochs)
    }
    class ClinicalPredictor {
        diagnose(patient_data)
    }
    class DiagnosisAPI {
        diagnose(patient_data)
    }
    Model <|-- LogisticRegression
    Model <|-- NeuralNetwork
    Trainer --> Model : entraîne
    ClinicalPredictor ..> Model : utilise predict, héritage facultatif
    DiagnosisAPI --> ClinicalPredictor : délègue
```

Le prétraitement utilise une transformation fixe de la température `(t - 35) / 7`
et deux indicateurs binaires. Les mêmes transformations sont appliquées en
apprentissage et en inférence. Aucun paramètre de prétraitement n'est ajusté
sur le groupe test. Le réseau possède une couche cachée de quatre neurones et
utilise une graine fixe pour rendre la démonstration reproductible.

## 5. Vérification et limites

Les 14 tests contrôlent le seuil, les scores invalides, le duck typing, la
transmission du patient, l'absence d'entraînement dans le prédicteur, les deux
modèles, le prétraitement, la séparation des données et les métriques. Ils se
lancent avec `python -m unittest discover -s tests -v`.

Le workflow GitHub Actions exécute aussi les deux démonstrations. Les données
contiennent seulement 16 exemples inventés : 12 pour l'apprentissage et 4 pour
l'évaluation. Les résultats illustrent un fonctionnement logiciel, sans valider
un modèle clinique ni une capacité de généralisation. Les doublures à score fixe
des tests sont explicitement des objets de test, pas des modèles entraînés.

Le cœur de la réponse à l'exercice reste `ClinicalPredictor` et les explications
des sections 2 et 3. Les modèles et les modules autour de ce cœur constituent une
extension exécutable du schéma architectural fourni dans le cours.
