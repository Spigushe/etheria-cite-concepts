"""
Pré-build : met en page l'écran du meneur, recto verso, sans rien
committer dans le dépôt. Appelé par scripts/prebuild.py.

L'écran existe en deux formats, chacun en un PDF de huit pages A4 à
imprimer en recto verso :
- portrait : face MJ en portrait ; au verso, les quatre parties du
  paysage vertical templates/ecran/fonds/portrait-<a…d>.jpg ;
- paysage : face MJ en paysage ; au verso, la frise
  templates/ecran/fonds/frise-paysage.svg, que WeasyPrint ne sait pas
  dessiner : Chromium l'imprime en PDF (scripts/frise_paysage.js, lancé
  ici, Node et Playwright requis), dans build/frise-paysage.pdf, rien de
  committé. Une empreinte de ses sources (build/frise-paysage.sha256)
  évite de la réimprimer tant qu'elles ne changent pas ; la CI la passe
  ainsi du workflow checks au déploiement.
Le verso se lit de gauche à droite côté joueurs, donc à l'envers de la
face MJ : le volet 1 porte au dos la partie D, le volet 4 la partie A.

La face MJ compte quatre volets, un par page, écrits une seule fois
pour les deux formats dans templates/ecran/volet-<n>.md. Chaque volet
commence par un front matter YAML :

    ---
    bandeau: "Seuls les joueurs lancent"   # à droite du titre
    disposition: colonnes                  # ou quartiers
    colonnes:                              # disposition colonnes seulement
      portrait:                            # sections `##`, par colonne
        - ["Le jet", "Les quatre actions"]
        - ["Les oppositions"]
      paysage:
        - ["Le jet"]
        - ["Les quatre actions"]
        - ["Les oppositions"]
    sources:                               # pages du wiki résumées
      - jouer/regles-de-base.md
    ---

    # Jets, actions, oppositions        <- titre du volet

Deux dispositions :
- `quartiers` : quatre blocs, en grille de deux sur deux en portrait,
  sur une ligne en paysage. Chaque titre `##` ouvre un bloc (« IV · Le
  Gouffre d'Absyr » : le numéro passe en petit devant le nom), chaque
  titre `###` une rubrique. Une rubrique suivie de `{ .encadre }` est
  encadrée.
- `colonnes` : sections ouvertes par un titre `##` (paragraphes et
  tableaux), réparties en colonnes par format dans `colonnes:` ;
  chaque section y figure une fois. La première colonne d'un tableau
  est en gras.

Comme les textes des kits (templates/kits/), les volets résument des
pages du wiki, listées dans `sources:` : à relire quand l'une d'elles
change. Le script vérifie seulement que ces pages existent, et que
chaque volet tient sur sa page dans les deux formats.

Produit :
- avec WeasyPrint (CI, Linux) : assets/ecran/etheria-ecran-<format>.pdf ;
- sans WeasyPrint (Windows sans GTK) : assets/ecran/etheria-ecran-
  <format>.html, aperçu de la face MJ à ouvrir dans le navigateur
  (`make.py dev`). Le contenu et le style sont ceux du PDF ; ni le
  verso ni le débordement d'un volet n'y sont vérifiés.
"""

import hashlib
import html
import io
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import markdown
import yaml
from pypdf import PdfReader, PdfWriter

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
FONDS = VOLETS / "fonds"
FEUILLE_CSS = RACINE / "templates" / "ecran.css"
POLICES = DOCS / "assets" / "fonts"
FRISE_SVG = FONDS / "frise-paysage.svg"
FRISE_JS = RACINE / "scripts" / "frise_paysage.js"
FRISE = RACINE / "build" / "frise-paysage.pdf"
FRISE_EMPREINTE = FRISE.with_suffix(".sha256")
SORTIE = "assets/ecran/etheria-ecran-{format}"
PIED = "Éthéria, Cité des Concepts · écran du MJ"
PX_PAR_MM = 96 / 25.4  # px CSS, unité des ancres de WeasyPrint


@dataclass(frozen=True)
class Format:
    nom: str
    hauteur_mm: int  # hauteur de la page A4 dans ce format
    nb_colonnes: int  # disposition `colonnes`


FORMATS = [Format("portrait", 297, 2), Format("paysage", 210, 3)]

PDF = HTML is not None

FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
TITRE_RE = re.compile(r"\A\s*# +(.+?) *\n")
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
    colonnes: dict[str, list[list[str]]]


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
    colonnes = data.get("colonnes") or {}
    if disposition == "colonnes":
        for fmt in FORMATS:
            liste = colonnes.get(fmt.nom)
            if not (
                isinstance(liste, list)
                and len(liste) == fmt.nb_colonnes
                and all(isinstance(c, list) for c in liste)
            ):
                raise _erreur(
                    chemin,
                    f"`colonnes: {fmt.nom}:` doit lister {fmt.nb_colonnes} "
                    "colonnes de titres de sections.",
                )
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
        colonnes=colonnes,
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


