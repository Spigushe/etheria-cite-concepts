"""Tâches du dépôt, « style Makefile » : `uv run python make.py <tâche>`.

Windows n'a pas `make` : ce script le remplace, avec les mêmes commandes
en local et en CI. `python make.py` sans argument liste les tâches.
"""

import io
import os
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).parent

# En CI, l'environnement est déjà synchronisé (`uv sync --locked`).
UV_RUN = ["uv", "run"] + (["--no-sync"] if os.environ.get("CI") else [])
PY_SOURCES = ["scripts/", "make.py"]

# Ce que lit le pré-build : une modification relance `prebuild` en dev.
PREBUILD_INPUTS = ["docs", "scripts", "templates", "CHANGELOG.md", "mkdocs.yml"]


def run(*cmd: str, env: dict[str, str] | None = None) -> None:
    """Lance une commande depuis la racine ; s'arrête à la première erreur."""
    exe = shutil.which(cmd[0]) or cmd[0]  # résout npx.cmd sous Windows
    print(f"$ {' '.join(cmd)}", flush=True)
    result = subprocess.run(
        [exe, *cmd[1:]], cwd=ROOT, env={**os.environ, **(env or {})}, check=False
    )
    if result.returncode:
        sys.exit(result.returncode)


def sync() -> None:
    """Installe les dépendances figées (uv.lock)."""
    run("uv", "sync", "--locked")


def prebuild() -> None:
    """Prépare build/docs/ : copie de docs/, balises remplacées, cartes et fiches."""
    run(*UV_RUN, "python", "-m", "scripts.prebuild")


def _snapshot() -> dict[Path, tuple[int, int]]:
    """Taille et date de chaque fichier lu par le pré-build."""
    state = {}
    for name in PREBUILD_INPUTS:
        path = ROOT / name
        files = path.rglob("*") if path.is_dir() else [path]
        for f in files:
            if f.is_file() and "__pycache__" not in f.parts:
                st = f.stat()
                state[f] = (st.st_mtime_ns, st.st_size)
    return state


def _watch_prebuild() -> None:
    """Relance le pré-build quand docs/, scripts/, etc. changent.

    `mkdocs serve` surveille build/docs/ : il recharge la page dès que
    le pré-build l'a réécrite. Une erreur (balise inconnue, JSON
    invalide) s'affiche sans arrêter le serveur.
    """
    before = _snapshot()
    while True:
        time.sleep(1)
        after = _snapshot()
        if after != before:
            before = after
            subprocess.run(
                [sys.executable, "-m", "scripts.prebuild"], cwd=ROOT, check=False
            )


def dev() -> None:
    """Serveur de dev avec rechargement, sans export PDF."""
    prebuild()
    threading.Thread(target=_watch_prebuild, daemon=True).start()
    run(*UV_RUN, "python", "-m", "mkdocs", "serve", "-f", "mkdocs.dev.yml")


def build() -> None:
    """Build strict local, sans export PDF (config dev)."""
    prebuild()
    run(*UV_RUN, "python", "-m", "mkdocs", "build", "--strict", "-f", "mkdocs.dev.yml")


def build_pdf() -> None:
    """Build strict de prod avec export PDF (CI Linux ; WeasyPrint requis)."""
    prebuild()
    run(
        *UV_RUN, "python", "-m", "mkdocs", "build", "--strict",
        env={"ENABLE_PDF_EXPORT": "1"},
    )  # fmt: skip


def frise() -> None:
    """Régénère la frise du verso paysage et la compare au PDF commité.

    Demande Node et Playwright (Chromium) : voir scripts/frise_paysage.js.
    """
    regeneree = "build/frise-paysage.pdf"
    (ROOT / "build").mkdir(exist_ok=True)
    run("node", "scripts/frise_paysage.js", regeneree)
    run(*UV_RUN, "python", "-m", "scripts.frise", regeneree)


def lint() -> None:
    """Ruff : lint et contrôle du formatage."""
    run(*UV_RUN, "ruff", "check", *PY_SOURCES)
    run(*UV_RUN, "ruff", "format", "--check", *PY_SOURCES)


def fmt() -> None:
    """Applique le formatage ruff et les corrections automatiques."""
    run(*UV_RUN, "ruff", "check", "--fix", *PY_SOURCES)
    run(*UV_RUN, "ruff", "format", *PY_SOURCES)


def types() -> None:
    """Typage Python (ty)."""
    run(*UV_RUN, "ty", "check")


def spell() -> None:
    """Orthographe (cspell, dictionnaire français)."""
    run(
        "npx", "--yes", "--package", "cspell", "--package", "@cspell/dict-fr-fr",
        "--", "cspell", "--config", "cspell.json", "--no-progress",
    )  # fmt: skip


def mdlint() -> None:
    """Lint Markdown. Version figée : une nouvelle règle ne doit pas casser la CI."""
    run("npx", "--yes", "markdownlint-cli2@0.24.1")


def check() -> None:
    """Toutes les vérifications rapides (sans build)."""
    lint()
    types()
    spell()
    mdlint()


def ci() -> None:
    """Ce que fait la CI : vérifications puis build strict avec PDF."""
    check()
    build_pdf()


def clean() -> None:
    """Supprime les dossiers générés `site/` et `build/`."""
    for name in ("site", "build"):
        shutil.rmtree(ROOT / name, ignore_errors=True)
        print(f"{name}/ supprimé")


TASKS: dict[str, Callable[[], None]] = {
    "sync": sync,
    "prebuild": prebuild,
    "dev": dev,
    "build": build,
    "build-pdf": build_pdf,
    "frise": frise,
    "lint": lint,
    "fmt": fmt,
    "types": types,
    "spell": spell,
    "mdlint": mdlint,
    "check": check,
    "ci": ci,
    "clean": clean,
}


def main(args: list[str]) -> None:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8")
    if not args or any(a not in TASKS for a in args):
        unknown = [a for a in args if a not in TASKS]
        if unknown:
            print(f"Tâche inconnue : {', '.join(unknown)}\n")
        print("Tâches disponibles :")
        for name, fn in TASKS.items():
            print(f"  {name:<10} {(fn.__doc__ or '').splitlines()[0]}")
        sys.exit(1 if unknown else 0)
    for name in args:
        TASKS[name]()


if __name__ == "__main__":
    main(sys.argv[1:])
