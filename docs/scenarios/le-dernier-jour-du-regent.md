---
# Kit prêt à jouer, généré au pré-build : champs décrits dans scripts/kits.py.
kit:
  titre: Le Dernier Jour du Régent
  sous_titre: Scénario d'initiation
  quartier: concorde-du-pacte
  pretires: le-huitieme-fragment
  cartes:
    - evenement: Le Serment Devant Témoin
    - evenement: La Clause Parfaite de Halden
    - evenement: La Voix Sans Pacte
    - pacte: Le Serment de l'Arche
    - lieu: Le Parvis des Solitaires
    - lieu: La Grande Halle de la Convention
    - idee: La Règle Renégociable
  scenes:
    - titre: "Ouverture"
      duree: 15
    - titre: "Scène 1 : la Grande Halle de la Convention"
      duree: 25
    - titre: "Scène 2 : deux Cercles qu'on écoute"
      duree: 35
    - titre: "Scène 3 : la Voix Sans Pacte"
      duree: 30
    - titre: "Scène 4 : le Cercle des Greniers"
      duree: 25
    - titre: "Scène 5 : le vote à la Halle"
      duree: 30
    - titre: "Sortie : l'arche de Seraphia"
      duree: 15
    - titre: "Clôture"
      duree: 10
---
# Le Dernier Jour du Régent, scénario d'initiation

