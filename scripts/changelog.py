"""
Pré-build : remplace `{{ changelog }}` par le contenu de CHANGELOG.md
dans les pages du wiki.

Injecté tel quel dans docs/changelog.md (voir mkdocs.yml), qui sert
d'annexe au site comme au PDF exporté. Appelé par scripts/prebuild.py.
"""

from pathlib import Path

_CHANGELOG = Path(__file__).resolve().parent.parent / "CHANGELOG.md"
_CHANGELOG_TEXT = _CHANGELOG.read_text(encoding="utf-8")

# Fichiers dont dépend generer_fichiers() : aucun, ce module ne génère
# que du Markdown.
ENTREES: list[Path] = []


def generer_fichiers() -> dict[str, bytes]:
    return {}


def remplacer_balises(markdown: str, src_uri: str, site_url: str) -> str:
    return markdown.replace("{{ changelog }}", _CHANGELOG_TEXT)
