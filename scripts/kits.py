"""
Pré-build : assemble le kit prêt à jouer de chaque scénario, sans rien
committer dans le dépôt. Appelé par scripts/prebuild.py.

Un scénario a un kit dès que sa page, docs/scenarios/<slug>.md,
commence par un front matter YAML portant une clé `kit` :

    ---
    kit:
      titre: Le Huitième Fragment          # titre de la couverture
      sous_titre: Scénario d'initiation
      quartier: labyrinthe-des-identites   # clé de decks-cartes.json
      pretires: le-huitieme-fragment       # jeu de pretires.json
      cartes:                              # cartes citées, dans l'ordre
        - evenement: Le Nom Contesté       # famille: titre exact
      scenes:                              # minutage de la feuille de suivi
        - titre: "Ouverture"               # titre d'une section `## `
          duree: 15                        # minutes, comme dans ce titre
    ---

Ajouter un scénario : écrire sa page avec ce front matter, l'ajouter
à la nav de mkdocs.yml et au tableau de docs/scenarios/index.md (lien
en URL absolue vers assets/scenarios/etheria-kit-<slug>.pdf). Ce
module n'a pas à changer. Il vérifie le front matter : quartier, jeu
de prétirés et cartes doivent exister, chaque scène doit avoir sa
section `## <titre> (<duree> minutes…)` dans la page.

Le kit reprend le wiki tel qu'il est au moment du build (voir
JOUEURS, AIDE_MEMOIRE, JOURNAL), sauf « Planter le décor » : ce sont
des textes plus courts, écrits pour les kits dans templates/kits/
(un commun, un par quartier), qui déclarent les pages qu'ils résument
(`sources:`) et sont à relire quand l'une d'elles change. Un nouveau
quartier demande son texte. Le kit contient :
couverture et sommaire, Planter le décor, le scénario, l'aide-mémoire,
la feuille de suivi du MJ, la page joueurs, les fiches des prétirés
(scripts/fiches.py) avec les règles au dos, les cartes citées
(scripts/cards.py) et les cartes de sécurité. Chaque partie commence
sur une page impaire, pour l'impression recto verso.

Produit, par scénario :
- avec WeasyPrint (CI, Linux) : assets/scenarios/etheria-kit-<slug>.pdf ;
- sans WeasyPrint (Windows sans GTK) : assets/scenarios/
  etheria-kit-<slug>.html, aperçu à ouvrir dans le navigateur
  (`make.py dev`), avec les fiches et les cartes en images dans
  assets/scenarios/etheria-kit-<slug>/. Le contenu et le style sont
  ceux du PDF, pas la pagination.
"""

import datetime
import html
import io
import math
import posixpath
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import markdown
import pypdfium2 as pdfium  # type: ignore[import-untyped]
import yaml
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from scripts import cards, fiches
from scripts.obsidian_callouts import ObsidianCalloutsExtension

try:
    from weasyprint import CSS, HTML  # type: ignore[import-untyped]
    from weasyprint.text.fonts import (  # type: ignore[import-untyped]
        FontConfiguration,
    )
except (ImportError, OSError):  # OSError : GTK absent (Windows)
    CSS = HTML = FontConfiguration = None

RACINE = Path(__file__).resolve().parent.parent
DOCS = RACINE / "docs"
SCENARIOS = DOCS / "scenarios"
FEUILLE_CSS = RACINE / "templates" / "kit.css"
# Textes écrits pour les kits : etheria-en-bref.md, puis un par quartier
# (<slug>.md). Chacun déclare dans son front matter (`sources:`) les
# pages du wiki qu'il résume, à relire quand l'une d'elles change.
TEXTES = RACINE / "templates" / "kits"
SECURITE_PDF = DOCS / "assets" / "fiches" / "cartes-securite.pdf"

PDF = HTML is not None

FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
BALISE_RE = re.compile(r"^\{\{.*\}\}\s*$", re.MULTILINE)
TITRE_RE = re.compile(r"^(#{1,6}) +(.+?) *$", re.MULTILINE)


# ============================================================
# Ce que le kit reprend du wiki
#
# Chaque extrait est une page de docs/, ou de templates/kits/ avec
# `racine=TEXTES` ({quartier} remplacé par le slug du quartier),
# éventuellement réduite à une section (titre
# exact, {nom} remplacé par le nom du quartier) ou à un passage (du
# paragraphe qui commence par `debut` à celui, exclu, qui commence
# par `fin`). `titre` remplace le titre de l'extrait ; une chaîne
# vide le retire.
# ============================================================