Ce scénario fait découvrir Éthéria et son moteur FATE en une séance,
à la Concorde du Pacte. Il développe
[Le Pacte d'Unité](../campagne/concorde-du-pacte.md#le-pacte-dunite),
première trame du quartier, en scènes jouables avec oppositions
chiffrées et prétirés.

Il se joue seul, ou à la suite du
[Huitième Fragment](le-huitieme-fragment.md) : les deux scénarios
n'enseignent pas les mêmes règles. Le premier insistait sur les
Failles, celui-ci fait jouer les Serments et montre un conflit.

## Avant de jouer

| Élément | Choix retenu |
| --- | --- |
| Joueurs | 3 à 5, idéalement 4, débutants en FATE et dans l'univers |
| Durée | 2 à 3 heures, version courte indiquée en fin de scène 3 |
| Quartier | La Concorde du Pacte |
| Type de dilemme | Cas collectif (égalité des signataires contre adhésion de tous), sous contrainte de temps |
| Thèmes sensibles | Disette évoquée, promesse faite sous pression, pression du groupe sur une minorité |

> [!MJ] Un scénario pas encore testé
> Le minutage des scènes, les difficultés et les profils des PNJ
> sont indicatifs : ils n'ont pas été testés en partie. Ajuste-les à
> ta table.

Tout ce qui s'imprime est réuni dans le
[kit prêt à jouer](https://spigushe.github.io/etheria-cite-concepts/assets/scenarios/etheria-kit-le-dernier-jour-du-regent.pdf),
un PDF A4 à télécharger et imprimer : livret du meneur, page pour
les joueurs, fiches des prétirés, cartes citées et cartes de
sécurité.

À préparer :

- 4 dés Fate (dés Fudge) par joueur, ou un seul jeu qui tourne.
- 3 jetons de points de Destin par joueur, plus une réserve pour le MJ.
- Les [prétirés](../jouer/pretires.md), un par joueur : ce sont les
  mêmes que pour Le Huitième Fragment, leurs fiches imprimables sont
  listées ci-dessous. À quatre joueurs, retire Tibère ; à trois,
  retire aussi Sidoine. Hespérie, Odon et Brune portent les Serments
  qui frottent le plus contre ce quartier. Le
  [second jeu](../jouer/pretires.md#second-jeu) convient aussi :
  le compel de l'entrée va alors à Mahaut, qui a juré de ne plus
  laisser un chiffre décider seul, et jure ici de suivre un vote.
- Les cartes du [deck Concorde](../annexes/cartes.md) citées
  dans les scènes : événements « Le Serment Devant Témoin », « La
  Clause Parfaite de Halden » et « La Voix Sans Pacte », pacte « Le
  Serment de l'Arche », lieux « Le Parvis des Solitaires » et « La
  Grande Halle de la Convention », idée « La Règle Renégociable ».
- Un objet ou un geste convenu pour la Carte-X : elle s'imprime avec
  les autres
  [cartes de sécurité](https://spigushe.github.io/etheria-cite-concepts/assets/fiches/cartes-securite.pdf)
  (planches A4 recto verso à découper).
- De quoi marquer l'heure à la vue de tous : une bougie, un dé qu'on
  tourne, six jetons qu'on retire un par un. Le mandat du Régent
  s'achève au crépuscule, et la table doit le sentir.

{{ fiches_pdf: le-huitieme-fragment }}

Les [règles de base](../jouer/regles-de-base.md) se lisent aux
joueurs en cinq minutes. La réputation philosophique ne sert qu'à
deux moments : devant Seraphia à l'entrée, et en clôture.

## Synopsis pour le MJ

Le Pacte Fédérateur ne sera signé ce soir que si les Aventuriers
acceptent qu'une voix pèse plus que les autres, ou s'ils trouvent
mieux avant le crépuscule.

Le représentant tiré au sort cette saison, que les Liants surnomment
l'Érudit-Régent, veut faire adopter avant la fin de son mandat un
pacte qui lierait entre eux les Cercles de Délibération restés
autonomes. Son mandat s'achève ce soir. Trois Cercles refusent
encore de signer, et la Halle confie l'arbitrage à des regards
extérieurs : les Aventuriers.

Deux Cercles ont des demandes modestes, qui se règlent en les
écoutant : les Gens du Gué veulent continuer à juger eux-mêmes leurs
querelles, les Mains Jointes ne prêtent jamais serment à voix haute.
Le troisième, le Cercle des Greniers, tient les réserves de grain
dont dépend l'entraide promise par le pacte. Il exige une voix de
refus sur toute décision qui toucherait aux réserves, ce qui rompt
l'égalité entre signataires.

Les Greniers ne sont pas cupides. Un vieil accord de partage à parts
égales, voté de bonne foi, a vidé leurs réserves une mauvaise année.
Ce contrat n'a jamais été annulé, et il rôde encore dans le quartier
sous la forme d'une Voix Sans Pacte que le groupe croisera.

Le dilemme : accorder l'exception vide de son sens un pacte fondé sur
l'égalité, la refuser fait partir le Cercle sans lequel le pacte ne
nourrit personne. Une troisième voie existe (une exception qui porte
sa propre date de révision), elle a aussi un prix.

Pour entrer dans la Concorde, chaque Aventurier aura juré de
respecter ce qui s'y décide de façon transparente. Au moment du
verdict, ce serment se retourne contre celui que le groupe met en
minorité. C'est la scène qui fait jouer les Serments des fiches.

Ce que la séance doit apprendre aux joueurs, dans l'ordre : un
Serment est un aspect qui engage, un aspect se crée puis s'invoque,
un conflit se mène à coups d'arguments et peut se concéder, un choix
laisse une trace dans la cité.

> [!MJ] Si le groupe arrive du Labyrinthe
> Joue en ouverture l'une des scènes de
> [transition](../campagne/transitions-entre-quartiers.md#labyrinthe-des-identites-concorde-du-pacte),
> par exemple « La Clause d'Identité », au pied de l'arche. Reprends
> aussi la trace notée au journal des altérations : un Liant en a
> entendu parler, et s'en sert pour jauger la parole des Aventuriers.

## Ouverture (15 minutes)

**Sécurité de table.** Annonce les thèmes (disette évoquée, promesse
sous pression, minorité qu'on presse de se rallier), présente la
Carte-X et les quatre signaux de
la [sécurité de table](../jouer/securite-de-table.md) : passer sur les
détails, ralentir, parler hors personnage, demander un silence.
Demande si un sujet doit être évité.

**Les personnages.** Distribue les prétirés. Chaque joueur lit à voix
haute son Concept central et son Serment, puis répond à une
question : quelle question a fait entrer ton personnage à Éthéria ?
La réponse devient son Aspect libre.

**L'entrée.** Les Aventuriers attendent sur le Parvis des Solitaires,
parmi ceux qui ont refusé de jurer et sont restés là, certains depuis
longtemps. Devant eux, une arche de serment. Au-delà, des rues
droites, des frontons gravés de maximes, des voix mesurées.

Seraphia se tient sous l'arche, ailes repliées. Elle ne demande pas
qui ils sont. Elle énonce la règle, la même pour tous : *tant que tu
marches dans la Concorde, tu tiens pour tienne toute décision prise
au grand jour, même contre ton avis.* L'arche ne s'ouvre que si
chacun le promet à voix haute, les autres pour témoins (carte « Le
Serment Devant Témoin »).

Pas de jet. Chaque joueur dit sa formule avec ses mots. Donne au
groupe la carte pacte « Le Serment de l'Arche » et pose-la au centre
de la table : c'est un aspect de la séance, *Juré sous l'arche*, que
tu pourras faire jouer contre eux.

**Premier compel, commenté à voix haute.** Cette promesse heurte au
moins un Serment de fiche. Choisis-en un seul, le plus net à ta
table :

- Hespérie, *Ne jamais signer ce que je n'ai pas vérifié* : elle
  jure ici sans avoir lu une ligne des lois du quartier.
- Sidoine, *Ne jamais décider à la place de quelqu'un d'autre* : il
  promet d'endosser des décisions prises pour d'autres.
- Brune, qui doit rapporter aux Sentinelles toute trace d'un accord
  oublié : elle vient d'en contracter un nouveau, devant un Gardien.

Propose au joueur un point de Destin : son personnage jure quand
même, et Seraphia note à voix haute qu'il a deux paroles à tenir
aujourd'hui. S'il refuse, il paie un point et trouve une formule qui
ménage son Serment, que Seraphia accepte sans commentaire. Dans les
deux cas l'arche s'ouvre. Explique la règle en une phrase : une
complication acceptée rapporte, refusée elle coûte.

> [!MJ] Le jugement de Seraphia
> Seraphia se méfie des Individualistes
> (voir [Le jugement des Gardiens](../mener/gardiens.md)).
> Aucun prétiré neuf n'est à deux crans de ce côté : Sidoine, à un
> cran, passe sous un regard appuyé. Si un personnage arrive à deux
> crans après une séance précédente, l'arche reste close pour lui
> tant qu'un autre Aventurier ne se porte pas garant à voix haute. Ce
> garant devient alors un aspect, *Garant de la parole d'un autre*.

Un greffier de la Grande Halle les attend de l'autre côté, essoufflé.
La Halle a demandé des arbitres extérieurs, et le jour est déjà
entamé.

## Scène 1 : la Grande Halle de la Convention (25 minutes)

But : poser l'enjeu et l'échéance, apprendre à créer un avantage.

Les murs sont tapissés de parchemins scellés. Au sol, la mosaïque
bouge lentement : chaque Cercle signataire y possède une tesselle,
toutes de la même taille. Trois emplacements sont vides.

L'Érudit-Régent reçoit le groupe debout. Il n'a pas voulu cette
charge, le sort la lui a donnée, et il la rend ce soir : au
crépuscule, un nouveau tirage désigne son successeur, et rien ne dit
que celui-là reprendra un texte qu'il n'a pas porté. Trois saisons de
négociation tiennent dans la journée qui reste. Allume la bougie, ou
pose tes six jetons.

À ses côtés, le Porte-Parole Silencieux relaie les positions des
Cercles déjà signataires, sans jamais donner la sienne. Civira et
Magister Halden sont dans la salle, chacun à un bout.

Sans jet, les joueurs apprennent : le Pacte Fédérateur promet aux
Cercles l'entraide dans les mauvaises années, en échange de décisions
communes. Son premier article tient en une ligne : chaque Cercle
signataire pèse une voix, ni plus ni moins. Trois Cercles n'ont pas
signé : les Gens du Gué, les Mains Jointes, les Greniers.

**Premier jet, commenté à voix haute.** Lire le projet de pacte de
près est une action Créer un avantage, difficulté Courante (+2), en
Rigoureux le plus souvent.

- Réussite : le joueur pose l'aspect *Un texte écrit pour être signé
  vite* avec une invocation gratuite. Tout repose sur le premier
  article. Le reste est rédigé large, on peut y loger des
  aménagements sans rien trahir.
- Réussite avec style : deux invocations gratuites, et un détail en
  plus. La promesse d'entraide ne dit nulle part d'où viendra le
  grain. Un seul Cercle en a.
- Échec : l'aspect est posé quand même, mais le Régent a vu le groupe
  peser chaque mot pendant que le jour baissait. Il bénéficie d'une
  invocation gratuite de *Le temps presse* à la scène 5.

Le Régent envoie le groupe chez les trois Cercles. Il conseille de
finir par les Greniers, sans dire pourquoi.

## Scène 2 : deux Cercles qu'on écoute (35 minutes)

But : négocier, voir qu'un aménagement n'est pas un privilège. Les
deux visites se jouent dans l'ordre que choisit le groupe. Retire un
jeton de temps après chacune.

**Les Gens du Gué.** Ils jugent leurs querelles les pieds dans l'eau,
au gué, tout le Cercle présent, et le plaignant comme l'accusé
repartent mouillés. Ils craignent qu'un pacte commun leur envoie des
juges à pied sec. Comprendre ce qu'ils accepteraient est une action
Surmonter de difficulté Courante (+2) : Habile pour reformuler leur
crainte mieux qu'eux, Ferme pour rester dans l'eau jusqu'au bout
d'une audience, Éclatant pour plaider leur cause devant eux comme on
le ferait à la Halle.

- Réussite : ils signeront si leurs querelles internes restent
  jugées au gué. Le pacte, rédigé large, le permet.
- Échec : ils signeront aussi, mais exigent qu'un Aventurier revienne
  se faire juger au gué pour la première querelle qui l'opposera à un
  Liant. C'est une promesse, note-la.

**Les Mains Jointes.** Ce Cercle ne prête jamais serment à voix
haute : une parole, disent-ils par gestes, s'envole avec le souffle.
Ils scellent leurs accords paume contre paume, devant témoin. Or la
Halle n'enregistre que les formules prononcées. Toute la visite se
joue avec très peu de mots : invite les joueurs à mimer.

Sans jet si le groupe propose de servir lui-même de témoin : c'est
exactement ce que le quartier sait faire. Sinon, Créer un avantage en
Vif ou en Habile, difficulté Courante (+2), pour poser l'aspect
*Parole donnée sans un mot*, utile à la scène 5.

Les deux Cercles posent la même condition avant de partir vers la
Halle : que l'entraide promise soit réelle. Ils ne signeront pas un
pacte sans grain. Tout ramène aux Greniers.

**La Clause Parfaite de Halden (carte événement).** Sur le chemin du
retour, Magister Halden barre la route au groupe, sa dernière version
sous le bras : une clause si complète qu'elle prévoit tous les cas,
et si longue que personne n'en a lu la fin. Elle interdit, entre
autres, toute exception pour quiconque, à jamais. Il exige un avis,
séance tenante, devant les badauds.

Propose un compel sur une Faille : Odon cède et approuve pour que ça
s'arrête, Hespérie démonte le texte ligne à ligne sans voir qu'elle
humilie un vieil homme, Tibère enjolive et promet une lecture
publique. Le joueur gagne un point de Destin, un jeton de temps de
plus est retiré, et Halden s'en souviendra à la scène 5, en allié
encombrant ou en adversaire blessé. S'il refuse et paie un point, le
groupe s'esquive poliment.

## Scène 3 : la Voix Sans Pacte (30 minutes)

But : un premier conflit, et la raison des Greniers.

Le chemin des Greniers passe par une ruelle de pierre claire où les
maximes des frontons sont à demi effacées. Un lambeau de parchemin y
flotte à hauteur de visage. Il parle, avec plusieurs voix à la fois,
toutes calmes : *à parts égales, quelle que soit la récolte.* Il
réclame aux arbitres l'exécution de ses termes, aujourd'hui, puisque
ce sont eux qui décident.

C'est un vieil accord de partage, jamais annulé. Il ne frappe pas :
il fait entendre à celui qu'il somme les voix de ceux qui l'ont
signé, et ce qu'il leur en a coûté de tenir parole.

**Un conflit, commenté à voix haute.** Explique les quatre actions,
puis joue par échanges : chaque Aventurier agit, puis la Voix.

- La Voix attaque la Conviction d'un Aventurier par échange, à +2.
  On se défend en Ferme le plus souvent, en Rigoureux si l'on
  s'accroche au texte. L'écart se coche en stress, ou s'absorbe par
  la conséquence légère *Doute passager*.
- Attaquer la Voix, c'est prouver que ses termes n'ont plus de sens :
  Rigoureux, Habile ou Éclatant contre sa défense de +2. Elle a trois
  cases de stress et aucune conséquence.
- Créer un avantage en examinant le lambeau, difficulté Courante
  (+2) : aspects possibles *Aucun signataire encore en vie*, ou *Le
  sceau des Greniers, en bas à gauche*.
- Lui opposer un nouvel accord l'apaise d'un coup : Surmonter,
  difficulté Ardue (+3). Mais ce qu'on lui promet devient un aspect
  du groupe, par exemple *Promis à la Voix : plus jamais à parts
  aveugles*, que tu pourras faire jouer à la scène 5.

**La concession.** Dès qu'un joueur coche sa deuxième case, rappelle
qu'on peut concéder avant un jet : le personnage se retire en gardant
la main sur sa sortie, et gagne un point de Destin, comme le prévoit
Fate Accelerated. Ici, concéder signifie accepter de porter la
réclamation jusqu'à la Halle. Le personnage reçoit l'aspect *La Voix
parle par ma bouche* jusqu'à la fin de la séance, avec une
invocation gratuite pour toi.

Quand la Voix se tait, le lambeau tombe. On y lit la date, les
sceaux de plusieurs Cercles dont celui des Greniers, et la clause
entière : les réserves s'ouvrent à parts égales sur simple vote,
quelle que soit la récolte. En marge, d'une autre main : *appliqué
une fois de trop.*

Retire un jeton de temps.

**Version 2 heures.** Supprime la visite aux Mains Jointes et le
conflit. Le lambeau est simplement trouvé cloué à la porte des
Greniers, muet, et Halden n'apparaît qu'à la scène 5.

## Scène 4 : le Cercle des Greniers (25 minutes)

But : la bascule. L'exigence injuste a une raison juste.

Les greniers sont de hautes halles de bois, fraîches, à moitié
vides. Sur un pilier, des encoches marquent le niveau du grain année
après année. L'une d'elles est au ras du sol.

Garance Aubier, doyenne du Cercle, reçoit le groupe sans hostilité et
sans détour. Les Greniers signeront, et ouvriront les réserves aux
Cercles en difficulté, à une condition : une voix de refus sur toute
décision commune qui toucherait au grain. Une seule voix, la leur,
capable d'arrêter toutes les autres.

Elle montre l'encoche du bas. Cette année-là, l'assemblée a voté le
partage à parts égales, de bonne foi, comme le voulait l'accord. Les
Greniers ont obéi. Il n'est rien resté pour la saison suivante, et ce
sont eux qu'on est venu accuser. Elle ne demande pas plus de pain que
les autres : elle demande de ne plus jamais obéir à un vote qui
affame.

Aucun jet pour comprendre. Si Civira est interrogée plus tard, elle
dira reconnaître là le genre d'accord qui l'a fait fonder le Pacte
Vivant, sans excuser pour autant la voix de refus.

Le seul jet possible est d'obtenir de Garance qu'elle borne sa
demande : Surmonter, difficulté Ardue (+3), en Habile ou en Ferme
selon la manière. C'est le moment d'invoquer *Un texte écrit pour
être signé vite* ou un aspect tiré du lambeau.

- Réussite : elle accepte d'entendre une autre garantie que la voix
  de refus, si on lui en présente une avant le soir. La troisième
  voie de la scène 5 est ouverte.
- Échec : elle maintient sa demande telle quelle, et annonce que son
  Cercle quittera la Halle au crépuscule, signé ou non. La troisième
  voie reste possible, mais il faudra la lui faire accepter devant
  tout le monde.

Retire un jeton de temps. Il doit en rester au moins un.

## Scène 5 : le vote à la Halle (30 minutes)

But : le dilemme. La Halle est pleine, la lumière baisse sur la
mosaïque. Le Régent attend le texte des arbitres pour le soumettre à
la signature. Le Porte-Parole Silencieux relaiera, rien de plus.

Expose les enjeux une fois, clairement, puis tais-toi. Relance par
une seule question : qu'est-ce qui importe ici ?

| Choix | Ce qui se passe ce soir | Trace dans la cité |
| --- | --- | --- |
| Accorder la voix de refus | Le pacte est signé par tous avant la nuit, le Régent rend sa charge sous les acclamations | Sur la mosaïque, une tesselle est plus grande que les autres. Les Gens du Gué demandent déjà ce que vaut la leur |
| Refuser l'exception | Les Greniers quittent la Halle. Le pacte est signé sans eux, ou ne l'est pas : les deux petits Cercles hésitent | Un emplacement reste vide au sol, et personne n'ose marcher dessus. Les greniers ferment leurs portes aux autres Cercles pour un temps |
| Dater l'exception | Les Greniers obtiennent leur voix de refus, mais la clause porte sa date de révision. Civira signe en témoin | Les Sentinelles du Pacte Originel dénoncent un pacte qui prévoit sa propre fin. L'encre de la clause ne sèche pas tout à fait |

La carte idée « La Règle Renégociable » peut être donnée au joueur
qui formule la troisième voie. Halden, lui, plaide pour le refus pur
et simple, clause parfaite à l'appui, avec la chaleur ou l'aigreur
que lui a laissées la scène 2.

**Si le groupe est divisé.** C'est un cas collectif : laisse-le
débattre, puis demande un vote à voix haute. Retire alors les jetons
restants. Rappelle ensuite la carte au centre de la table : *Juré
sous l'arche*. Chacun a promis de tenir pour sienne une décision
prise au grand jour.

Propose un compel à chaque personnage mis en minorité. S'il se range
au verdict contre son avis, il gagne un point de Destin. S'il refuse
de s'y associer, il paie un point, et rompt devant témoins le serment
qui lui a ouvert le quartier : c'est une issue légitime, et Seraphia
s'en souviendra à la sortie.

**Si le groupe veut convaincre la Halle ou les Greniers.** Surmonter,
difficulté Ardue (+3), contre *Sans les Greniers, pas de pain*. Le
Régent dépense son invocation gratuite de *Le temps presse* s'il en a
gagné une à la scène 1, et tu peux invoquer ce que le groupe a promis
à la Voix. Un échec ne bloque pas le choix du groupe : il en alourdit
le prix (un Cercle signe à contrecœur, ou une Foule Sans Représentant
se forme sur le parvis de la Halle, impossible à raisonner ce soir).

Le crépuscule tombe. Un greffier tire un nom au sort. Le Régent
redevient un Liant parmi d'autres, et ne dit pas ce qu'il pense du
résultat.

## Sortie : l'arche de Seraphia (15 minutes)

On quitte la Concorde par où l'on est entré. Seraphia attend sous
l'arche, ailes ouvertes cette fois, et pèse devant chacun ce qu'il
avait l'intention de tenir contre ce qu'il a tenu. Elle ne se laisse
pas attendrir. Elle pose une question, à chacun : quelle parole
as-tu tenue aujourd'hui, et laquelle as-tu seulement prononcée ?

Pas de jet. Chaque joueur répond en s'appuyant sur son Serment, sur
la formule de l'arche et sur ce qu'il vient de faire. Une réponse
sincère lui rapporte un point de Destin, pour montrer qu'un Serment
joué est une ressource. Une réponse évasive laisse la balance de
Seraphia immobile : elle repose la question, autrement.

Celui qui a rompu le serment de l'arche passe quand même. Seraphia
lui dit seulement qu'elle le reconnaîtra.

Propose enfin à chaque joueur, s'il le souhaite, de réécrire son
Serment après ce qu'il vient de vivre : c'est
l'[évolution](../jouer/evolution.md) de fin
d'aventure, jouée dans la fiction.

## Clôture (10 minutes)

**Réputation philosophique.** Chaque joueur propose un déplacement
d'un cran sur l'axe de son choix, justifié par un acte précis de la
séance (voir l'[échelle de réputation](../jouer/reputation.md)).
Tu valides ou tu ajustes. Repères pour ce scénario :

- Accorder la voix de refus pour que le pacte existe : vers
  Pragmatique.
- Refuser toute exception : vers Idéaliste ou Conservateur.
- Proposer l'exception datée : vers Révisionniste.
- Se ranger au verdict contre son avis : vers Solidaire ou Cohérent.
- Rompre le serment de l'arche : vers Individualiste, et parfois vers
  Inconstant. À deux crans du côté Individualiste, Seraphia fermera
  l'arche la prochaine fois.

**Journal des altérations.** Note la trace laissée dans la cité
(colonne de droite du tableau de la scène 5), ainsi que toute
promesse faite en chemin : aux Gens du Gué, à Halden, à la Voix. Si
une campagne suit, elles doivent réapparaître. Une promesse faite à
une Voix Sans Pacte et non tenue en fait naître une seconde.

**Tour de table.** Hors personnage : comment chacun sort de la
séance, et ce qu'il aurait voulu faire autrement. Si un joueur a été
mis en minorité puis pressé de se ranger, vérifie que la pression est
restée celle des personnages.

## PNJ et oppositions

| PNJ | Aspects | En jeu |
| --- | --- | --- |
| Seraphia, Gardienne | *Pèse l'intention contre la parole tenue* ; *Les belles promesses ne l'attendrissent pas* | Ne lance pas les dés. N'approuve ni ne blâme, mais se souvient |
| L'Érudit-Régent | *Tiré au sort, pas choisi* ; *Tout doit être signé avant le soir* | Ferme +2, Éclatant +2. Ne tranche pas à la place des arbitres. Sincère : il craint que trois saisons de parole soient perdues |
| Le Porte-Parole Silencieux | *Ne parle jamais en son nom* | Ne lance pas les dés. Répond à toute question personnelle par le dernier vote de son Cercle |
| Les Gens du Gué | *On juge les pieds dans l'eau* | Ferme +2. Opposition de la scène 2 |
| Les Mains Jointes | *Une parole s'envole avec le souffle* | Aucune opposition. Ne parlent pas, ne mentent pas |
| Magister Halden | *Une clause qui prévoit tout* ; *Pas pressé de finir* | Rigoureux +3. Ne s'oppose que par la longueur |
| La Voix Sans Pacte | *Jamais annulé, donc toujours dû* ; *Parle avec les voix de ses signataires* | Attaque la Conviction à +2, se défend à +2. Trois cases de stress. S'apaise aussi devant un nouvel accord |
| Garance Aubier, doyenne des Greniers | *Sans les Greniers, pas de pain* ; *Plus jamais obéir à un vote qui affame* | Ferme +3, Rigoureux +2. Opposition des scènes 4 et 5. Sincère : elle protège une réserve, pas un rang |
| Civira | *Chaque loi devrait porter sa date de révision* | Ne lance pas les dés. Ne souffle la troisième voie que si on lui demande son avis |

> [!MJ] Ce que ce scénario ajoute à la trame
> La Grande Halle et sa mosaïque, le Parvis des Solitaires, les arches
> de serment, Seraphia, Civira, Halden, le Porte-Parole Silencieux et
> les Voix Sans Pacte viennent du quartier ; l'Érudit-Régent, les
> trois refus et les trois dénouements viennent de la trame d'origine.
> Sont propres à cette page : le nom et les usages des trois Cercles
> (Gens du Gué, Mains Jointes, Greniers), Garance Aubier, la forme
> précise de l'exception (une voix de refus sur les réserves) et le
> premier article du pacte, l'échéance au crépuscule, le vieil accord
> de partage et sa disette, les tesselles de la mosaïque, la formule
> de l'arche, la pesée de sortie devant Seraphia et les profils
> chiffrés.