def _colonnes(volet, fmt):
    try:
        sections = dict(_decouper(volet.corps, BLOC_RE))
    except ValueError as exc:
        raise _erreur(volet.chemin, f"texte hors d'une section `##` : {exc}") from None
    repartition = volet.colonnes[fmt.nom]
    places = [titre for colonne in repartition for titre in colonne]
    if sorted(places) != sorted(sections):
        manque = sorted(set(sections) - set(places))
        inconnu = sorted(set(places) - set(sections))
        raise _erreur(
            volet.chemin,
            f"`colonnes: {fmt.nom}:` doit placer chaque section `##` une fois "
            f"(absentes : {manque} ; inconnues ou en double : "
            f"{inconnu or [p for p in places if places.count(p) > 1]}).",
        )
    return "".join(
        '<div class="col">'
        + "".join(_md(f"## {titre}\n{sections[titre]}") for titre in colonne)
        + "</div>"
        for colonne in repartition
    )


def _volet_html(volet, n, total, fmt):
    if volet.disposition == "quartiers":
        colonnes = f'<div class="colonnes quartiers">{_quartiers(volet)}</div>'
    else:
        colonnes = f'<div class="colonnes regles">{_colonnes(volet, fmt)}</div>'
    return (
        f'<section class="volet" id="volet-{n}">'
        f'<div class="entete"><h1>{E(volet.titre)}</h1>'
        f"<span>{E(volet.bandeau)}</span></div>"
        f"{colonnes}"
        f'<div class="pied"><span>{E(PIED)}</span><span>{n} / {total}</span></div>'
        "</section>"
    )


def _corps(fmt):
    total = len(VOLETS_LUS)
    return "".join(_volet_html(v, n, total, fmt) for n, v in enumerate(VOLETS_LUS, 1))


def _document(fmt, corps, tete="", classes=""):
    return (
        f'<!DOCTYPE html><html lang="fr" class="{fmt.nom} {classes}">'
        f'<head><meta charset="utf-8">{tete}'
        f"<title>Éthéria : écran du MJ ({fmt.nom})</title></head>"
        f"<body>{corps}</body></html>"
    )


# ============================================================
# Rendu
# ============================================================


_STYLE = None


def _style():
    """Feuille et polices, chargées une fois pour tous les rendus."""
    global _STYLE
    if _STYLE is None:
        assert CSS is not None and FontConfiguration is not None
        # Sans FontConfiguration, WeasyPrint ignore les @font-face.
        polices = FontConfiguration()
        feuille = CSS(
            filename=str(FEUILLE_CSS), base_url=str(DOCS) + "/", font_config=polices
        )
        _STYLE = (feuille, polices)
    return _STYLE


def _rendre(page):
    assert HTML is not None
    feuille, polices = _style()
    return HTML(string=page, base_url=str(DOCS) + "/").render(
        stylesheets=[feuille], font_config=polices
    )


def _verifier_hauteurs(fmt):
    """Un volet trop long ne passe pas sur une seconde page : il déborde
    sous le pied de page. On le met donc d'abord en page à sa hauteur
    naturelle, sur une page très haute (classe .mesure), pour lire sa
    hauteur dans son ancre : (x1, y1, x2, y2)."""
    pages = _rendre(_document(fmt, _corps(fmt), classes="mesure")).pages
    limite = fmt.hauteur_mm * PX_PAR_MM
    for n, volet in enumerate(VOLETS_LUS, 1):
        ancre = next(
            p.anchors[f"volet-{n}"] for p in pages if f"volet-{n}" in p.anchors
        )
        hauteur = ancre[3] - ancre[1]
        if hauteur > limite + 0.5:
            raise _erreur(
                volet.chemin,
                f"en {fmt.nom}, le volet dépasse sa page de "
                f"{hauteur - limite:.0f} px : raccourcir le texte, ou baisser "
                "la taille du texte (.volet) dans templates/ecran.css.",
            )


def _empreinte_frise():
    """Empreinte de ce qui fait la frise : SVG, script d'impression, polices."""
    h = hashlib.sha256()
    for chemin in [FRISE_SVG, FRISE_JS, *sorted(POLICES.glob("*.woff2"))]:
        h.update(chemin.relative_to(RACINE).as_posix().encode())
        h.update(chemin.read_bytes())
    return h.hexdigest()


