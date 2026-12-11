<!-- cSpell:ignore-file -->
# MAP — `Spigushe/etheria-cite-concepts`

> Document de navigation rapide. État constaté sur la branche `main` (livre de jeu version 1.1.0), partie du tag v1.1.0-lara-d-alve « Lara d'Alve ». Wiki MkDocs Material en français, publié sur GitHub Pages : <https://spigushe.github.io/etheria-cite-concepts/>

## En une phrase

Wiki de campagne JdR perso : **Ethéria, Cité des Concepts** — un univers où chaque quartier incarne un concept philosophique. Depuis la refonte en livre de jeu, le wiki suit sept parties : Ouverture, I. La cité, II. Jouer, III. Mener, IV. Campagne, V. Scénarios, Annexes.

## Stack technique

| Élément | Détail |
| --- | --- |
| Générateur | MkDocs + Material (fr), 3 palettes (épuré / parchemin / nocturne), polices auto-hébergées (`font: false`) |
| Config prod | `mkdocs.yml` (référence CI, inclut plugin `to-pdf` → `pdf/etheria-jdr.pdf`) |
| Config dev | `mkdocs.dev.yml` (hérite de prod **sans** `to-pdf` — WeasyPrint/GTK absent sous Windows). Lancer avec `uv run python -m mkdocs serve -f mkdocs.dev.yml` (le `python -m` est requis pour importer `scripts/obsidian_callouts.py`) |
| Pré-build | `scripts/prebuild.py` (lancé par `make.py dev`, `build`, `build-pdf`) recopie `docs/` dans `build/docs/` (non commité, `docs_dir` de `mkdocs.yml`), en remplaçant les balises `{{ … }}` et en ajoutant les fichiers générés ; plus aucun `hooks:` MkDocs. Modules appelés, chacun avec `generer_fichiers()` et `remplacer_balises()` : `scripts/changelog.py` (injecte `{{ changelog }}` depuis `CHANGELOG.md` dans `docs/changelog.md`) · `scripts/cards.py` (génère PNG recto + PDF recto-verso des cartes au build, rien de committé) · `scripts/fiches.py` (remplit les fiches PDF A4 des prétirés au build depuis `pretires.json`, rien de committé ; balises `{{ pretires: <jeu> }}` et `{{ fiches_pdf: <jeu> }}`) · `scripts/kits.py` (assemble le kit PDF de chaque scénario à front matter `kit:`, rien de committé ; WeasyPrint pour les pages de texte, `fiches.py` et `cards.py` pour fiches et cartes, `pypdf` pour l'assemblage ; sans WeasyPrint, aperçu HTML `etheria-kit-<slug>.html` à la place) · `scripts/ecran.py` (met en page l'écran du MJ en deux formats, portrait et paysage, 8 pages A4 recto verso chacun : face MJ depuis `templates/ecran/volet-<n>.md` et `templates/ecran.css`, verso depuis `templates/ecran/fonds/` (frise du paysage imprimée par Chromium via `scripts/frise_paysage.js`, Node + Playwright requis) → `assets/ecran/etheria-ecran-<format>.pdf`, rien de committé ; sans WeasyPrint, aperçu `etheria-ecran-<format>.html` de la face MJ) |
| Extension MD locale | `scripts/obsidian_callouts.py` : syntaxe `> [!TYPE] Titre`. Types : VILLE, PNJ, FACTION, REGLE, NOUVELLES, DANGER, SECRET, INTRIGUE, TRESOR, **MJ** (hors-fiction meneur). CSS : `docs/assets/stylesheets/callouts.css` |
| Dépendances | **uv** : `pyproject.toml` (+ groupe `dev` : ruff, ty, stubs), `uv.lock`. Python 3.13 imposé par `requires-python = "==3.13.*"`. `uv sync` pour installer, `uv add` pour ajouter |
| CI/CD | `.github/workflows/checks.yml` (push sur `main`, `proj-*` (chantiers) et `fix-*` (correctifs), PR, et appelé par deploy) : ruff, ty, cspell, markdownlint, Playwright 1.63.0 installé hors du dépôt (frise de l'écran), build strict avec export PDF (même build qu'au déploiement). `.github/workflows/deploy.yml` — déclenché sur push de **tag `v*`**, après `checks`, `setup-uv` + `uv sync --locked --no-dev`, `ENABLE_PDF_EXPORT=1`, reprend l'artefact `frise-paysage` de `checks`, déploie sur Pages |
| Qualité | `mkdocs build --strict`, cspell (`cspell.json`), markdownlint (`npx --yes markdownlint-cli2@0.24.1` ; règles dans `.markdownlint.json`, fichiers contrôlés dans `.markdownlint-cli2.jsonc`) |
| Versioning | Keep a Changelog + SemVer. Tags nommés : PNJ pour mineure (`v0.10.0-eudemos`), événement historique d'Ethéria pour majeure, un correctif reprend le nom de la version qu'il corrige, sans suffixe (`v0.11.1-silys`) ; les tags antérieurs à la 0.11.1 portent encore un `-N` (`v0.10.3-eudemos-3`) |

