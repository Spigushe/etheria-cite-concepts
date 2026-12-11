"""
Pré-build : met en page la face MJ de l'écran du meneur, sans rien
committer dans le dépôt. Appelé par scripts/prebuild.py.

La face MJ compte quatre volets A4 portrait, un par page, écrits dans
templates/ecran/volet-<n>.md. Chaque volet commence par un front
matter YAML :

    ---
    bandeau: Seuls les joueurs lancent   # à droite du titre
    disposition: colonnes                # ou quartiers
    sources:                             # pages du wiki résumées
      - jouer/regles-de-base.md
    ---

    # Jets, actions, oppositions        <- titre du volet

Deux dispositions :
- `quartiers` : une grille de deux sur deux. Chaque titre `##` ouvre
  un bloc (« IV · Le Gouffre d'Absyr » : le numéro passe en petit
  au-dessus du nom), chaque titre `###` une rubrique. Une rubrique
  suivie de `{ .encadre }` est encadrée.
- `colonnes` : deux colonnes, séparées par la ligne `<!-- colonne -->` ;
  titres `##`, paragraphes et tableaux à la suite. La première colonne
  d'un tableau est en gras.

Comme les textes des kits (templates/kits/), les volets résument des
pages du wiki, listées dans `sources:` : à relire quand l'une d'elles
change. Le script vérifie seulement que ces pages existent, et que
chaque volet tient sur sa page.

Produit :
- avec WeasyPrint (CI, Linux) : assets/ecran/etheria-ecran-mj.pdf ;
- sans WeasyPrint (Windows sans GTK) : assets/ecran/etheria-ecran-mj.html,
  aperçu à ouvrir dans le navigateur (`make.py dev`). Le contenu et le
  style sont ceux du PDF ; le débordement d'un volet n'y est pas
  vérifié.

Le verso, côté joueurs, n'est pas encore généré.
"""

import html
import io
import re
from dataclasses import dataclass
from pathlib import Path

import markdown
import yaml
from pypdf import PdfReader

try:
    from weasyprint import CSS, HTML  # type: ignore[import-untyped]
    from weasyprint.text.fonts import (  # type: ignore[import-untyped]
        FontConfiguration,
    )
except (ImportError, OSError):  # OSError : GTK absent (Windows)
    CSS = HTML = FontConfiguration = None

RACINE = Path(__file__).resolve().parent.parent
DOCS = RACINE / "docs"
VOLETS = RACINE / "templates" / "ecran"
FEUILLE_CSS = RACINE / "templates" / "ecran.css"
SORTIE = "assets/ecran/etheria-ecran-mj"
PIED = "Éthéria, Cité des Concepts · écran du MJ"
HAUTEUR_A4 = 297 / 25.4 * 96  # en px CSS, unité des ancres de WeasyPrint

PDF = HTML is not None

FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
TITRE_RE = re.compile(r"\A\s*# +(.+?) *\n")
COLONNE_RE = re.compile(r"^<!-- *colonne *-->\s*$", re.MULTILINE)
BLOC_RE = re.compile(r"^## +(.+?) *$", re.MULTILINE)
RUBRIQUE_RE = re.compile(r"^### +(.+?) *$", re.MULTILINE)
ENCADRE_RE = re.compile(r"\s*\{\s*\.encadre\s*\}$")

E = html.escape


def _erreur(chemin, message):
    return RuntimeError(f"{chemin.relative_to(RACINE).as_posix()} : {message}")


@dataclass(frozen=True)
class Volet:
    chemin: Path
    titre: str
    bandeau: str
    disposition: str
    corps: str


def _lire_volet(chemin):
    texte = chemin.read_text(encoding="utf-8")
    m = FRONT_MATTER_RE.match(texte)
    if not m:
        raise _erreur(chemin, "front matter YAML manquant.")
    data = yaml.safe_load(m.group(1)) or {}
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        raise _erreur(chemin, "front matter sans liste `sources:`.")
    for source in sources:
        if not (DOCS / str(source)).is_file():
            raise _erreur(chemin, f"source introuvable : docs/{source}.")
    disposition = data.get("disposition")
    if disposition not in ("quartiers", "colonnes"):
        raise _erreur(chemin, "`disposition` vaut `quartiers` ou `colonnes`.")
    reste = texte[m.end() :]
    t = TITRE_RE.match(reste)
    if not t:
        raise _erreur(chemin, "le volet commence par un titre `# `.")
    return Volet(
        chemin=chemin,
        titre=t.group(1),
        bandeau=str(data.get("bandeau") or ""),
        disposition=disposition,
        corps=reste[t.end() :],
    )


def _charger_volets():
    volets = [_lire_volet(c) for c in sorted(VOLETS.glob("volet-*.md"))]
    if not volets:
        raise RuntimeError("templates/ecran/ : aucun volet (volet-<n>.md).")
    return volets


VOLETS_LUS = _charger_volets()


# ============================================================
# Markdown -> HTML
# ============================================================


def _md(texte):
    return markdown.markdown(texte.strip(), extensions=["tables"])


def _decouper(texte, motif):
    """Sections de `texte` ouvertes par `motif` : [(titre, contenu)]."""
    titres = list(motif.finditer(texte))
    if texte[: titres[0].start() if titres else len(texte)].strip():
        raise ValueError(texte.strip().splitlines()[0])
    fins = [t.start() for t in titres[1:]] + [len(texte)]
    return [(t.group(1), texte[t.end() : f]) for t, f in zip(titres, fins, strict=True)]