@dataclass(frozen=True)
class Extrait:
    page: str
    section: str | None = None
    titre: str | None = None
    debut: str | None = None
    fin: str | None = None
    racine: Path = DOCS


# Le décor est un texte écrit pour les kits, plus court que les pages
# du wiki qu'il résume.
DECOR = [
    Extrait("etheria-en-bref.md", racine=TEXTES),
    Extrait("{quartier}.md", racine=TEXTES),
]
JOUEURS = [
    Extrait("cite/introduction.md", titre=""),
    Extrait("presentation.md", "Ce que les joueurs incarnent"),
    Extrait("cite/quartiers/index.md", "{nom}", titre="Ce soir : {nom}"),
]
AIDE_MEMOIRE = Extrait("annexes/aide-memoire.md", titre="")
JOURNAL = Extrait(
    "mener/consequences.md",
    debut="Pour chaque dilemme tranché",
    fin="Un modèle de journal",
)


# ============================================================
# Front matter
# ============================================================


def _erreur(chemin, message):
    return RuntimeError(f"{chemin.relative_to(RACINE).as_posix()} : {message}")


@dataclass
class Kit:
    slug: str
    source: Path
    texte: str  # page du scénario, sans le front matter
    titre: str
    sous_titre: str
    quartier: str
    pretires: str
    cartes: list[tuple[str, str, str]]
    scenes: list[tuple[str, int]]

    @property
    def nom_quartier(self):
        return cards.DECKS[self.quartier]["quartier"]


def _chaine(chemin, data, champ):
    valeur = data.get(champ)
    if not isinstance(valeur, str) or not valeur.strip():
        raise _erreur(chemin, f"kit.{champ} doit être un texte non vide.")
    return valeur.strip()


def _lire_kit(chemin):
    brut = chemin.read_text(encoding="utf-8")
    m = FRONT_MATTER_RE.match(brut)
    if not m:
        return None
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as exc:
        raise _erreur(chemin, f"front matter YAML invalide : {exc}") from exc
    data = meta.get("kit")
    if data is None:
        return None
    if not isinstance(data, dict):
        raise _erreur(chemin, "kit doit être un dictionnaire.")
    texte = brut[m.end() :]

    quartier = _chaine(chemin, data, "quartier")
    if quartier not in cards.DECKS:
        connus = ", ".join(sorted(cards.DECKS))
        raise _erreur(chemin, f"quartier inconnu « {quartier} » (connus : {connus}).")
    pretires = _chaine(chemin, data, "pretires")
    if pretires not in fiches.JEUX:
        connus = ", ".join(sorted(fiches.JEUX))
        raise _erreur(
            chemin, f"jeu de prétirés inconnu « {pretires} » (connus : {connus})."
        )

    if not (TEXTES / f"{quartier}.md").is_file():
        raise _erreur(
            chemin,
            f"pas de texte de décor pour « {quartier} » : écrire "
            f"templates/kits/{quartier}.md (voir etheria-en-bref.md).",
        )

    deck = cards.DECKS[quartier]["cards"]
    cartes = []
    for entree in data.get("cartes") or []:
        if not (isinstance(entree, dict) and len(entree) == 1):
            raise _erreur(chemin, f"carte mal écrite : {entree!r} (famille: titre).")
        ((famille, titre),) = entree.items()
        trouvees = [c for c in deck if c[0] == famille and c[1] == titre]
        if not trouvees:
            raise _erreur(
                chemin,
                f"carte introuvable dans le deck « {quartier} » : {famille}: {titre}.",
            )
        cartes.append(trouvees[0])

    scenes = []
    for entree in data.get("scenes") or []:
        if not (
            isinstance(entree, dict)
            and isinstance(entree.get("titre"), str)
            and isinstance(entree.get("duree"), int)
        ):
            raise _erreur(
                chemin, f"scène mal écrite : {entree!r} (titre: …, duree: minutes)."
            )
        titre, duree = entree["titre"], entree["duree"]
        if f"\n## {titre} ({duree} minutes" not in texte:
            raise _erreur(
                chemin,
                f"aucune section « ## {titre} ({duree} minutes) » : le titre "
                "ou la durée du front matter ne suit plus la page.",
            )
        scenes.append((titre, duree))
    if not scenes:
        raise _erreur(chemin, "kit.scenes est vide.")

    return Kit(
        slug=chemin.stem,
        source=chemin,
        texte=texte,
        titre=_chaine(chemin, data, "titre"),
        sous_titre=_chaine(chemin, data, "sous_titre"),
        quartier=quartier,
        pretires=pretires,
        cartes=cartes,
        scenes=scenes,
    )


