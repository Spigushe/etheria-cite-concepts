// Verso de l'écran paysage : imprime la frise (templates/ecran/fonds/
// frise-paysage.svg) en quatre pages A4 paysage, dans
// templates/ecran/fonds/frise-paysage.pdf, que scripts/ecran.py reprend.
//
// WeasyPrint ne sait pas dessiner cette frise (fusion « multiply »,
// textLength) : Chromium l'imprime en PDF vectoriel, une fois, et le
// PDF est commité. À relancer seulement quand la frise change :
//
//     node scripts/frise_paysage.js
//
// Avec un chemin en argument, le PDF est écrit là plutôt qu'à côté du
// SVG : c'est ce que fait `make.py frise` (et la CI) pour vérifier que
// le PDF commité suit bien le SVG.
//
// Demande Playwright et son Chromium, dans la version qu'épingle la CI
// (`.github/workflows/checks.yml`) : `npm install playwright@1.63.0`
// puis `npx playwright install chromium`.

const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const racine = path.resolve(__dirname, "..");
const fonds = path.join(racine, "templates", "ecran", "fonds");
const polices = path.join(racine, "docs", "assets", "fonts");
const LARGEUR = 1123; // une page A4 paysage, en px CSS
const PAGES = 4;
const sortie = process.argv[2] ? path.resolve(process.argv[2]) : path.join(fonds, "frise-paysage.pdf");

const source = fs.readFileSync(path.join(fonds, "frise-paysage.svg"), "utf8");

// Le grain du papier est un filtre (feTurbulence) : Chromium tramerait
// toute la page pour le dessiner. On le dessine donc à part, en un
// motif de 256 px raccordable (stitchTiles), répété sur la frise et
// appliqué en « multiply » : même rendu, le reste reste vectoriel.
const GRAIN_RE = /<rect width="(\d+)" height="(\d+)" filter="url\(#grain\)" opacity="([\d.]+)"\/>/;
const FILTRE_RE = /<filter id="grain">(.*?)<\/filter>/;
const MOTIF = 256;

async function motifGrain(navigateur) {
  const filtre = source.match(FILTRE_RE)[1].replace("<feTurbulence ", '<feTurbulence stitchTiles="stitch" ');
  const opacite = source.match(GRAIN_RE)[3];
  const page = await navigateur.newPage({ viewport: { width: MOTIF, height: MOTIF } });
  await page.setContent(
    `<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="${MOTIF}" height="${MOTIF}">` +
      `<filter id="g">${filtre}</filter><rect width="${MOTIF}" height="${MOTIF}" fill="#fff"/>` +
      `<rect width="${MOTIF}" height="${MOTIF}" filter="url(#g)" opacity="${opacite}"/></svg></body>`,
  );
  const png = await page.screenshot({ clip: { x: 0, y: 0, width: MOTIF, height: MOTIF } });
  await page.close();
  return png.toString("base64");
}

function sansFiltre(png) {
  if (!GRAIN_RE.test(source) || !FILTRE_RE.test(source)) {
    throw new Error("frise-paysage.svg : grain (filtre #grain) introuvable.");
  }
  return source
    .replace(
      FILTRE_RE,
      `<pattern id="grain" patternUnits="userSpaceOnUse" width="${MOTIF}" height="${MOTIF}">` +
        `<image href="data:image/png;base64,${png}" width="${MOTIF}" height="${MOTIF}"/></pattern>`,
    )
    .replace(
      GRAIN_RE,
      (_, l, h) => `<rect width="${l}" height="${h}" fill="url(#grain)" style="mix-blend-mode: multiply"/>`,
    );
}
const police = (famille, graisse, fichier) =>
  `@font-face{font-family:"${famille}";font-weight:${graisse};` +
  `src:url("file://${path.join(polices, fichier)}")}`;
const document_ = (svg) => {
  const pages = Array.from({ length: PAGES }, (_, i) =>
    svg.replace(
      /width="\d+" height="(\d+)" viewBox="0 0 \d+ \d+"/,
      (_, h) => `width="297mm" height="210mm" viewBox="${i * LARGEUR} 0 ${LARGEUR} ${h}"`,
    ),
  ).join("");
  return `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
${police("Cormorant Garamond", 700, "cormorant-garamond-700-normal.woff2")}
${police("IBM Plex Sans Condensed", 500, "ibm-plex-sans-condensed-500-normal.woff2")}
${police("IBM Plex Sans Condensed", 600, "ibm-plex-sans-condensed-600-normal.woff2")}
@page{size:297mm 210mm;margin:0}body{margin:0}
svg{display:block;break-after:page}svg:last-child{break-after:auto}
</style></head><body>${pages}</body></html>`;
};

(async () => {
  const navigateur = await chromium.launch();
  const svg = sansFiltre(await motifGrain(navigateur));
  const page = await navigateur.newPage();
  await page.setContent(document_(svg), { waitUntil: "load" });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({
    path: sortie,
    width: "297mm",
    height: "210mm",
    printBackground: true,
  });
  await navigateur.close();
})();