## Arborescence commentée

```text
CHANGELOG.md                  ← source de vérité version (injecté dans le site)
mkdocs.yml / mkdocs.dev.yml   ← nav complète dans mkdocs.yml (clé `nav:`), en sept parties
pyproject.toml / uv.lock      ← dépendances (uv)
scripts/                      ← pré-build + extension markdown (voir tableau ci-dessus)
build/docs/                   ← généré par scripts/prebuild.py, non commité : ne jamais l'éditer
templates/                    ← back_cover.html.j2 + styles.scss (export PDF) + kit.css (kits des scénarios)
│                                + ecran.css (écran du MJ)
├── kits/                     ← textes de « Planter le décor » des kits : etheria-en-bref.md + 1 par
│                                quartier (<slug>.md) ; front matter `sources:` = pages du wiki résumées
└── ecran/                    ← face MJ de l'écran : volet-1.md … volet-4.md ; front matter `bandeau:`,
    │                            `disposition:` (quartiers | colonnes), `colonnes:` (par format),
    │                            `sources:` = pages du wiki résumées
    └── fonds/                ← verso : portrait-a…d.jpg (écran portrait) ; frise-paysage.svg (écran paysage,
                                 imprimé en PDF au pré-build par scripts/frise_paysage.js)
docs/
├── index.md                  ← OUVERTURE : le jeu en bref, matériel, comment lire le livre
├── presentation.md           ← ton, thèmes (publics), ce que les joueurs incarnent
├── changelog.md              ← 1 ligne : {{ changelog }}
├── cite/                     ← I. LA CITÉ (lore, joueurs et MJ)
│   ├── introduction.md       ← la cité, ce qu'on y vient chercher
│   ├── societe-des-explorateurs.md
│   ├── histoire.md           ← 5 ères (Premier Souffle → Avènement de l'Exploration)
│   ├── cartographie.md       ← Agora Latente + portails
│   ├── personnages.md        ← figures légendaires, courants, Gardiens des Concepts
│   └── quartiers/            ← index (aperçu joueur) + 7 fiches (~125 lignes chacune :
│                                Architecture / Habitants / Dilemmes / Entrer ou Sortir /
│                                Menaces / Ce qu'on raconte / Regard sur les autres)
├── jouer/                    ← II. JOUER (toute la table)
│   ├── regles-de-base.md     ← Fate Accelerated : dés, actions, Destin, stress, licence
│   ├── creer-un-aventurier.md ← guide de remplissage de la fiche imprimable (création, recto, verso)
│   ├── reputation.md         ← cinq axes, échelle à 3 crans par côté
│   ├── evolution.md          ← jalons + tableau « ce qui change sur la fiche, et quand »
│   ├── pretires.md           ← intro + {{ pretires: <jeu> }} par jeu (rendu par scripts/fiches.py)
│   ├── exemple-de-partie.md  ← une scène commentée, dés compris
│   └── securite-de-table.md  ← Carte-X, signaux, cartes de sécurité
├── mener/                    ← III. MENER (MJ)
│   ├── index.md              ← mise en scène, improvisation
│   ├── dilemmes.md           ← les cinq formes de dilemmes
│   ├── consequences.md       ← traces dans la cité, journal des altérations
│   ├── gardiens.md           ← quel Gardien se méfie de quelle tendance
│   ├── oppositions.md        ← chiffrer un PNJ ou une menace (valeurs fixes, 4 profils)
│   ├── ecrire-un-scenario.md ← gabarit commun aux sept scénarios
│   ├── cartes.md             ← ce que fait chaque famille de cartes
│   └── secrets.md            ← le huitième quartier
├── campagne/                 ← IV. CAMPAGNE (MJ)
│   ├── index.md + lancer-une-campagne.md (premières séances, feuilles de suivi provisoires)
│   ├── <slug>.md             ← 7 fichiers quartier : éléments de jeu + 5 trames
│   ├── concepts/<slug>.md    ← 7 fiches concept (callout REGLE "Concept abordé", Philosophes
│   │                            associés, Ce que ça donne en jeu, Questions à poser à la table)
│   ├── quetes-transversales.md
│   └── transitions-entre-quartiers.md (473 lignes : 3 scènes par paire de quartiers)
├── scenarios/                ← V. SCÉNARIOS : index (tableau + kits) + 7 scénarios en scènes
│                                (le-huitieme-fragment.md et le-dernier-jour-du-regent.md
│                                sont les deux initiations) ; front matter `kit:` en tête de
│                                chaque scénario (titre, quartier, prétirés, cartes, scènes)
├── annexes/
│   ├── aide-memoire.md       ← les règles en tableaux (renvoie aux pages de règles)
│   ├── glossaire.md          ← noms propres par quartier + termes de jeu
│   ├── credits.md            ← auteur, droits, licence Fate, images provisoires ; remerciements à venir
│   ├── lexique.md            ← lexique philosophique
│   ├── auteurs/              ← index + 23 fiches auteurs (~30 lignes :
│   │                            "Ce qu'il apporte à Ethéria" / "À retenir pour la table")
│   ├── cartes.md             ← carrousels de cartes par quartier
│   ├── decks-cartes.json     ← données des cartes, 1 clé par slug de quartier (scripts/cards.py)
│   └── pretires.json         ← données des prétirés, 1 clé par jeu (scripts/fiches.py)
└── assets/
    ├── blasons/ et icons/    ← 7 PNG numérotés 1..7 (ordre canonique, cf. tableau)
    ├── fonts/                ← Atkinson Hyperlegible (texte), Spectral (titres), Roboto Mono (woff2)
    ├── javascripts/carrousel.js
    └── stylesheets/          ← callouts.css + extra.css
```