def _charger_kits():
    kits = []
    for chemin in sorted(SCENARIOS.glob("*.md")):
        kit = _lire_kit(chemin)
        if kit:
            kits.append(kit)
    return kits


def _date_edition(chemin):
    """Date du dernier commit de la page du scénario (aujourd'hui à défaut)."""
    try:
        sortie = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", str(chemin)],
            cwd=RACINE,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        jour = datetime.date.fromisoformat(sortie)
    except (OSError, subprocess.CalledProcessError, ValueError):
        jour = datetime.datetime.now().astimezone().date()
    return jour.strftime("%d/%m/%Y")


def _verifier_textes():
    """Les pages que chaque texte du décor déclare résumer existent."""
    for fichier in sorted(TEXTES.glob("*.md")):
        m = FRONT_MATTER_RE.match(fichier.read_text(encoding="utf-8"))
        sources = (yaml.safe_load(m.group(1)) or {}).get("sources") if m else None
        if not isinstance(sources, list) or not sources:
            raise _erreur(fichier, "front matter sans liste `sources:`.")
        for source in sources:
            if not (DOCS / str(source)).is_file():
                raise _erreur(fichier, f"source introuvable : docs/{source}.")


_verifier_textes()
KITS = _charger_kits()
DATES = {k.slug: _date_edition(k.source) for k in KITS}


# ============================================================
# Markdown du wiki -> HTML du kit
# ============================================================


def _sans_front_matter(texte):
    m = FRONT_MATTER_RE.match(texte)
    return texte[m.end() :] if m else texte


def _decaler_titres(texte, niveau_haut):
    """Ramène le titre le plus haut de l'extrait au niveau `niveau_haut`."""
    niveaux = [len(m.group(1)) for m in TITRE_RE.finditer(texte)]
    if not niveaux:
        return texte
    ecart = niveau_haut - min(niveaux)
    return TITRE_RE.sub(
        lambda m: "#" * min(6, len(m.group(1)) + ecart) + " " + m.group(2), texte
    )


def _section(texte, titre, chemin):
    for m in TITRE_RE.finditer(texte):
        if m.group(2) == titre:
            niveau = len(m.group(1))
            suite = texte[m.end() :]
            fin = re.search(rf"^#{{1,{niveau}}} ", suite, re.MULTILINE)
            return texte[m.start() : m.end() + (fin.start() if fin else len(suite))]
    raise RuntimeError(
        f"docs/{chemin} : section « {titre} » introuvable (utilisée par "
        "scripts/kits.py)."
    )


def _passage(texte, debut, fin, chemin):
    i = texte.find(debut)
    j = texte.find(fin, i) if fin else len(texte)
    if i < 0 or j < 0:
        raise RuntimeError(
            f"docs/{chemin} : passage « {debut} » … « {fin} » introuvable "
            "(utilisé par scripts/kits.py)."
        )
    return texte[i:j]


def _extrait_markdown(extrait, kit):
    """Markdown d'un extrait, titres ramenés au niveau 2."""
    chemin = extrait.page.format(quartier=kit.quartier)
    fichier = extrait.racine / chemin
    try:
        texte = fichier.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise RuntimeError(
            f"{fichier.relative_to(RACINE).as_posix()} introuvable (scripts/kits.py)."
        ) from exc
    texte = BALISE_RE.sub("", _sans_front_matter(texte))
    if extrait.section:
        texte = _section(texte, extrait.section.format(nom=kit.nom_quartier), chemin)
    if extrait.debut:
        return chemin, _passage(texte, extrait.debut, extrait.fin, chemin)
    texte = _decaler_titres(texte, 2)
    if extrait.titre is not None:
        nouveau = extrait.titre.format(nom=kit.nom_quartier)
        remplacement = f"## {nouveau}\n" if nouveau else ""
        texte = re.sub(
            r"^## .*\n", lambda _: remplacement, texte, count=1, flags=re.MULTILINE
        )
    return chemin, texte


ETIQUETTES = {
    "ville": "Lieu",
    "region": "Région",
    "donjon": "Donjon",
    "pnj": "PNJ",
    "faction": "Faction",
    "mj": "MJ",
    "regle": "Règle",
    "nouvelles": "Nouvelles",
    "danger": "Menace",
    "secret": "Secret",
    "intrigue": "Intrigue",
    "tresor": "Trésor",
    "dans-ce-kit": "Dans ce kit",
}
_TITRE_ENCADRE_RE = re.compile(
    r'<div class="admonition ([a-z0-9-]+)">\s*<p class="admonition-title">'
)
_LIEN_RE = re.compile(r'(href|src)="([^"]+)"')


