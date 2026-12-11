"""Vérifie que la frise du verso paysage suit son SVG.

`templates/ecran/fonds/frise-paysage.pdf` est imprimé par Chromium
depuis `frise-paysage.svg` (`scripts/frise_paysage.js`), puis commité :
le build ne le régénère pas. Ce module compare le PDF commité à un PDF
fraîchement régénéré, page par page, après les avoir tramés : deux
impressions Chromium ne sont jamais identiques à l'octet près (dates,
identifiants), mais elles doivent l'être à l'œil.

    uv run python -m scripts.frise <pdf régénéré>

`make.py frise` régénère le PDF puis lance cette comparaison ; la CI
fait de même à chaque vérification. Échoue (code 1) si le nombre de
pages, leur format ou leur rendu diffèrent.
"""

import sys
from pathlib import Path

import pypdfium2 as pdfium

COMMITE = Path(__file__).parent.parent / "templates/ecran/fonds/frise-paysage.pdf"
ECHELLE = 1.0  # 72 dpi : assez pour voir une forme, une couleur, un texte
ECART = 48  # écart d'un canal (sur 255) au-delà duquel un pixel diffère
# Part des pixels qui peuvent différer : 0,01 %, une cinquantaine par
# page. Deux impressions du même SVG donnent 0 ; changer un seul chiffre
# romain sous la frise en fait déjà différer 0,03 %.
TOLERANCE = 0.0001


def _pages(chemin: Path) -> list[tuple[tuple[float, float], bytes]]:
    pdf = pdfium.PdfDocument(chemin)
    pages = []
    for page in pdf:
        image = page.render(scale=ECHELLE).to_pil().convert("RGB")
        pages.append((page.get_size(), image.tobytes()))
    return pages


def comparer(regenere: Path) -> list[str]:
    """Écarts entre le PDF commité et `regenere` (liste vide si conformes)."""
    commite, neuf = _pages(COMMITE), _pages(regenere)
    if len(commite) != len(neuf):
        return [f"{len(commite)} pages commitées, {len(neuf)} régénérées"]
    ecarts = []
    for n, ((taille_a, a), (taille_b, b)) in enumerate(zip(commite, neuf), 1):
        if [round(x) for x in taille_a] != [round(x) for x in taille_b]:
            ecarts.append(f"page {n} : format {taille_a} ≠ {taille_b}")
            continue
        differents = sum(
            1
            for i in range(0, len(a), 3)
            if max(abs(a[i + k] - b[i + k]) for k in range(3)) > ECART
        )
        part = differents / (len(a) // 3)
        if part > TOLERANCE:
            ecarts.append(f"page {n} : {part:.2%} des pixels diffèrent")
    return ecarts


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage : python -m scripts.frise <pdf régénéré>")
    ecarts = comparer(Path(sys.argv[1]))
    if ecarts:
        print(f"{COMMITE.name} ne suit plus frise-paysage.svg :")
        for ecart in ecarts:
            print(f"  - {ecart}")
        print("Relancer `node scripts/frise_paysage.js` et commiter le PDF produit.")
        sys.exit(1)
    print(f"{COMMITE.name} suit frise-paysage.svg.")


if __name__ == "__main__":
    main()