## Les 7 quartiers — table de correspondance

Chaque quartier existe en **4 exemplaires** : lore (`cite/quartiers/`), fiche concept (`campagne/concepts/`), éléments de jeu et aventures (`campagne/`), deck (`annexes/decks-cartes.json`). Même slug partout.

| N° asset | Quartier (slug) | Concept | Philosophes associés (vérifiés dans les fiches) |
| --- | --- | --- | --- |
| 1 | Labyrinthe des Identités `labyrinthe-des-identites` | Identité personnelle (bateau de Thésée) | Hobbes, Locke, Parfit, Plutarque, Ricœur |
| 2 | Concorde du Pacte `concorde-du-pacte` | Contrat social | Hobbes, Locke, Rousseau, Rawls |
| 3 | Balance d'Orion `balance-d-orion` | Utilitarisme | Bentham, Mill, Singer |
| 4 | Gouffre d'Absyr `gouffre-d-absyr` | Absurdité de l'existence | Camus, Nietzsche, Sartre (+ Kierkegaard en contrepoint) |
| 5 | Rails de la Décision `rails-de-la-decision` | Dilemme du tramway | Foot, Thomson, Kant |
| 6 | Jardins de l'Équité `jardins-de-l-equite` | Théorie de la justice | Rawls, Nozick, Sen, Aristote |
| 7 | Citadelle de l'Arété `citadelle-de-l-arete` | Éthique de la vertu | Aristote, Confucius, MacIntyre, Thomas d'Aquin |