def _site_url():
    config = yaml.safe_load((RACINE / "mkdocs.yml").read_text(encoding="utf-8"))
    url = config.get("site_url") or "/"
    return url if url.endswith("/") else url + "/"


SITE_URL = _site_url()


def _reecrire_liens(code, chemin):
    """Liens vers le site publié (URL absolues), images relatives à docs/."""
    dossier = posixpath.dirname(chemin)

    def _remplacer(m):
        attribut, cible = m.groups()
        if re.match(r"^([a-z]+:|#|/)", cible):
            return m.group(0)
        page, _, ancre = cible.partition("#")
        page = posixpath.normpath(posixpath.join(dossier, page))
        if attribut == "src":
            return f'src="{page}"'
        if page.endswith(".md"):
            page = page[:-3]
            page = page[: -len("index")] if page.endswith("index") else page + "/"
        return f'href="{SITE_URL}{page}{"#" + ancre if ancre else ""}"'

    return _LIEN_RE.sub(_remplacer, code)


def _html(texte, chemin="scenarios/"):
    md = markdown.Markdown(
        extensions=[
            ObsidianCalloutsExtension(),
            "admonition",
            "pymdownx.details",
            "pymdownx.superfences",
            "attr_list",
            "md_in_html",
            "tables",
        ]
    )
    code = md.convert(texte)
    code = _TITRE_ENCADRE_RE.sub(
        lambda m: (
            m.group(0)
            + f'<span class="etiquette">{ETIQUETTES.get(m.group(1), m.group(1))}</span>'
        ),
        code,
    )
    return _reecrire_liens(code, chemin)


def _extraits(extraits, kit):
    return "\n".join(
        _html(t, c) for c, t in (_extrait_markdown(e, kit) for e in extraits)
    )


def _dans_ce_kit(texte):
    """Encadré sans titre : l'étiquette « Dans ce kit » suffit."""
    return (
        '<div class="admonition dans-ce-kit"><p>'
        f'<span class="etiquette">{ETIQUETTES["dans-ce-kit"]}</span>'
        f"{html.escape(texte)}</p></div>"
    )


def _tableau(entetes, lignes, classe=""):
    attribut = f' class="{classe}"' if classe else ""
    tete = "".join(f"<th>{e}</th>" for e in entetes)
    corps = "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in li) + "</tr>" for li in lignes
    )
    return (
        f"<table{attribut}><thead><tr>{tete}</tr></thead><tbody>{corps}</tbody></table>"
    )


def _avant_de_jouer(kit):
    """Lignes du tableau « Avant de jouer » de la page du scénario."""
    section = _section(kit.texte, "Avant de jouer", f"scenarios/{kit.slug}.md")
    lignes = []
    for ligne in section.splitlines():
        if ligne.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", ligne):
            cellules = [c.strip() for c in ligne.strip("|").split("|")]
            lignes.append((cellules[0], cellules[1]))
    if len(lignes) < 2:
        raise _erreur(kit.source, "pas de tableau dans « Avant de jouer ».")
    return dict(lignes[1:])  # sans la ligne d'en-tête


# ============================================================
# Parties du kit
# ============================================================

E = html.escape


def _partie_decor(kit):
    return (
        "<h1>Planter le décor</h1>"
        + _dans_ce_kit(
            "Ces pages résument le wiki pour la séance : la cité, puis le "
            "quartier où elle se joue. La présentation de la cité et la "
            "description du quartier peuvent être lues aux joueurs ; les "
            "menaces et le concept restent derrière l'écran."
        )
        + _extraits(DECOR, kit)
    )


def _partie_scenario(kit):
    texte = BALISE_RE.sub("", kit.texte)
    texte = re.sub(r"^# .*\n", "", texte, count=1, flags=re.MULTILINE)
    return f"<h1>{E(kit.titre)}</h1>" + _html(texte, f"scenarios/{kit.slug}.md")


def _partie_aide_memoire(kit):
    chemin, texte = _extrait_markdown(AIDE_MEMOIRE, kit)
    return (
        "<h1>Aide-mémoire des règles</h1>"
        + _dans_ce_kit("Reprend l'aide-mémoire du wiki (annexes).")
        + f'<div class="deux-colonnes">{_html(texte, chemin)}</div>'
    )


