---
# Volet de la face MJ de l'écran du meneur (`scripts/ecran.py`). Il
# résume les pages ci-dessous : le relire quand l'une d'elles change.
# `disposition` : `quartiers` (un bloc par titre `##`, en grille de
# deux sur deux en portrait, sur une ligne en paysage) ou `colonnes`
# (sections `##` réparties par format dans `colonnes:`).
bandeau: "Fin de séance : réputation et journal"
disposition: colonnes
colonnes:
  portrait:
    - ["Points de Destin", "Réputation", "Les traces"]
    - ["Le jugement des Gardiens", "Les cinq dilemmes", "Les cartes à table"]
  paysage:
    - ["Points de Destin", "Réputation"]
    - ["Le jugement des Gardiens", "Les traces"]
    - ["Les cinq dilemmes", "Les cartes à table"]
# cspell:disable
sources:
  - jouer/regles-de-base.md
  - jouer/reputation.md
  - mener/gardiens.md
  - mener/dilemmes.md
  - mener/consequences.md
  - mener/cartes.md
# cspell:enable
---

# Destin, réputation, dilemmes, cartes

## Points de Destin

| Geste | Effet |
| --- | --- |
| Début de séance | Chaque joueur revient à 3 points |
| Invoquer un aspect | 1 point : +2 au jet, ou une relance |
| Invocation gratuite | Même effet, sans dépenser de point |
| Accepter une complication | Gagner 1 point |
| Refuser une complication | Dépenser 1 point |

Agir à contre-courant de sa tendance : propose une complication cohérente, qui rapporte un point si le joueur l'accepte.

## Réputation

Cinq axes, jugés sur les actes : idéaliste / pragmatique · cohérent / inconstant · solidaire / individualiste · révisionniste / conservateur · rationaliste / intuitif. Sept positions par axe : le centre et trois crans de chaque côté.

| Moment | Effet |
| --- | --- |
| Création | Deux axes à un cran du centre, trois au centre |
| Fin de séance | Chaque joueur propose de bouger un axe d'un cran, sur un acte précis. Le MJ valide ou ajuste |
| Troisième cran | La tendance s'écrit comme un aspect ; perdue au retour à deux crans |
| Changement de côté en une séance | Retournement : note une altération dans la cité |

## Les traces

Pour chaque dilemme tranché, note au journal des altérations : le quartier, le choix, une trace visible.

| Portée | Exemples | Revient |
| --- | --- | --- |
| Locale | Un PNJ change d'attitude, un lieu se ferme, un objet se tait | Dès la séance suivante |
| Quartier | Un portail change de condition, une faction gagne ou perd | Dans les trois séances |
| Cité | Un Gardien se tait, un quartier se scelle | Une fois par campagne |

## Le jugement des Gardiens

Deux crans ou plus du côté dont le Gardien se méfie : **le passage se ferme**. Il se rouvre par un acte qui dément la réputation, ou par Surmonter, Ardue (+3), pour convaincre le Gardien.

| Gardien | Se méfie de |
| --- | --- |
| Ariadnos | Personne : il accueille tout |
| Seraphia | Individualiste |
| Orion Obliquus | Intuitif |
| Absyr | Idéaliste |
| Clavéria | Inconstant |
| Équitania | Pragmatique |
| Sophon | Inconstant |

Un Gardien ne s'affronte pas et ne lance jamais les dés.

## Les cinq dilemmes

| Forme | Ce qui la définit |
| --- | --- |
| Tramway moral | Urgent, irréversible, deux pertes qu'on peut nommer à l'avance |
| Contradiction interne | Deux engagements du même personnage, en conflit direct |
| Choix différé | Une ancienne décision revient sous un jour nouveau. À toi de la ressortir du journal |
| Cas collectif | Le groupe tranche ensemble : vote, compromis fragile ou séparation |
| Sphinx moral | Aucune donnée suffisante : s'engager sans preuve (voir volet 4) |

## Les cartes à table

| Famille | Effet |
| --- | --- |
| Événement | Tirée quand une scène s'essouffle ou au changement de lieu. Une complication : qui l'assume gagne un point de Destin |
| Idée | Gardée devant soi : un aspect à invoquer une fois gratuitement, dans un débat ou face à un Gardien. Puis défaussée ou donnée |
| Pacte | Signé : son titre devient un aspect. Le tenir quand il coûte rapporte un point. Le rompre : un cran vers Inconstant, la carte revient au MJ |
| Lieu | Posée : un lieu ouvert, son texte est un aspect de situation. Retournée : lieu fermé ou transformé |