Auteurs restants dans `annexes/auteurs/` sans quartier attitré dans les fiches concepts : Kierkegaard (contrepoint au Gouffre, cité dans la nuance de la fiche concept). Rawls, Aristote, Hobbes et Locke apparaissent dans 2 quartiers.

## Où aller selon la demande

| Demande | Fichier(s) à ouvrir en premier |
| --- | --- |
| Modifier la nav / ajouter une page | `mkdocs.yml` (clé `nav:`) |
| Écrire du lore d'un quartier | `docs/cite/quartiers/<slug>.md` (copier la structure d'une fiche existante) |
| Ajouter/modifier une aventure | `docs/campagne/<slug>.md` ; liaisons inter-quartiers → `transitions-entre-quartiers.md` |
| Cartes à jouer | `docs/annexes/decks-cartes.json` (données) + `scripts/cards.py` (génération) + `docs/annexes/cartes.md` (affichage carrousel) + `docs/mener/cartes.md` (règles) |
| Kit prêt à jouer d'un scénario | front matter `kit:` de `docs/scenarios/<slug>.md` (champs décrits en tête de `scripts/kits.py`) ; décor : textes de `templates/kits/` ; pages du wiki reprises telles quelles : listes `JOUEURS`, `AIDE_MEMOIRE`, `JOURNAL` de `scripts/kits.py` ; style `templates/kit.css`. Nouveau scénario : front matter + nav + ligne dans `docs/scenarios/index.md` (lien absolu `assets/scenarios/etheria-kit-<slug>.pdf`) |
| Prétirés (nouveau personnage ou nouveau jeu) | `docs/annexes/pretires.json` (données) ; `scripts/fiches.py` (mise en page) ; balises dans `docs/jouer/pretires.md` et les scénarios |
| Fiches philo | `docs/campagne/concepts/<slug>.md` ou `docs/annexes/auteurs/<auteur>.md` |
| Règles du jeu | `docs/jouer/` (règles de base, fiche, réputation, évolution) + `docs/mener/` (dilemmes, conséquences, Gardiens, oppositions) |
| Nouveau callout | `scripts/obsidian_callouts.py` + `docs/assets/stylesheets/callouts.css` + liste dans `docs/index.md` |
| Publier une version | mettre à jour `CHANGELOG.md` (section `[Non publié]` → version datée + nom), puis tag `v*` → CI fait le reste |
| Style/typo du site | `docs/assets/stylesheets/extra.css`, palettes dans `mkdocs.yml` |
| Export PDF | plugin `to-pdf` dans `mkdocs.yml`, gabarits dans `templates/` |
| Écran du MJ | texte : `templates/ecran/volet-<n>.md` (syntaxe en tête de `scripts/ecran.py`), commun aux deux formats ; style : `templates/ecran.css` (`.portrait`, `.paysage`) ; fonds du verso : `templates/ecran/fonds/` ; liens absolus vers `assets/ecran/etheria-ecran-portrait.pdf` et `-paysage.pdf` dans `docs/index.md` et `docs/mener/index.md`. Écran pensé pour les sept scénarios publiés : un écran plus général viendra ensuite |

## Pièges connus (documentés dans le repo)