def _partie_suivi(kit):
    pretires = fiches.JEUX[kit.pretires]["pretires"]
    table = _tableau(
        [
            "Joueur",
            "Aventurier",
            "Aspect libre (écrit en ouverture)",
            "Destin",
            "Réputation : axe déplacé, acte cité",
        ],
        [["", "", "", '<span class="points">○○○◌◌</span>', ""] for _ in pretires],
        "formulaire",
    )
    minutage = _tableau(
        ["", "Scène", "Prévu", "Début réel", "Notes"],
        [
            ['<span class="case">☐</span>', E(titre), f"{duree} minutes", "", ""]
            for titre, duree in kit.scenes
        ],
        "formulaire",
    )
    pnj = _section(kit.texte, "PNJ et oppositions", f"scenarios/{kit.slug}.md")
    aspects = _tableau(
        ["Aspect", "Posé par / sur", "Invocations gratuites", "Scène"],
        [["", "", '<span class="points">☐☐</span>', ""] for _ in range(4)],
        "formulaire",
    )
    chemin, regle = _extrait_markdown(JOURNAL, kit)
    journal = _tableau(
        ["Quartier", "Choix", "Trace visible", "Portée"],
        [[E(kit.nom_quartier), "", "", ""]] + [["", "", "", ""] for _ in range(2)],
        "formulaire",
    )
    return (
        "<h1>Feuille de suivi du MJ</h1>"
        + _dans_ce_kit(
            "Formulaire ajouté pour ce kit, à remplir au crayon. Le tableau "
            "des PNJ et la règle du journal des altérations sont repris du wiki."
        )
        + "<h2>La table</h2>"
        + table
        + "<h2>Minutage</h2>"
        + minutage
        + _html(pnj, f"scenarios/{kit.slug}.md")
        + "<h2>Aspects posés en cours de séance</h2>"
        + aspects
        + "<h2>Journal des altérations</h2>"
        + _html(regle, chemin)
        + journal
    )


def _partie_joueurs(kit):
    infos = _avant_de_jouer(kit)
    seance = _tableau(
        ["", ""],
        [
            ["Scénario", E(kit.titre)],
            ["Durée", E(infos.get("Durée", "").split(",")[0])],
            ["Thèmes sensibles", E(infos.get("Thèmes sensibles", ""))],
        ],
    ).replace("<thead><tr><th></th><th></th></tr></thead>", "")
    return (
        '<p class="surtitre">À lire avant de jouer</p>'
        "<h1>Éthéria, Cité des Concepts</h1>"
        + _extraits(JOUEURS, kit)
        + "<h2>La séance</h2>"
        + seance
        + _dans_ce_kit(
            "Les cartes de sécurité sont sur la table : chacun peut en poser "
            "une à tout moment, sans avoir à se justifier."
        )
    )


def _partie_verso(kit):
    chemin, texte = _extrait_markdown(AIDE_MEMOIRE, kit)
    return (
        '<div class="verso"><p class="surtitre">Au dos de ta fiche</p>'
        "<h1>Les règles en une page</h1>"
        f'<div class="deux-colonnes">{_html(texte, chemin)}</div></div>'
    )


def _couverture(kit):
    infos = _avant_de_jouer(kit)
    blason = cards.DECKS[kit.quartier]["blason"].relative_to(DOCS).as_posix()
    lignes = "".join(
        f"<tr><th>{E(k)}</th><td>{E(v)}</td></tr>" for k, v in infos.items()
    )
    return (
        '<div class="couverture">'
        '<p class="surtitre">Éthéria, Cité des Concepts</p>'
        f'<img src="{blason}" alt="">'
        f"<h1>{E(kit.titre)}</h1>"
        f'<p class="sous-titre">{E(kit.sous_titre)}</p>'
        f'<p class="quartier">{E(kit.nom_quartier)}</p>'
        f"<table><tbody>{lignes}</tbody></table>"
        f'<p class="edition">Kit prêt à jouer, édité le {DATES[kit.slug]}, des '
        "équilibrages pourraient être à faire pendant la partie</p>"
        "</div>"
    )


AVANT_D_IMPRIMER = """
<h2>Avant d'imprimer</h2>
<ul>
<li>Tout le PDF s'imprime en A4, recto verso, retournement sur le bord
long, à 100 % (sans « ajuster à la page », pour que les cartes gardent
leur format 63 × 88 mm et que rectos et versos coïncident).</li>
<li>Chaque partie commence sur une page impaire : on peut imprimer le
PDF d'un seul tenant, ou partie par partie d'après les pages
ci-dessus.</li>
<li>Les fiches de prétirés portent au dos un rappel des règles : une
feuille par joueur.</li>
<li>Les planches de cartes se découpent le long des traits de coupe.</li>
</ul>
<h2>Ce kit fournit les informations nécessaires pour jouer dans
l'univers d'Éthéria</h2>
<p>L'ensemble des éléments présentés dans ce kit proviennent de
l'univers Éthéria, Cité des Concepts. Ainsi, nul besoin de parcourir
l'entièreté de l'univers pour comprendre et faire jouer ce scénario.
Le label DANS CE KIT permet d'identifier des éléments qui n'ont pas
encore été validés et intégrés au jeu de rôle ; cela reprend la fiche
de suivi pour MJ qui est toujours en cours de calibrage et des
remarques qui permettent d'utiliser les scénarios de manière liée ou
indépendante, sur des durées de deux ou trois heures, la durée
envisagée.</p>
"""


