# Migration MkDocs : constats du 5 décembre 2026

<!-- cspell:words Found found installed ProperDocs Jinja Pygments pytest mypy hatch pypdfium theme sitemap backticks -->

Ce fichier consigne l'état de la chaîne de build du wiki face à la fin
de vie de Material for MkDocs, ce qui a été vérifié, et le plan retenu.
Il sert de point de départ à chaque reprise du chantier. Les versions
et les dates citées sont celles relevées sur PyPI et sur les sites des
projets le 5 décembre 2026.

## Le contexte

- **MkDocs 2.0** n'existe qu'en pré-versions (`2.0.dev1` à `2.0.dev6`,
  publiées entre août et septembre 2026). Ce n'est pas une évolution
  de la 1.6 mais une réécriture complète : un seul module d'environ
  330 lignes, sans fichier de configuration, sans plugins, sans hooks,
  sans thèmes, sans `markdown_extensions` réglables, avec une nav
  déduite des fichiers. Il refuse de démarrer s'il trouve un
  `mkdocs.yml` (« Found mkdocs.yml config, but mkdocs 2.0 pre-release
  is installed »). Le wiki ne peut pas y passer.
- **MkDocs 1.6.1** reste la dernière version stable de la branche 1.x.
  La borne `mkdocs<2` du `pyproject.toml` empêche toute bascule
  accidentelle vers la 2.0.
- **Material for MkDocs** arrive en fin de vie le **5 mai 2027** : les
  correctifs critiques et de sécurité continuent jusqu'à cette date,
  puis plus rien. Le build l'annonce à chaque lancement depuis la 9.8.
- **Zensical** (0.1.5, publiée le 2 décembre 2026, statut bêta) est le
  successeur proposé par l'équipe de Material. Il lit `mkdocs.yml`
  directement.
- **ProperDocs** (1.6.7) est un fork de MkDocs 1.6 qui garde les
  plugins. L'équipe de Material précise qu'elle ne le recommande pas,
  et il ne résout pas la fin de vie du thème.

## Ce qui a été fait sur cette branche

- Material for MkDocs passe de 9.7.7 à 9.8.2, et PyMdown Extensions de
  13.1 à 13.1.2. La 9.8 est avant tout une version de sécurité : elle
  relève les versions minimales de Jinja2, Markdown, Pygments et
  PyMdown Extensions.
- `mkdocs-to-pdf[all]` devient `mkdocs-to-pdf` : l'extra `[all]`
  épinglait `mkdocs-material==9.7.7` et installait une quarantaine
  d'outils de développement du plugin (pytest, mypy, hatch...).
  Aucun script du dépôt n'en dépendait.
- Contrôles passés en local : build strict (`make.py build`), ruff,
  ty, cspell, markdownlint.