1. `mkdocs serve` seul échoue : utiliser `uv run python make.py dev` (PYTHONPATH + pas de WeasyPrint en local).
2. Le build CI est en `--strict` : tout lien interne cassé fait échouer le déploiement (cause du hotfix 0.10.3 : lien mort vers `monde/pitch.md` après renommage Pitch → Présentation en 0.10.2).
3. `docs/changelog.md` ne se modifie jamais à la main : c'est `CHANGELOG.md` racine qui fait foi.
4. Les cartes, les fiches et les kits des scénarios ne sont pas committés : le pré-build les régénère quand leur JSON, leurs entrées (`ENTREES`) ou leur script changent (empreintes dans `build/empreintes.json`). Le site se construit depuis `build/docs/` : éditer `docs/`, jamais `build/docs/` (écrasé au pré-build suivant).
5. Un lien relatif vers un fichier à télécharger (PDF, etc.) passe le build strict local (sans PDF), mais fait échouer l'export PDF en CI (`checks.yml` et déploiement) : `mkdocs-to-pdf` le prend pour une ancre interne. Utiliser une URL absolue (`site_url`), comme le font `cards.py` et `fiches.py` (cause du correctif 0.11.1).
6. Une liste imbriquée s'indente de **quatre** espaces (règle `MD007`) : avec deux, Python-Markdown l'affiche à plat, au niveau de la liste parente.
7. `scripts/cards.py` écrit en dur le chemin relatif des images de cartes (`../assets/cartes/…`), valable pour une page à un seul niveau sous `docs/` (aujourd'hui `docs/annexes/cartes.md`). Si les balises `{{ cartes: … }}` changent de page ou de profondeur, adapter ce chemin, sinon le build strict échoue.
8. L'export PDF (`to-pdf`) suit l'ordre de la `nav` et exclut le changelog (`exclude_pages`). Toute page ajoutée à la `nav` entre dans le livre PDF.
9. Les kits des scénarios (`assets/scenarios/etheria-kit-<slug>.pdf`) sont générés au pré-build par `scripts/kits.py`, et seulement là où WeasyPrint fonctionne (CI, Linux) ; sous Windows, le pré-build produit à la place un aperçu `etheria-kit-<slug>.html` (contenu et style, pas la pagination). Le script échoue si le front matter `kit:` ne suit plus la page (titre ou durée d'une scène, carte renommée dans `decks-cartes.json`) ou si une section reprise du wiki change de titre.
10. Garder `mkdocs<2` dans `pyproject.toml` : MkDocs 2.0 (pré-versions `2.0.devN` depuis août 2026) est une réécriture sans `mkdocs.yml` (il refuse de démarrer s'il en trouve un), sans plugins, hooks, thèmes ni `markdown_extensions`. Material for MkDocs est en fin de vie le 5 mai 2027 ; son successeur est Zensical. Ne pas réinstaller `mkdocs-to-pdf[all]` : cet extra épingle `mkdocs-material==9.7.7`.
11. Les textes de `templates/kits/` résument des pages du wiki, listées dans leur front matter (`sources:`) : toute modification d'une de ces pages (fiche de quartier, fiche concept, introduction, Société, courants, Gardiens) appelle une relecture du texte correspondant, que le build ne détecte pas. Le script vérifie seulement que les sources existent et que chaque quartier utilisé par un scénario a son texte. Ne rien y écrire qui ne soit dans les sources.
12. Les volets de l'écran (`templates/ecran/`) résument eux aussi des pages du wiki (`sources:`) : même relecture à faire quand une source change (règles de base, oppositions, Gardiens, fiches de quartier, scénarios…). `scripts/ecran.py` refuse un volet qui dépasse sa page A4, dans l'un ou l'autre format : il le mesure à part, car WeasyPrint le laisserait déborder sous le pied de page sans passer à la page suivante.
13. La frise du verso paysage (`templates/ecran/fonds/frise-paysage.svg`) ne passe pas par WeasyPrint, qui ignore ses fusions `multiply` et son `textLength` : `scripts/ecran.py` lance `node scripts/frise_paysage.js` (Playwright + Chromium) au pré-build, qui l'imprime dans `build/frise-paysage.pdf`, rien de committé. L'empreinte de ses sources (SVG, script, polices) est écrite à côté (`build/frise-paysage.sha256`) : tant qu'elle correspond, la frise est réutilisée sans Node. Sans Node ni frise à jour, le build PDF échoue. En CI, `checks.yml` installe Playwright et conserve la frise en artefact, que le job `build` de `deploy.yml` récupère. Le grain du papier y est un petit motif répété, pour que Chromium garde le reste en vectoriel.