def _quartiers(volet):
    try:
        blocs = _decouper(volet.corps, BLOC_RE)
    except ValueError as exc:
        raise _erreur(volet.chemin, f"texte hors d'un bloc `##` : {exc}") from None
    if len(blocs) != 4:
        raise _erreur(volet.chemin, f"{len(blocs)} blocs `##`, quatre attendus.")
    colonnes = []
    for titre, contenu in blocs:
        numero, _, nom = titre.partition(" · ")
        tete = f"<small>{E(numero)}</small>{E(nom)}" if nom else E(titre)
        try:
            rubriques = _decouper(contenu, RUBRIQUE_RE)
        except ValueError as exc:
            raise _erreur(
                volet.chemin, f"texte hors d'une rubrique `###` : {exc}"
            ) from None
        parties = [f"<h2>{tete}</h2>"]
        for rubrique, texte in rubriques:
            classe = "bloc encadre" if ENCADRE_RE.search(rubrique) else "bloc"
            rubrique = ENCADRE_RE.sub("", rubrique)
            parties.append(
                f'<div class="{classe}"><h3>{E(rubrique)}</h3>{_md(texte)}</div>'
            )
        colonnes.append(f'<div class="col">{"".join(parties)}</div>')
    return "".join(colonnes)


def _colonnes(volet):
    morceaux = COLONNE_RE.split(volet.corps)
    if len(morceaux) != 2:
        raise _erreur(
            volet.chemin, "deux colonnes attendues, séparées par `<!-- colonne -->`."
        )
    return "".join(f'<div class="col">{_md(m)}</div>' for m in morceaux)


def _volet_html(volet, n, total):
    if volet.disposition == "quartiers":
        colonnes = f'<div class="colonnes quartiers">{_quartiers(volet)}</div>'
    else:
        colonnes = f'<div class="colonnes regles">{_colonnes(volet)}</div>'
    return (
        f'<section class="volet" id="volet-{n}">'
        f'<div class="entete"><h1>{E(volet.titre)}</h1>'
        f"<span>{E(volet.bandeau)}</span></div>"
        f"{colonnes}"
        f'<div class="pied"><span>{E(PIED)}</span><span>{n} / {total}</span></div>'
        "</section>"
    )


def _corps():
    total = len(VOLETS_LUS)
    return "".join(_volet_html(v, n, total) for n, v in enumerate(VOLETS_LUS, 1))


def _document(corps, tete=""):
    return (
        '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
        f"{tete}<title>Éthéria : écran du MJ, face MJ</title></head>"
        f"<body>{corps}</body></html>"
    )


# ============================================================
# Rendu
# ============================================================


def _render_pdf():
    assert CSS is not None and HTML is not None and FontConfiguration is not None
    # Sans FontConfiguration, WeasyPrint ignore les @font-face.
    polices = FontConfiguration()
    feuille = CSS(
        filename=str(FEUILLE_CSS), base_url=str(DOCS) + "/", font_config=polices
    )

    def rendre(mesure=False):
        assert HTML is not None
        page = _document(_corps())
        if mesure:
            page = page.replace("<html ", '<html class="mesure" ', 1)
        return HTML(string=page, base_url=str(DOCS) + "/").render(
            stylesheets=[feuille], font_config=polices
        )

    # Un volet trop long ne passe pas sur une seconde page : il déborde
    # sous le pied de page. On le met donc d'abord en page à sa hauteur
    # naturelle, sur une page très haute (classe .mesure), pour lire sa
    # hauteur dans son ancre : (x1, y1, x2, y2).
    pages = rendre(mesure=True).pages
    for n, volet in enumerate(VOLETS_LUS, 1):
        ancre = next(
            p.anchors[f"volet-{n}"] for p in pages if f"volet-{n}" in p.anchors
        )
        hauteur = ancre[3] - ancre[1]
        if hauteur > HAUTEUR_A4 + 0.5:
            raise _erreur(
                volet.chemin,
                f"le volet dépasse sa page de {hauteur - HAUTEUR_A4:.0f} px : "
                "raccourcir le texte, ou baisser la taille du texte (.volet) "
                "dans templates/ecran.css.",
            )
    pdf = rendre().write_pdf()
    assert len(PdfReader(io.BytesIO(pdf)).pages) == len(VOLETS_LUS)
    return pdf


def _render_html():
    avertissement = (
        '<div class="avertissement"><p><strong>Aperçu local, sans '
        "WeasyPrint.</strong> Contenu et style de l'écran ; le PDF, et la "
        "vérification qu'un volet tient sur sa page, ne sont produits qu'en "
        "CI (ou sous Linux).</p></div>"
    )
    feuille = FEUILLE_CSS.read_text(encoding="utf-8")
    page = _document(
        avertissement + _corps(), f'<base href="../../"><style>{feuille}</style>'
    )
    return page.encode("utf-8")


# ============================================================
# Interface avec scripts/prebuild.py
# ============================================================

# Fichiers dont dépend generer_fichiers(), en plus de ce module : si
# aucun n'a changé, scripts/prebuild.py réutilise l'écran déjà généré.
ENTREES = [VOLETS, FEUILLE_CSS, DOCS / "assets" / "fonts"]

# Ce qui change le résultat sans changer un fichier : PDF ou aperçu HTML.
VARIANTE = "pdf" if PDF else "html"


def generer_fichiers() -> dict[str, bytes]:
    """Face MJ de l'écran, indexée par chemin relatif au dossier docs."""
    if PDF:
        return {f"{SORTIE}.pdf": _render_pdf()}
    print(f"  ecran : WeasyPrint indisponible, aperçu HTML seulement ({SORTIE}.html).")
    return {f"{SORTIE}.html": _render_html()}


def remplacer_balises(markdown: str, src_uri: str, site_url: str) -> str:
    """Aucune balise : le lien vers l'écran est écrit dans les pages."""
    return markdown