- L'export PDF (`make.py build-pdf`) demande WeasyPrint et GTK,
  absents sous Windows : il est vérifié en CI (voir l'étape 2).

### Étape 2 : les hooks remplacés par un pré-build

- `mkdocs.yml` n'a plus de `hooks:`. Il lit `docs_dir: build/docs`,
  un dossier non commité que prépare `scripts/prebuild.py` : copie de
  `docs/`, balises `{{ ... }}` remplacées, cartes et fiches générées.
- `scripts/changelog.py`, `cards.py` et `fiches.py` n'importent plus
  rien de MkDocs. Chacun expose `generer_fichiers()` (chemin relatif
  vers contenu) et `remplacer_balises(markdown, src_uri, site_url)`.
  `site_url` est lu dans `mkdocs.yml` (PyYAML, désormais déclaré).
- Les cartes et les fiches ne sont régénérées que si leur script ou
  leurs entrées changent (empreintes dans `build/empreintes.json`) :
  premier pré-build en 46 s, suivants en moins d'une seconde.
- `make.py prebuild` est une nouvelle tâche ; `dev`, `build` et
  `build-pdf` la lancent d'abord. `make.py dev` surveille `docs/`,
  `scripts/`, `CHANGELOG.md` et `mkdocs.yml`, et relance le pré-build
  à chaque modification : la page servie se met à jour en une
  quinzaine de secondes, contre une régénération complète des cartes
  à chaque rechargement avec les hooks.
- `checks.yml` s'est déclenché sur les push de la branche
  `migration-mkdocs` le temps du chantier ; il vise désormais les
  branches `proj-*` et `fix-*`.

Vérifications faites :

- **Site MkDocs identique** à celui construit avec les hooks : même
  liste de 462 fichiers, HTML, index de recherche, sitemap, PNG, CSS
  et JS identiques à l'octet près. Les PDF des cartes ne diffèrent que
  par leurs dates de création. Les 12 fiches de prétirés ont le même
  texte et le même rendu page par page ; leurs octets diffèrent, mais
  deux générations successives du même code diffèrent déjà (écart
  antérieur à ce chantier).
- **Zensical 0.1.5** construit le site depuis `build/docs/` en 3 s,
  sans balise brute : carrousels de cartes, fiches des prétirés et
  changelog sont rendus. Les seules accolades doubles restantes sont
  des citations de balises dans le texte du changelog, entre
  backticks, comme avec MkDocs.
- Rechargement de `make.py dev` testé : `build/docs/` mis à jour en
  4 s après la modification d'une page, page servie à jour en 13 s.
- **CI verte** sur la branche (commit `cd9e026`, workflow
  « Vérifications ») : ruff, ty, cspell, markdownlint, puis build
  strict avec export PDF. Le pré-build y prend 17,5 s (cartes et
  fiches générées à neuf), et `site/pdf/etheria-jdr.pdf` est produit.
  Le build complet prend 31 s.

## Essai de Zensical sur une copie du dépôt

Commande lancée depuis une copie propre (`git archive HEAD`), avec
`PYTHONPATH` pointant sur la racine pour que `scripts` soit importable :

```text
zensical build -f mkdocs.dev.yml --strict
```

| Élément du dépôt | Résultat avec Zensical 0.1.5 |
| --- | --- |
| `mkdocs.yml` avec `INHERIT` | Lu tel quel |
| Nav imbriquée en sept parties | Rendue |
| `extra_css`, `extra_javascript` | Chargés |
| `custom_dir` (footer personnalisé) | Rendu, classes `etheria-footer-*` présentes |
| Trois palettes (`epure`, `default`, `mystere`) | Présentes dans la page |
| Extension locale `scripts.obsidian_callouts` | Fonctionne, si `scripts` est importable (`PYTHONPATH`) |
| `admonition`, `pymdownx.details`, `superfences`, `attr_list`, `md_in_html`, `toc` | Pris en charge |
| `--strict` | Pris en charge (liens et ancres) ; « No issues found » |
| Temps de build | 2 s, contre 40 s avec MkDocs |
| `hooks:` (changelog, cartes, fiches) | **Ignorés sans erreur** |
| Plugin `to-pdf` (livre PDF) | **Ignoré sans erreur** |

Effets des hooks ignorés, constatés dans le site généré :

- la page Changelog affiche `{{ changelog }}` en clair ;
- la page des cartes affiche les balises `{{ cartes: ... }}` et
  `{{ cartes_pdf: ... }}` en clair, et `assets/cartes/` n'existe pas ;
- la page des prétirés affiche `{{ pretires: ... }}` en clair.

**Le build strict ne signale aucun de ces trois problèmes.** Un
déploiement avec Zensical réussirait donc avec des pages cassées.

D'après la documentation de Zensical, `hooks` fait partie des réglages
« pas encore pris en charge ». Le remplaçant annoncé est une API de
modules Python, sans date. L'export PDF figure dans la feuille de
route, sans statut ni date. Une extension Markdown chargée par son
chemin Python n'est pas documentée : elle fonctionne aujourd'hui parce
que Zensical s'appuie encore sur Python-Markdown, ce qui peut changer
avec son futur moteur Markdown.

## Plan de migration

1. **Fait** : Material 9.8.2 ; l'export PDF passe en CI. Les
   déclencheurs de `checks.yml` ne visent plus `migration-mkdocs`,
   mais toute branche `proj-*` ou `fix-*`. Reste à fusionner la
   branche.
2. **Fait sur cette branche** : les trois hooks sont sortis de MkDocs
   au profit d'un pré-build (voir plus haut). Le site reste identique
   avec MkDocs, et Zensical n'a plus besoin de hooks.
3. **Export PDF** : si Zensical n'a toujours pas d'export PDF au
   printemps 2027, deux options. Appeler WeasyPrint directement sur
   le site généré, ou garder un build MkDocs 1.6 réservé au PDF. La
   seconde ne demande aucune réécriture, mais repose sur des logiciels
   qui ne sont plus maintenus.
4. **Bascule** : remplacer la commande de build dans `make.py` et
   dans la CI par `zensical build --strict`. Ajouter un contrôle qui
   fait échouer le build si une balise `{{` reste dans `site/`, hors
   des blocs `<code>` (le changelog cite des balises dans son texte).
   Comparer le rendu page par page, en essayant `theme.variant:
   classic`, qui garde l'apparence de Material.
5. **Avant le 5 mai 2027** : retirer `mkdocs`, `mkdocs-material` et
   `mkdocs-to-pdf` des dépendances, puis mettre à jour le README et
   `CLAUDE.md`.

## Sources

- Code de MkDocs `2.0.dev6` (archive de la pré-version sur PyPI).
- Journal des versions de Material for MkDocs (9.7.6 à 9.8.2).
- Documentation de Zensical : compatibilité avec MkDocs, guide de
  migration, plugins, extensions Markdown, validation, feuille de
  route (<https://zensical.org/docs/compatibility/mkdocs/>).
