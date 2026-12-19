# VirusDiag — Génie logiciel et IA

[![CI-CD](https://github.com/HajarLaziz/ExerciceGL_LAZIZ_Hajar/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/HajarLaziz/ExerciceGL_LAZIZ_Hajar/actions/workflows/ci-cd.yml)

## Chapitre 9 — Builder et Strategy

Trainer dirige VirusModelBuilder. Le produit VirusDiagnosisSystem délègue la prédiction
à une stratégie Model et conserve la même règle de diagnostic après un changement.

```python
from virus_diag.core.dataset import Dataset
from virus_diag.core.logistic_regression import LogisticRegression
from virus_diag.core.svm import LinearSVM
from virus_diag.pipeline.trainer import Trainer

data = Dataset.from_csv("virus_diag/data/patient_data.csv")
system = Trainer(LogisticRegression()).build_system(data)
patient = {"temperature": 39.1, "toux": 1, "fatigue": 1}
print(system.diagnose(patient))
system.set_strategy(Trainer(LinearSVM()).train(data))
print(system.diagnose(patient))
```

La commande `python -m virus_diag.app.interface_clinique --model svm` accepte
aussi `logistic` et `neural`. Le score du SVM est une transformation de la marge,
sans calibration probabiliste. Les données sont fictives.

## Chapitre 7 : pipeline GitHub au push

Le pipeline **lint → test → build → deploy** est défini dans
[ci-cd.yml](.github/workflows/ci-cd.yml). Installer les outils avec
`python -m pip install -r requirements.txt`, puis lancer `python -m pytest -v`.
Le programme reste sans dépendance d'exécution externe ; requirements.txt
contient les outils de validation et de construction.

Voir [les étapes Git/CI-CD](docs/ci_cd.md),
[les Pull Requests](https://github.com/HajarLaziz/ExerciceGL_LAZIZ_Hajar/pulls?q=is%3Apr)
et [la distribution déployée](https://hajarlaziz.github.io/ExerciceGL_LAZIZ_Hajar/).

## Exécuter le projet

```bash
git clone https://github.com/HajarLaziz/ExerciceGL_LAZIZ_Hajar.git
cd ExerciceGL_LAZIZ_Hajar
python -m virus_diag.app.interface_clinique
python -m virus_diag.app.interface_clinique --model neural
python -m unittest discover -s tests -v
```

Les commandes s'exécutent depuis la racine du dépôt. Aucun `pip install`
n'est nécessaire. Sous Windows, `py` peut remplacer `python`.

## Réponses à l'exercice

1. **ClinicalPredictor** reçoit un modèle déjà entraîné et appelle sa méthode
   `predict(patient_data)`. `diagnose()` renvoie **« Infecté » si le score est
   supérieur ou égal à 0.5**, et **« Sain » sinon**.
   Voir [le code](virus_diag/pipeline/predictor.py).
2. **Le polymorphisme** permet de changer de modèle sans modifier le prédicteur.
   En Python, le **duck typing** permet même de fournir un objet qui n'hérite pas
   de `Model`, à condition de respecter le contrat de `predict()`.
3. **La séparation des responsabilités** attribue l'apprentissage à `Trainer`
   et l'inférence à `ClinicalPredictor`. Elle facilite la maintenance, les tests,
   le remplacement des modèles et le déploiement ; un diagnostic ne réentraîne
   pas le modèle et ne modifie pas ses paramètres.

Les explications détaillées, le contrat et le diagramme de classes sont dans
[le compte rendu](docs/compte_rendu.md).

## Organisation

```text
virus_diag/
├── data/patient_data.csv          # 16 exemples entièrement fictifs
├── core/
│   ├── dataset.py                # Chargement CSV et groupes train/test
│   ├── model.py                  # Classe abstraite Model
│   ├── logistic_regression.py    # Régression logistique binaire
│   ├── neural_network.py         # Réseau 3 -> 4 -> 1
│   └── optimizer.py              # Descente de gradient
├── pipeline/
│   ├── trainer.py                # Coordination de l'apprentissage
│   ├── evaluator.py              # Évaluation sur le groupe test
│   └── predictor.py              # ClinicalPredictor : solution de l'exercice
├── utils/
│   ├── preprocessing.py          # Même transformation en train et en inférence
│   └── metrics.py                # Accuracy, précision, rappel et F1
└── app/
    ├── api.py                    # Façade Python, sans serveur HTTP
    └── interface_clinique.py      # Démonstration en ligne de commande
tests/                            # 20 tests automatisés
docs/compte_rendu.md               # Justification des choix de conception
.github/workflows/ci-cd.yml       # Lint, pytest, build et deploy sur Python 3.12
```

Les fichiers `__init__.py`, omis du schéma, définissent les packages Python.
`pipeline/predictor.py` est ajouté conformément à la description de la page 145.

## Exemple de résultat

Après entraînement, les deux modèles donnent pour les exemples de démonstration :

```text
{'temperature': 36.6, 'toux': 0, 'fatigue': 0} -> Sain
{'temperature': 39.1, 'toux': 1, 'fatigue': 1} -> Infecté
```

Douze lignes servent à l'entraînement et quatre autres à l'évaluation.
Les scores parfaits obtenus sur ce minuscule jeu artificiel ne permettent aucune
conclusion sur des patients réels. Les étiquettes sont inventées pour illustrer
le code ; elles ne définissent pas des critères médicaux.

## Étapes Git

Chaque étape correspond à un commit publié séparément sur `main` :

1. Initialiser la structure du projet POO.
2. Ajouter les données fictives et les modèles entraînables.
3. Implémenter `ClinicalPredictor` et le seuil de 0.5.
4. Intégrer l'évaluation et la démonstration clinique.
5. Vérifier le contrat et automatiser les 14 tests.
6. Documenter les réponses et les choix d'architecture.

Consulter [l'historique des commits](https://github.com/HajarLaziz/ExerciceGL_LAZIZ_Hajar/commits/main)
ou exécuter `git log --oneline --reverse`.