@dataclass
class Partie:
    """Une partie du kit : du HTML (rendu par WeasyPrint) ou un PDF déjà fait."""

    nom: str
    detail: str
    impression: str
    html: str | None = None
    pdf: bytes | None = None
    pied: str = ""
    regles_au_dos: bool = False  # une page de règles après chaque page


def _sommaire(parties, pages):
    """`pages` : (première, dernière) page de chaque partie, ou None."""
    lignes = []
    for partie, plage in zip(parties, pages, strict=True):
        contenu = f'{E(partie.nom)}<span class="detail">{E(partie.detail)}</span>'
        if plage is None:
            lignes.append([contenu, E(partie.impression)])
        else:
            debut, fin = plage
            texte = str(debut) if debut == fin else f"{debut} à {fin}"
            lignes.append([texte, contenu, E(partie.impression)])
    entetes = ["Contenu", "Impression"]
    if pages and pages[0] is not None:
        entetes.insert(0, "Pages")
    return (
        '<div class="sommaire"><h1>Dans ce kit</h1>'
        + _tableau(entetes, lignes, f"colonnes-{len(entetes)}")
        + AVANT_D_IMPRIMER
        + "</div>"
    )


def _feuilles(n):
    return f"{n} feuille{'s' if n > 1 else ''}"


def _parties(kit):
    """Les parties du kit, après la couverture et le sommaire."""
    pretires = fiches.JEUX[kit.pretires]["pretires"]
    noms = [p["nom"] for p in pretires]
    nb_cartes = len(kit.cartes)
    deck = cards.DECKS[kit.quartier]
    cartes_pdf = cards.render_deck_pdf(
        {"quartier": deck["quartier"], "blason": deck["blason"], "cards": kit.cartes}
    )
    securite = SECURITE_PDF.read_bytes()
    nb_securite = len(PdfReader(io.BytesIO(securite)).pages)
    return [
        Partie(
            "Planter le décor",
            "La cité, les courants, les Gardiens, le quartier, le concept",
            "MJ",
            html=_partie_decor(kit),
            pied=f"Éthéria · {kit.titre}",
        ),
        Partie(
            "Le scénario",
            "Scènes, oppositions chiffrées, PNJ",
            "MJ",
            html=_partie_scenario(kit),
            pied=f"Éthéria · {kit.titre}",
        ),
        Partie(
            "Aide-mémoire des règles",
            "Fate Accelerated, réputation, évolution",
            "MJ",
            html=_partie_aide_memoire(kit),
            pied=f"Éthéria · {kit.titre}",
        ),
        Partie(
            "Feuille de suivi du MJ",
            "Table, minutage, PNJ, aspects, journal des altérations",
            "MJ, à remplir",
            html=_partie_suivi(kit),
            pied=f"Éthéria · {kit.titre}",
        ),
        Partie(
            "Page joueurs",
            "La cité, ce que l'on incarne, le quartier, les thèmes de la séance",
            "1 feuille, à faire circuler (ou 1 par joueur)",
            html=_partie_joueurs(kit),
            pied=f"Éthéria · {kit.titre} · page joueurs",
        ),
        Partie(
            "Fiches des prétirés",
            ", ".join(noms) + " ; règles au dos",
            f"{_feuilles(len(noms))}, 1 par joueur",
            pdf=fiches.render_fiches_pdf(kit.pretires),
            regles_au_dos=True,
        ),
        Partie(
            f"Cartes citées ({nb_cartes})",
            " ; ".join(
                f"{titre} ({cards.FAMILY_LABELS[famille].lower()})"
                for famille, titre, _ in kit.cartes
            ),
            f"{_feuilles(math.ceil(nb_cartes / (cards.COLS * cards.ROWS)))} à découper",
            pdf=cartes_pdf,
        ),
        Partie(
            "Cartes de sécurité",
            "Carte X, Passer, Ralentir, Hors personnage, Silence, carte libre",
            f"{_feuilles(math.ceil(nb_securite / 2))} à découper",
            pdf=securite,
        ),
    ]


# ============================================================
# Rendu PDF (WeasyPrint + pypdf)
# ============================================================


