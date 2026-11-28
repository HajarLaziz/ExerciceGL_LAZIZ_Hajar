# Chapitre 7 : Git, GitHub et CI/CD

## Reproduire la validation

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
# Linux/macOS : source .venv/bin/activate
python -m pip install -r requirements.txt
python -m ruff check .
python -m pytest -v
python -m build
python scripts/build_site.py
```

## Pipeline

`.github/workflows/ci-cd.yml` se déclenche à chaque push et sur les Pull Requests.
Les dépendances `needs` imposent la chaîne **lint → test → build → deploy**.
Une erreur produit un code de retour non nul et bloque les étapes dépendantes.
Il n'y a pas de `continue-on-error`. `if: always()` ne sert qu'à conserver le
rapport de tests, même lorsque pytest échoue.

| Stage | Action |
| --- | --- |
| lint | Ruff recherche erreurs de syntaxe, imports inutilisés et noms non définis |
| test | pytest exécute les 14 tests et écrit un rapport JUnit |
| build | Construction du wheel et du sdist, installation dans un environnement vierge, exécution des deux modèles hors des sources |
| deploy | Publication de la page statique et des distributions sur GitHub Pages, seulement après un push valide sur main |

Sur les branches feature, preproduction et les PR, deploy est volontairement
ignoré : une préversion ne remplace pas la publication de main. Le déploiement
porte sur la présentation et la distribution du programme Python ; GitHub Pages
n'exécute pas le modèle Python et n'héberge pas un service de diagnostic.

## Organisation des branches

`main` → `preproduction` → `codex/feature-ci-cd`.
Une première PR intègre la fonctionnalité dans preproduction. Une seconde PR
intègre preproduction dans main après réussite des vérifications.

## Simulation du conflit

Les branches `codex/membre-a` et `codex/membre-b` sont issues du même commit
`b04b772`. Elles simulent deux membres, mais les commits sont tous réalisés avec
le même compte ; il ne s'agit pas de deux collaborateurs réels.

Les deux modifications portent sur la même ligne de `docs/collaboration.txt` :

```text
<<<<<<< HEAD
Validation : tests pytest obligatoires.
=======
Validation : lint Ruff obligatoire.
>>>>>>> codex/membre-b
```

Après fusion de A, Git refuse automatiquement la fusion de B avec
`CONFLICT (content)`. La résolution conserve les deux intentions :

```text
Validation : lint Ruff et tests pytest obligatoires.
```

Le fichier est ajouté avec `git add`, puis un commit de fusion enregistre la
résolution. L'historique à deux parents prouve la fusion des deux branches.

## Cas d'échec contrôlé

Un test temporaire attend volontairement « Sain » pour le score 0.5, alors que
l'énoncé exige « Infecté ». L'erreur concerne uniquement le test de démonstration,
pas le code du diagnostic. Après observation de l'échec du job test et du blocage
de build/deploy, le test erroné temporaire est retiré. Le test permanent
`test_exact_threshold_is_infected` vérifie déjà l'attente correcte « Infecté ».
Le rapport de rendu contient les liens exacts vers ces exécutions.

## Documentation technique

- [Workflows GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [Exécutions du dépôt](https://github.com/HajarLaziz/ExerciceGL_LAZIZ_Hajar/actions)
- [Page déployée](https://hajarlaziz.github.io/ExerciceGL_LAZIZ_Hajar/)