def _frise():
    """La frise en PDF, réimprimée par Chromium si ses sources ont changé."""
    empreinte = _empreinte_frise()
    if (
        FRISE.exists()
        and FRISE_EMPREINTE.exists()
        and FRISE_EMPREINTE.read_text(encoding="utf-8").strip() == empreinte
    ):
        return FRISE
    node = shutil.which("node")
    if node is None:
        raise RuntimeError(
            "écran paysage : Node introuvable, impossible d'imprimer la frise "
            "(scripts/frise_paysage.js demande Node et Playwright)."
        )
    FRISE.parent.mkdir(exist_ok=True)
    FRISE_EMPREINTE.unlink(missing_ok=True)
    print("  ecran : impression de la frise du verso paysage (Chromium)…")
    resultat = subprocess.run(
        [node, str(FRISE_JS), str(FRISE)],
        cwd=RACINE,
        capture_output=True,
        text=True,
        check=False,
    )
    if resultat.returncode:
        raise RuntimeError(
            "écran paysage : l'impression de la frise a échoué "
            f"(scripts/frise_paysage.js) :\n{resultat.stderr.strip()}"
        )
    FRISE_EMPREINTE.write_text(empreinte + "\n", encoding="utf-8")
    return FRISE


def _verso_pages(fmt):
    """Pages du verso, de gauche à droite côté joueurs (A à D)."""
    if fmt.nom == "paysage":
        return list(PdfReader(_frise()).pages)
    images = "".join(
        f'<section class="fond"><img src="{(FONDS / f"portrait-{p}.jpg").as_uri()}" '
        f'alt=""></section>'
        for p in "abcd"
    )
    pdf = _rendre(_document(fmt, images)).write_pdf()
    return list(PdfReader(io.BytesIO(pdf)).pages)


def _render_pdf(fmt):
    _verifier_hauteurs(fmt)
    recto = PdfReader(io.BytesIO(_rendre(_document(fmt, _corps(fmt))).write_pdf()))
    verso = _verso_pages(fmt)
    if len(recto.pages) != len(VOLETS_LUS) or len(verso) != len(VOLETS_LUS):
        raise RuntimeError(
            f"écran {fmt.nom} : {len(recto.pages)} pages de face MJ et "
            f"{len(verso)} de verso, {len(VOLETS_LUS)} attendues de chaque."
        )
    sortie = PdfWriter()
    # Le volet 1 porte au dos la dernière partie du verso : vu des
    # joueurs, l'écran se lit dans l'autre sens.
    for page, dos in zip(recto.pages, reversed(verso), strict=True):
        sortie.add_page(page)
        sortie.add_page(dos)
    sortie.add_metadata(
        {
            "/Title": f"Éthéria : écran du MJ ({fmt.nom}, recto verso)",
            "/Author": "Éthéria, Cité des Concepts",
        }
    )
    tampon = io.BytesIO()
    sortie.write(tampon)
    return tampon.getvalue()


def _render_html(fmt):
    avertissement = (
        '<div class="avertissement"><p><strong>Aperçu local, sans '
        "WeasyPrint.</strong> Contenu et style de la face MJ ; le PDF recto "
        "verso, et la vérification qu'un volet tient sur sa page, ne sont "
        "produits qu'en CI (ou sous Linux).</p></div>"
    )
    feuille = FEUILLE_CSS.read_text(encoding="utf-8")
    page = _document(
        fmt,
        avertissement + _corps(fmt),
        f'<base href="../../"><style>{feuille}</style>',
    )
    return page.encode("utf-8")


# ============================================================
# Interface avec scripts/prebuild.py
# ============================================================

# Fichiers dont dépend generer_fichiers(), en plus de ce module : si
# aucun n'a changé, scripts/prebuild.py réutilise l'écran déjà généré.
ENTREES = [VOLETS, FEUILLE_CSS, POLICES, FRISE_JS]  # VOLETS : fonds compris

# Ce qui change le résultat sans changer un fichier : PDF ou aperçu HTML.
VARIANTE = "pdf" if PDF else "html"


def generer_fichiers() -> dict[str, bytes]:
    """L'écran dans chaque format, indexé par chemin relatif au dossier docs."""
    if PDF:
        return {
            SORTIE.format(format=fmt.nom) + ".pdf": _render_pdf(fmt) for fmt in FORMATS
        }
    print(
        "  ecran : WeasyPrint indisponible, aperçus HTML seulement "
        "(assets/ecran/etheria-ecran-<format>.html)."
    )
    return {
        SORTIE.format(format=fmt.nom) + ".html": _render_html(fmt) for fmt in FORMATS
    }


def remplacer_balises(markdown: str, src_uri: str, site_url: str) -> str:
    """Aucune balise : le lien vers l'écran est écrit dans les pages."""
    return markdown