def _document(corps, titre):
    return (
        '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
        f"<title>{E(titre)}</title></head><body>{corps}</body></html>"
    )


_STYLE = None


def _style():
    """Feuille du kit et polices, chargées une fois pour tous les rendus
    (décompresser les woff2 coûte autant que mettre une partie en page)."""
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


def _mettre_en_page(corps, titre):
    """Document WeasyPrint mis en page, sans pied de page (voir _numeroter)."""
    assert HTML is not None
    feuille, polices = _style()
    document = HTML(string=_document(corps, titre), base_url=str(DOCS) + "/")
    return document.render(
        stylesheets=[feuille], font_config=polices, presentational_hints=True
    )


def _rendre(corps, titre):
    """PDF d'un morceau de HTML, sans pied de page."""
    return _mettre_en_page(corps, titre).write_pdf()


def _rendre_parties(parties, titre):
    """Pages PDF de chaque partie HTML, mises en page en un seul document.

    Un document par kit plutôt qu'un par partie : WeasyPrint n'embarque
    (et ne découpe) les polices qu'une fois.
    """
    html_parties = [p for p in parties if p.html is not None]
    corps = "".join(
        f'<section class="partie" id="partie-{i}">{p.html}</section>'
        for i, p in enumerate(html_parties)
    )
    document = _mettre_en_page(corps, titre)
    debuts = []
    for i in range(len(html_parties)):
        ancre = f"partie-{i}"
        debuts.append(
            next(n for n, page in enumerate(document.pages) if ancre in page.anchors)
        )
    pages = PdfReader(io.BytesIO(document.write_pdf())).pages
    fins = debuts[1:] + [len(pages)]
    return {
        id(p): list(pages[d:f])
        for p, d, f in zip(html_parties, debuts, fins, strict=True)
    }


def _nb_pages(pdf):
    return len(PdfReader(io.BytesIO(pdf)).pages)


def _numeroter(pages, gauche, droite, premiere, total):
    """Pose le pied de page sur des pages déjà rendues.

    Les numéros (« 12/42 ») ne sont connus qu'une fois toutes les
    parties rendues : les poser après coup évite un second rendu
    WeasyPrint de chaque partie.
    """
    fiches._enregistrer_polices()
    tampon = io.BytesIO()
    c = canvas.Canvas(tampon, pagesize=A4)
    for n in range(premiere, premiere + len(pages)):
        c.setFont(fiches.TEXTE, 9)
        c.setFillColorRGB(*fiches.GRIS)
        c.drawString(16 * mm, 10 * mm, gauche)
        c.drawRightString(A4[0] - 16 * mm, 10 * mm, f"{droite} · {n}/{total}")
        c.showPage()
    c.save()
    calques = PdfReader(tampon).pages
    for page, calque in zip(pages, calques, strict=True):
        page.merge_page(calque)


def _render_kit_pdf(kit):
    parties = _parties(kit)
    verso = PdfReader(io.BytesIO(_rendre(_partie_verso(kit), kit.titre)))
    if len(verso.pages) != 1:
        raise RuntimeError(
            "Les règles au dos des fiches (annexes/aide-memoire.md) "
            "dépassent une page : raccourcir l'aide-mémoire ou réduire "
            ".verso dans templates/kit.css."
        )

    # Pages de chaque partie, rendues une seule fois.
    rendues = _rendre_parties(parties, kit.titre)
    contenus = []
    for partie in parties:
        if partie.html is not None:
            pages = rendues[id(partie)]
        else:
            pages = list(PdfReader(io.BytesIO(partie.pdf or b"")).pages)
        if partie.regles_au_dos:
            pages = [p for recto in pages for p in (recto, verso.pages[0])]
        contenus.append(pages)

    # Couverture et sommaire, qui donne les pages de chaque partie ; à
    # refaire si le sommaire change lui-même de longueur.
    taille_entree = 2
    for _ in range(2):
        plages, debut = [], 1
        for taille in [taille_entree] + [len(c) for c in contenus]:
            debut += debut % 2 == 0  # chaque partie sur une page impaire
            plages.append((debut, debut + taille - 1))
            debut += taille
        total = debut - 1
        entree = _rendre(_couverture(kit) + _sommaire(parties, plages[1:]), kit.titre)
        if _nb_pages(entree) == taille_entree:
            break
        taille_entree = _nb_pages(entree)
    entree_pages = list(PdfReader(io.BytesIO(entree)).pages)

    pied_mj = f"Éthéria · {kit.titre}"
    _numeroter(entree_pages[1:], pied_mj, kit.titre, 2, total)
    for partie, pages, (premiere, _) in zip(parties, contenus, plages[1:], strict=True):
        if partie.pied:
            _numeroter(pages, partie.pied, kit.titre, premiere, total)

    sortie = PdfWriter()
    for pages in [entree_pages, *contenus]:
        if len(sortie.pages) % 2:
            sortie.add_blank_page(*A4)
        for page in pages:
            sortie.add_page(page)
    sortie.add_metadata(
        {
            "/Title": f"Éthéria : {kit.titre} (kit prêt à jouer)",
            "/Author": "Éthéria, Cité des Concepts",
        }
    )
    tampon = io.BytesIO()
    sortie.write(tampon)
    return tampon.getvalue()


