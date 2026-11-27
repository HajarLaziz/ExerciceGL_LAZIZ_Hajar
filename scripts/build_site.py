"""Produit la page statique distribuée par GitHub Pages après validation."""

import html
import os
from pathlib import Path
import shutil


def main():
    target = Path("site")
    target.mkdir(exist_ok=True)
    files = sorted(Path("dist").glob("*"))
    if not any(path.suffix == ".whl" for path in files):
        raise RuntimeError("Construire le paquet Python avant la page.")
    links = []
    for path in files:
        shutil.copy2(path, target / path.name)
        name = html.escape(path.name)
        links.append(f'<li><a href="{name}">{name}</a></li>')
    commit = html.escape(os.environ.get("GITHUB_SHA", "construction locale"))
    content = f'''<!doctype html>
<html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>VirusDiag | Génie logiciel et IA</title>
<style>
body{{font:18px/1.7 system-ui;background:#f3f6fa;color:#152b46;margin:0}}
main{{max-width:850px;margin:5vh auto;padding:40px;background:white;border-radius:18px}}
h1{{font-size:3rem;margin:0}}h2{{margin-top:2rem}}a{{color:#006b78}}
code{{overflow-wrap:anywhere;font-size:14px}}pre{{background:#edf3f7;padding:18px;overflow:auto}}
.tag{{color:#006b78;font-weight:bold}}footer{{font-size:14px;margin-top:40px}}
</style><main><p class="tag">FSSM / GÉNIE LOGICIEL ET IA</p>
<h1>VirusDiag</h1><p>Exercice de programmation orientée objet et pipeline CI/CD.</p>
<p>Le pipeline vérifie le code, exécute les tests, construit un paquet Python,
puis publie cette page et les fichiers de distribution depuis la branche main.</p>
<h2>Version distribuée</h2><ul>{''.join(links)}</ul>
<p>Commit : <code>{commit}</code></p>
<h2>Exécution</h2><p>Après téléchargement du fichier .whl, avec Python 3.10 ou ultérieur :</p>
<pre>python -m pip install virus_diag_poo-1.0.0-py3-none-any.whl
virus-diag
virus-diag --model neural</pre>
<h2>Architecture</h2><p>Trainer entraîne le modèle. ClinicalPredictor utilise
predict() et retourne « Infecté » pour un score ≥ 0.5, « Sain » sinon.</p>
<p>Les données sont entièrement fictives. Cette démonstration n'est pas un outil médical.</p>
<p><a href="https://github.com/HajarLaziz/ExerciceGL_LAZIZ_Hajar">Code source</a> ·
<a href="https://github.com/HajarLaziz/ExerciceGL_LAZIZ_Hajar/actions">Exécutions du pipeline</a></p>
<footer>Hajar LAZIZ · Module Génie logiciel pour l'IA</footer></main></html>'''
    (target / "index.html").write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
