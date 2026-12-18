---
# Volet de la face MJ de l'écran du meneur (`scripts/ecran.py`). Il
# résume les pages ci-dessous : le relire quand l'une d'elles change.
# `disposition` : `quartiers` (un bloc par titre `##`, en grille de
# deux sur deux en portrait, sur une ligne en paysage) ou `colonnes`
# (sections `##` réparties par format dans `colonnes:`).
bandeau: "Seuls les joueurs lancent"
disposition: colonnes
colonnes:
  portrait:
    - ["Le jet", "Les quatre actions", "Se défendre", "Encaisser"]
    - ["Les oppositions", "En cinq étapes", "Ce que l'attaquant laisse voir", "Coût mineur en défense"]
  paysage:
    - ["Le jet", "Coût mineur en défense"]
    - ["Les quatre actions", "Se défendre", "Encaisser"]
    - ["Les oppositions", "En cinq étapes", "Ce que l'attaquant laisse voir"]
# cspell:disable
sources:
  - jouer/regles-de-base.md
  - jouer/creer-un-aventurier.md
  - mener/oppositions.md
  - annexes/aide-memoire.md
# cspell:enable
---

# Jets, actions, oppositions

## Le jet

**4 dés Fate + une Approche**, contre une difficulté ou la valeur fixe d'un PNJ. On ne lance que si l'issue est incertaine et que l'enjeu compte.

**Seuls les joueurs lancent.** Deux Aventuriers qui s'opposent lancent chacun : le plus haut l'emporte.

| Difficulté | Quand |
| --- | --- |
| Simple +1 | Pour marquer l'écart |
| Courante +2 | Examiner, fouiller, obtenir ce qu'on hésite à donner |
| Ardue +3 | Le jet dont dépend la scène : lire une intention, faire accepter une vérité, convaincre une assemblée |
| Exceptionnelle +4 | Pour marquer l'écart |

| Résultat | Effet |
| --- | --- |
| En dessous | Échec, ou réussite avec un coût sérieux |
| Égalité | Réussite avec un coût mineur |
| +1 ou +2 | Réussite |
| +3 ou plus | Réussite avec style : un petit bonus |

**Un échec ne ferme pas la porte** : l'information arrive quand même, à un prix (promesse, conséquence légère, aspect contre le groupe). Écris ce prix avec la difficulté.

## Les quatre actions

| Action | Effet |
| --- | --- |
| Surmonter | Franchir un obstacle. Convaincre un opposant : difficulté = son Approche |
| Créer un avantage | Poser un aspect sur la scène, avec une invocation gratuite |
| Attaquer | Le PNJ encaisse l'écart entre ton jet et sa défense |
| Défendre | Hors de son tour : ton jet contre la valeur fixe de l'attaquant |

## Se défendre

Annonce la valeur du PNJ et la piste : **Résolution** si le danger est physique, **Conviction** s'il touche ce que le personnage pense ou croit. La description donne l'Approche : Ferme, ne pas reculer · Vif, esquiver · Rigoureux, démonter l'argument · Habile, le retourner · Éclatant, prendre l'assistance à témoin · Retors, feindre de céder.

| Jet de défense | Effet |
| --- | --- |
| En dessous | Encaisse autant de crans que l'écart |
| Égalité | Rien, mais un coût mineur : au choix ou au d6 |
| +1 ou +2 | N'encaisse rien |
| +3 ou plus | Rien, et apprend un aspect ou un indice de sortie, au choix du MJ |

Invoquer un aspect après les dés : +2 ou une relance. Certaines attaques se parent par un acte, sans jet : l'acte suffit.

## Encaisser

Deux pistes : **Résolution** (physique, pratique) et **Conviction** (mentale, philosophique). Une seule case de stress par attaque.

| Case ou conséquence | Crans · s'efface à |
| --- | --- |
| Stress 1 · 2 · 3 | 1, 2 ou 3 crans · fin de la scène |
| Doute passager | 2 crans · fin de la scène suivante |
| Conviction ébranlée | 4 crans · fin de la séance suivante |
| Crise existentielle | 6 crans · fin de l'aventure suivante |

**Hors jeu** : l'attaquant décide de ce qui arrive. **Concéder**, avant le jet : le joueur garde la main sur sa sortie.

## Les oppositions

**Un PNJ ne lance pas les dés** : sa valeur est la difficulté. Il tient en une ligne : un ou deux aspects, avec les mots de la fiche, et ce qu'il fait en jeu.

| Profil | Chiffres |
| --- | --- |
| Figure | Aucun. Pose une question, donne un avis ou le refuse. Les Gardiens en sont |
| Opposant | Une Approche à +2 (groupe, interlocuteur ordinaire) ou +3 (opposition principale de la séance, avec une seconde à +2) |
| Menace | Attaque +2 et défense +2 (+3 si elle doit être difficile), deux ou trois cases, une sortie sans combat |
| Fragile | Aucune opposition. Deux cases de Conviction |

**Opposant** : il est sincère. Ferme pour qui ne cède pas, Rigoureux pour un texte ou un calcul, Éclatant pour qui tient une assemblée.

**Menace** : elle vise une piste, la Conviction le plus souvent. Sa sortie compte plus que ses chiffres : elle est écrite dans sa fiche, les joueurs doivent pouvoir la trouver. Le conflit se joue par échanges ; rappelle qu'on peut concéder.

**Fragile** : décide à l'avance ce que le groupe devra porter s'il est mis hors jeu par une parole maladroite.

## En cinq étapes

1. Qui veut quoi : celui qui veut autre chose que le groupe est l'opposant. 2. Une ou deux figures, une menace pour la scène où le rythme monte. 3. Un ou deux aspects par PNJ. 4. Le profil et les chiffres. 5. La sortie de la menace et le prix de chaque échec.

## Ce que l'attaquant laisse voir

Défense à +3 ou plus : un aspect, ou un indice de sortie. Un opposant n'a pas de sortie : révèle un aspect.

| Révéler | Exemple |
| --- | --- |
| Aspect | Archivistes : _Le quartier a besoin d'y croire_ |
| Sortie | L'Huissier réclame sa clause par son numéro, comme s'il attendait le texte qui l'abroge |
| Sortie | L'Aiguilleur Figé fixe la manette, comme s'il attendait qu'on tranche à sa place |
| Sortie | La Sentinelle Rigide répète sa procédure sans nommer la vertu qu'elle teste |

## Coût mineur en défense

| d6 | Le défenseur, à égalité |
| --- | --- |
| 1 | Recule : l'adversaire prend sa place, le passage ou la parole |
| 2 | Concède un point : une précision ou un aveu |
| 3 | On l'a vu : un PNJ présent change un peu d'attitude |
| 4 | Lâche quelque chose : objet, note ou preuve change de main |
| 5 | Doute : un aspect passager sur lui, que le MJ invoque une fois |
| 6 | Un allié paie à sa place : il recule ou se tait |