# ============================================================
# Aperçu HTML (sans WeasyPrint)
# ============================================================


def _pages_png(pdf, dpi=110):
    document = pdfium.PdfDocument(pdf)
    images = []
    for page in document:
        image = page.render(scale=dpi / 72).to_pil()
        tampon = io.BytesIO()
        image.save(tampon, format="PNG", optimize=True)
        images.append(tampon.getvalue())
    return images


def _render_kit_html(kit):
    """Aperçu HTML du kit et images de ses pages déjà en PDF."""
    dossier = f"assets/scenarios/etheria-kit-{kit.slug}"
    parties = _parties(kit)
    fichiers = {}
    blocs = [
        (
            '<div class="avertissement"><p><strong>Aperçu local, sans '
            "WeasyPrint.</strong> Contenu et style du kit, mais pas sa "
            "pagination : le PDF n'est produit qu'en CI (ou sous Linux).</p></div>"
        ),
        f'<section class="partie">{_couverture(kit)}{_sommaire(parties, [None] * len(parties))}</section>',
    ]
    n = 0
    for partie in parties:
        if partie.html is not None:
            blocs.append(f'<section class="partie">{partie.html}</section>')
            continue
        for image in _pages_png(partie.pdf):
            n += 1
            chemin = f"{dossier}/page-{n:02d}.png"
            fichiers[chemin] = image
            blocs.append(
                f'<div class="page-image"><img src="{chemin}" '
                f'alt="{E(partie.nom)}"></div>'
            )
        if partie.regles_au_dos:
            blocs.append(f'<section class="partie">{_partie_verso(kit)}</section>')
    feuille = FEUILLE_CSS.read_text(encoding="utf-8")
    page = (
        '<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
        '<base href="../../">'
        f"<title>{E(kit.titre)} : kit prêt à jouer (aperçu)</title>"
        f"<style>{feuille}</style></head><body>{''.join(blocs)}</body></html>"
    )
    fichiers[f"{dossier}.html"] = page.encode("utf-8")
    return fichiers


# ============================================================
# Interface avec scripts/prebuild.py
# ============================================================

# Fichiers dont dépend generer_fichiers(), en plus de ce module : si
# aucun n'a changé, scripts/prebuild.py réutilise les kits déjà
# générés.
ENTREES = [
    SCENARIOS,
    DOCS / "cite",
    TEXTES,
    DOCS / "presentation.md",
    DOCS / "annexes" / "aide-memoire.md",
    DOCS / "mener" / "consequences.md",
    fiches.PRETIRES_JSON_PATH,
    cards.DECKS_JSON_PATH,
    DOCS / "assets" / "fonts",
    DOCS / "assets" / "blasons",
    DOCS / "assets" / "icons",
    SECURITE_PDF,
    FEUILLE_CSS,
    Path(cards.__file__),
    Path(fiches.__file__),
    RACINE / "scripts" / "obsidian_callouts.py",
]

# Ce qui change le résultat sans changer un fichier : le rendu (PDF ou
# aperçu HTML) et la date d'édition, tirée de git.
VARIANTE = ("pdf" if PDF else "html") + "".join(f" {k}={v}" for k, v in DATES.items())


def generer_fichiers() -> dict[str, bytes]:
    """Kits à publier, indexés par chemin relatif au dossier docs."""
    fichiers = {}
    for kit in KITS:
        if PDF:
            chemin = f"assets/scenarios/etheria-kit-{kit.slug}.pdf"
            fichiers[chemin] = _render_kit_pdf(kit)
        else:
            fichiers.update(_render_kit_html(kit))
    if KITS and not PDF:
        print(
            "  kits : WeasyPrint indisponible, aperçus HTML seulement "
            "(assets/scenarios/etheria-kit-<slug>.html)."
        )
    return fichiers


def remplacer_balises(markdown: str, src_uri: str, site_url: str) -> str:
    """Aucune balise : les liens vers les kits sont écrits dans les pages."""
    return markdown
