"""
Pré-build : prépare dans build/docs/ le dossier que lit le générateur
du site (`docs_dir` dans mkdocs.yml).

Remplace les anciens hooks MkDocs (changelog, cartes, fiches), qui
dépendaient de l'API de plugins de MkDocs. Ici, aucune dépendance au
générateur : le site sort de build/docs/, quel que soit l'outil.

Trois étapes :
1. Les générateurs (scripts/cards.py, scripts/fiches.py,
   scripts/kits.py) produisent
   leurs fichiers (PDF, PNG). Si ni le générateur ni ses ENTREES n'ont
   changé depuis le dernier passage, les fichiers déjà produits sont
   gardés tels quels.
2. Chaque fichier de docs/ est recopié ; les pages Markdown passent au
   passage par les balises `{{ ... }}` de chaque module.
3. Les fichiers de build/docs/ qui ne viennent plus de nulle part sont
   supprimés.

Un fichier n'est réécrit que si son contenu change : `mkdocs serve`
ne recharge ainsi que les pages réellement modifiées.

Usage : `uv run python -m scripts.prebuild` (fait par `make.py`).
"""

import hashlib
import io
import json
import shutil
import sys
import time
from pathlib import Path
from types import ModuleType

import yaml

from scripts import cards, changelog, ecran, fiches, kits

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "docs"
CIBLE = RACINE / "build" / "docs"
EMPREINTES = RACINE / "build" / "empreintes.json"

# Ordre des anciens hooks dans mkdocs.yml : le changelog est injecté
# avant que les balises des cartes et des fiches soient remplacées.
# Les kits des scénarios (scripts/kits.py) réutilisent cartes et fiches.
MODULES: list[ModuleType] = [changelog, cards, fiches, kits, ecran]


def _site_url() -> str:
    config = yaml.safe_load((RACINE / "mkdocs.yml").read_text(encoding="utf-8"))
    return config.get("site_url") or ""


def _fichiers(chemin: Path) -> list[Path]:
    if chemin.is_dir():
        return sorted(p for p in chemin.rglob("*") if p.is_file())
    return [chemin]


def _empreinte(module: ModuleType) -> str:
    """Empreinte du module et de ses entrées : change si l'un d'eux change.

    VARIANTE, facultative, couvre ce qui change le résultat sans changer
    de fichier (pour les kits : PDF ou aperçu HTML, date tirée de git).
    """
    h = hashlib.sha256()
    h.update(getattr(module, "VARIANTE", "").encode())
    for chemin in [Path(module.__file__ or ""), *module.ENTREES]:
        for fichier in _fichiers(chemin):
            h.update(fichier.relative_to(RACINE).as_posix().encode())
            h.update(fichier.read_bytes())
    return h.hexdigest()


def _ecrire(chemin: Path, contenu: bytes) -> bool:
    """Écrit `contenu` seulement s'il diffère de l'existant."""
    if chemin.is_file() and chemin.read_bytes() == contenu:
        return False
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_bytes(contenu)
    return True


def _generer(anciennes: dict) -> tuple[set[str], dict]:
    """Étape 1 : fichiers des générateurs, réutilisés quand c'est possible."""
    produits: set[str] = set()
    empreintes = {}
    for module in MODULES:
        nom = module.__name__
        empreinte = _empreinte(module)
        ancienne = anciennes.get(nom, {})
        chemins = ancienne.get("fichiers", [])
        a_jour = ancienne.get("empreinte") == empreinte and all(
            (CIBLE / c).is_file() for c in chemins
        )
        if not a_jour:
            debut = time.perf_counter()
            fichiers = module.generer_fichiers()
            for chemin, contenu in fichiers.items():
                _ecrire(CIBLE / chemin, contenu)
            chemins = sorted(fichiers)
            if chemins:
                duree = time.perf_counter() - debut
                print(f"  {nom} : {len(chemins)} fichiers générés en {duree:.1f} s")
        empreintes[nom] = {"empreinte": empreinte, "fichiers": chemins}
        produits.update(chemins)
    return produits, empreintes


def _recopier(generes: set[str], site_url: str) -> set[str]:
    """Étape 2 : copie de docs/, balises remplacées dans les pages."""
    copies: set[str] = set()
    for source in _fichiers(SOURCE):
        relatif = source.relative_to(SOURCE).as_posix()
        if relatif in generes:
            raise RuntimeError(
                f"docs/{relatif} existe déjà : un générateur produit un "
                "fichier du même nom."
            )
        cible = CIBLE / relatif
        if source.suffix == ".md":
            texte = source.read_text(encoding="utf-8")
            for module in MODULES:
                texte = module.remplacer_balises(texte, relatif, site_url)
            _ecrire(cible, texte.encode("utf-8"))
        else:
            stat = source.stat()
            if not (
                cible.is_file()
                and cible.stat().st_size == stat.st_size
                and cible.stat().st_mtime_ns == stat.st_mtime_ns
            ):
                cible.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, cible)
        copies.add(relatif)
    return copies


def _nettoyer(attendus: set[str]) -> None:
    """Étape 3 : supprime ce qui ne vient plus ni de docs/ ni d'un générateur."""
    for fichier in _fichiers(CIBLE):
        if fichier.relative_to(CIBLE).as_posix() not in attendus:
            fichier.unlink()
    for dossier in sorted(CIBLE.rglob("*"), key=lambda p: -len(p.parts)):
        if dossier.is_dir() and not any(dossier.iterdir()):
            dossier.rmdir()


def prebuild() -> None:
    debut = time.perf_counter()
    CIBLE.mkdir(parents=True, exist_ok=True)
    try:
        anciennes = json.loads(EMPREINTES.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        anciennes = {}

    generes, empreintes = _generer(anciennes)
    copies = _recopier(generes, _site_url())
    _nettoyer(generes | copies)

    EMPREINTES.write_text(json.dumps(empreintes, indent=2), encoding="utf-8")
    duree = time.perf_counter() - debut
    print(f"Pré-build : build/docs/ prêt en {duree:.1f} s", flush=True)


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):
        if isinstance(flux, io.TextIOWrapper):
            flux.reconfigure(encoding="utf-8")
    try:
        prebuild()
    except RuntimeError as exc:
        print(f"Pré-build en échec : {exc}", file=sys.stderr)
        sys.exit(1)
