# Études courtes en football féminin

Une question, des données ouvertes, une réponse chiffrée avec son intervalle de confiance, des limites, et le résultat publié même s'il est nul.

Données : **StatsBomb Open Data** (https://github.com/statsbomb/open-data), sous les conditions de la licence StatsBomb ; étude 7 : **Wikipédia en anglais** (CC BY-SA 4.0).

```bash
pip install pandas numpy pytest
python scripts/etude2_cpa.py           # télécharge les événements (cache dans donnees/) et calcule
python scripts/etude2_differences.py   # écarts entre groupes, IC 95 %
python scripts/etude3_penalties.py     # étude 3 (lit les tirs extraits par l'étude 2)
python scripts/etude3b_barre_a_battre.py  # étude 3 : la barre à battre pour prédire un penalty
python scripts/etude1_fiabilite.py     # étude 1 (télécharge les événements complets, ~5 min)
python scripts/etude4_quart_superieur.py  # étude 4 (lit les données joueuses-matchs de l'étude 1)
python scripts/etude5_phases_ligaf.py  # étude 5 (télécharge les 240 matchs de Liga F 2023/24)
python scripts/etude6_ligues.py        # étude 6 (cinq championnats, ~2,3 Go la première fois)
python scripts/etude7_recuperer.py     # étude 7 : pages Wikipédia de la Women's Super League
python scripts/etude7_grand_stade.py   # étude 7 : tribunes et terrain
python -m pytest -q tests
```

---

## Étude 2 — Quelle part des occasions vient des phases arrêtées ?

**Question.** Quelle part du xG hors penalty naît des corners, coups francs et touches dans les compétitions féminines, et est-ce plus ou moins qu'en football masculin ?

**Données.** Toutes les compétitions féminines de StatsBomb Open Data : FA WSL 2018/19, 2019/20, 2020/21 et 2023/24 ; Frauen-Bundesliga, Liga F et Serie A Women 2023/24 ; NWSL 2018 et 2023 ; Euros 2022 et 2025 ; Coupes du monde 2019 et 2023. Au total, 1 310 matchs et 33 924 tirs. Comparaison masculine : Premier League, Liga, Serie A et Ligue 1 2015/16, plus la Bundesliga 2015/16 (34 matchs seulement dans les données ouvertes), soit 1 551 matchs et 38 318 tirs.

**Définitions, posées avant de regarder les résultats.**
- Exclus : penalties et séances de tirs au but.
- Un tir vient d'une phase arrêtée si sa possession a commencé par un corner, un coup franc ou une touche (`play_pattern`).
- **Définition retenue, « moitié adverse »** : la remise en jeu qui ouvre la possession est jouée dans la moitié adverse (x ≥ 60 sur 120). C'est ce qu'un staff appelle une phase arrêtée offensive.
- Variantes, pour mesurer la sensibilité à la définition : définition large (toute remise en jeu, partout), sans les touches, et fenêtre stricte (le tir est l'une des 3 premières actions avec ballon de la possession).
- Intervalles de confiance à 95 % : bootstrap sur les matchs (1 000 tirages par compétition, 2 000 pour les écarts), parce que les tirs d'un même match ne sont pas indépendants.

![Part du xG issue des phases arrêtées](visuels/etude2_phases_arretees.png)

**Résultats.**

| Définition | Femmes | Hommes | Écart femmes − hommes (IC 95 %) |
|---|---|---|---|
| **Moitié adverse** | **39,8 %** | **39,8 %** | **0,0 point [−1,3 ; +1,3]** |
| Fenêtre stricte (3 actions) | 17,3 % | 17,8 % | −0,6 [−1,5 ; +0,3] |
| Sans les touches | 31,1 % | 34,5 % | −3,4 [−4,7 ; −2,1] |
| Large | 50,0 % | 51,5 % | −1,5 [−2,9 ; −0,1] |

1. **Pas de différence entre femmes et hommes** avec la définition retenue : 39,8 % de part et d'autre, écart de 0,0 point [−1,3 ; +1,3].
2. **La définition pèse bien plus que le genre** : de 17 % à 50 % selon la définition, alors que l'écart entre femmes et hommes ne dépasse jamais 3,4 points. Tout chiffre de « part des phases arrêtées » doit donc donner sa définition.
3. **Les tournois féminins dépendent davantage des phases arrêtées que les championnats** : +4,2 points [+1,6 ; +7,0] avec la définition retenue (43,4 % contre 39,2 %), et le même sens avec les autres définitions. Coupe du monde 2023 : 46,9 % [42,1 ; 51,8].
4. **La répartition diffère un peu.** Chez les femmes, il y a un peu plus de corners (17,1 % du xG contre 15,7 %) et de touches (13,6 % contre 11,9 %), et moins de coups francs (9,0 % contre 12,2 %). Les coups francs directs pèsent 12,5 % du xG des coups francs, contre 16,7 % chez les hommes.

![La part des phases arrêtées selon la définition, femmes et hommes](visuels/etude2_definitions.png)

**Par compétition (moitié adverse).**

| Compétition | Matchs | Tirs | Part du xG (IC 95 %) | Fenêtre stricte | Large | Part des buts |
|---|---|---|---|---|---|---|
| FA WSL 2018/19 | 107 | 2 792 | 43,5 % [40,1 ; 46,9] | 19,0 % | 53,7 % | 38,0 % |
| FA WSL 2019/20 | 87 | 2 201 | 39,6 % [36,0 ; 43,2] | 15,6 % | 50,4 % | 36,7 % |
| FA WSL 2020/21 | 131 | 3 212 | 38,3 % [35,4 ; 41,5] | 16,4 % | 48,0 % | 40,1 % |
| FA WSL 2023/24 | 132 | 3 506 | 37,9 % [34,8 ; 40,9] | 16,2 % | 48,1 % | 37,6 % |
| Frauen-Bundesliga 2023/24 | 132 | 3 266 | 40,0 % [37,0 ; 43,2] | 19,3 % | 51,5 % | 42,1 % |
| Liga F 2023/24 | 240 | 6 114 | 38,5 % [36,2 ; 40,7] | 15,4 % | 49,2 % | 37,1 % |
| Serie A Women 2023/24 | 130 | 3 687 | 39,5 % [36,4 ; 42,4] | 19,1 % | 49,7 % | 36,9 % |
| NWSL 2018 | 36 | 1 034 | 36,4 % [31,7 ; 41,4] | 16,5 % | 44,5 % | 35,1 % |
| NWSL 2023 | 137 | 3 490 | 39,3 % [36,7 ; 42,0] | 15,5 % | 49,0 % | 36,1 % |
| Euro 2022 | 31 | 871 | 42,0 % [35,5 ; 48,3] | 21,6 % | 51,5 % | 47,0 % |
| Euro 2025 | 31 | 862 | 37,2 % [32,0 ; 41,9] | 15,2 % | 48,8 % | 33,7 % |
| Coupe du monde 2019 | 52 | 1 281 | 44,7 % [40,6 ; 48,7] | 20,9 % | 54,3 % | 42,5 % |
| Coupe du monde 2023 | 64 | 1 608 | 46,9 % [42,1 ; 51,8] | 20,3 % | 54,7 % | 40,4 % |
| Premier League 2015/16 | 380 | 9 817 | 41,4 % [39,4 ; 43,2] | 18,1 % | 51,6 % | 41,5 % |
| Liga 2015/16 | 380 | 9 071 | 38,5 % [36,7 ; 40,4] | 16,7 % | 50,4 % | 37,4 % |
| Serie A 2015/16 | 380 | 9 877 | 39,8 % [38,0 ; 41,6] | 16,9 % | 51,8 % | 40,6 % |
| Ligue 1 2015/16 | 377 | 8 723 | 39,5 % [37,3 ; 41,5] | 19,6 % | 52,1 % | 37,1 % |
| Bundesliga 2015/16 | 34 | 830 | 39,9 % [34,4 ; 45,4] | 18,6 % | 51,4 % | 36,6 % |

Fichiers : `resultats/etude2_par_competition.csv`, `resultats/etude2_differences.csv`, `resultats/etude2_detail_moitie_adverse.csv`, tirs bruts dans `resultats/etude2_tirs.csv.gz`.

**Limites.**
- `play_pattern` décrit le début de la possession : une possession lancée par un corner peut durer longtemps. La fenêtre stricte borne ce biais, d'où l'écart entre les définitions.
- La comparaison masculine porte sur 2015/16, les compétitions féminines sur 2018-2025 : le football a pu changer entre-temps.
- Tournois et championnats ne se comparent qu'avec prudence : peu de matchs par tournoi et niveaux d'opposition très variables.
- Les données ouvertes ne couvrent pas toujours toutes les rencontres d'une saison (Bundesliga 2015/16 : 34 matchs).
- Les chiffres publiés ailleurs (par exemple environ 23 % sur 12 championnats) reposent sur d'autres définitions : ils ne se comparent pas directement à ceux-ci.

---

## Étude 3 — Les penalties : où, de quel pied, avec quelle réussite ?

![Carte des penalties](visuels/etude3_penalties.png)

**Question.** Où les joueuses tirent-elles leurs penalties, de quel pied, et la réussite change-t-elle selon la zone ? Est-ce différent chez les hommes ?

**Données.** Mêmes compétitions que l'étude 2 : 362 penalties féminins en match et 87 en séance de tirs au but (Coupes du monde et Euros), 410 penalties masculins en match (championnats 2015/16, sans séance).

**Méthode.** Zone d'arrivée (`end_location`) : trois tiers du but en largeur, deux moitiés en hauteur, hors cadre à part. Les zones sont vues **par la gardienne** : sa droite correspond à la gauche de la tireuse. Côté naturel : la gauche de la tireuse pour une droitière, sa droite pour une gauchère. Réussite = but. Intervalles de Wilson pour les taux, de Newcombe pour les écarts. Calcul de puissance : nombre de penalties nécessaire pour détecter un écart de 5 points (test bilatéral à 5 %, puissance 80 %).

**Résultats.**
1. **Même réussite en match chez les femmes et les hommes** : 76,2 % [71,6 ; 80,3] contre 75,1 % [70,7 ; 79,1], soit un écart de +1,1 point [−5,0 ; +7,1]. **Résultat nul, et c'était attendu** : pour détecter un écart de 5 points, il faudrait environ 1 070 penalties par groupe.
2. **La réussite chute en séance de tirs au but** : 60,9 % [50,4 ; 70,5] sur 87 penalties, soit −15,3 points [−26,6 ; −4,7] par rapport au match. Il y a aussi plus de tirs hors cadre (6,9 % contre 1,9 %).
3. **Les joueuses tirent bas (79 %) et rarement au centre (6 %, contre 12 % chez les hommes).** La zone la plus visée est en bas, à droite de la gardienne (45 %).
4. **Aucun écart démontré selon la zone ou le pied.** Les tirs hauts réussissent un peu plus souvent chez les femmes (+10,4 points [−0,4 ; +18,8], 77 tirs hauts), mais sans certitude. Viser le côté naturel ou le côté opposé ne change rien (+2,0 points [−6,9 ; +11,4]).

5. **La barre à battre pour prédire la direction.** Sur les 355 penalties féminins cadrés en match, deviner au hasard donne 33 % ; choisir selon la répartition habituelle, 46 % ; répondre toujours « gauche de la tireuse », 55 %. En séance (81 cadrés) : 33 %, 41 % et 48 %. Un modèle qui annonce 17 bons sur 20 (85 %) a un intervalle de Wilson de 64 à 95 % : il doit être comparé à ces règles, pas à 33 %.

Fichiers : `resultats/etude3_reussite.csv`, `etude3_zones.csv`, `etude3_cote_pied.csv`, `etude3_comparaisons.csv`, `etude3_barre_a_battre.csv`.

**Limites.**
- Petit échantillon : la plupart des comparaisons ne peuvent pas trancher, et c'est le résultat lui-même.
- Pour un tir arrêté, StatsBomb note l'endroit où la gardienne touche le ballon, pas la zone visée.
- Les séances de tirs au but ne viennent que de tournois (Coupes du monde, Euros), les penalties en match surtout de championnats : la pression, mais aussi les tireuses, diffèrent.
- Aucune information sur le placement ni sur le plongeon de la gardienne.
- Comparaison masculine sur 2015/16 seulement.


---

## Étude 4 — Les styles les plus intenses sont-ils plus fréquents en WSL ?

![Test du quart supérieur](visuels/etude4_quart_superieur.png)

**Question.** Le rapport « SCOUTED Pro: Women’s Football Edition » (SCOUTED × SkillCorner, décembre 2026) compare les ligues avec un test simple : quelle part des joueuses atteint le niveau des 25 % meilleurs joueurs de Premier League, poste par poste ? Ce test, refait avec des statistiques d'événements StatsBomb, donne-t-il la même image ?

**Données.** Joueuses-saisons de l'étude 1 avec au moins 900 minutes : FA WSL (4 saisons), autres championnats féminins (Frauen-Bundesliga, Liga F, Serie A Women 2023/24, NWSL). Référence : Premier League 2015/16. Groupe témoin masculin : Liga 2015/16, pour voir ce que donne le test entre deux championnats masculins.

**Méthode.** Poste le plus fréquent de la saison (défense, milieu, attaque ; gardiennes exclues). Pour chaque statistique par 90 et chaque poste, seuil = 75e centile des joueurs de Premier League. Si le style était aussi fréquent, 25 % des joueuses le dépasseraient.

**Résultats.**

| Statistique par 90 | WSL | Autres ligues féminines | Liga 2015/16 (témoin) |
|---|---|---|---|
| Récupérations | 42 % | 48 % | 20 % |
| Pressions | 39 % | 48 % | 28 % |
| Conduites progressives | 12 % | 11 % | 24 % |
| Duels aériens | 4 % | 4 % | 23 % |

1. **Plus de pressions et de récupérations** que le seuil masculin : 39 % des joueuses de WSL dépassent le quart supérieur pour les pressions (65 % des attaquantes), 42 % pour les récupérations.
2. **Beaucoup moins de conduites progressives et de duels aériens** : 12 % (4 % des milieux) et 4 %.
3. **Le témoin masculin reste proche de 25 %** pour ces quatre statistiques (de 20 à 28 %) : l'écart des ligues féminines n'est pas un effet du test.

Fichiers : `resultats/etude4_quart_superieur.csv`, `etude4_quart_superieur_par_poste.csv`.

**Limites.**
- Comparaison avec une saison masculine ancienne (2015/16), seule disponible en données ouvertes complètes.
- Une statistique par 90 dépend aussi du temps de possession et du rythme du match : plus de pressions peut signifier plus de ballons perdus à presser, pas un style choisi.
- Les données d'événements ne mesurent pas l'intensité physique : ce test ne remplace pas celui de SkillCorner, fondé sur le suivi.

---

## Étude 5 — Liga F : passer plus, phase par phase, va-t-il avec les points ?

![Liga F, rang de chaque équipe par phase](visuels/etude5_phases_ligaf.png)

**Question.** Roberto López del Campo (LALIGA, Football Innovation Hub, décembre 2026) a montré que, sur LALIGA 2025/26, les équipes qui passent le plus par minute de possession prennent plus de points. Qu'en est-il en Liga F, et est-ce vrai au sein d'une même équipe d'un match à l'autre ?

**Données.** Liga F 2023/24, 240 matchs, 16 équipes (StatsBomb Open Data).

**Méthode.**
- Phases selon la position du ballon : construction (tiers défensif), progression (tiers central), création (dernier tiers), plus la contre-attaque.
- Deux définitions de la contre-attaque, comparées : **A**, possession étiquetée « From Counter » par StatsBomb ; **B**, possession commencée dans sa moitié qui atteint le dernier tiers en 15 secondes au plus.
- Temps de possession : chaque action reçoit le temps jusqu'à l'action suivante de l'équipe, plafonné à 10 secondes.
- Lien avec les points : entre équipes (taux sur la saison et points), au sein d'une équipe (écarts à sa moyenne, match par match), et duel direct (l'équipe qui passe le plus gagne-t-elle ?).

**Résultats.**

| Phase | Part du temps | Entre équipes (r) | Au sein d'une équipe (r) | L'équipe qui passe le plus gagne |
|---|---|---|---|---|
| Ensemble | 100 % | +0,56 | −0,14 | 51 % (196 matchs) |
| Construction | 29 % | +0,22 | −0,16 | 46 % |
| Progression | 44 % | +0,45 | −0,05 | 52 % |
| Création | 26 % | +0,77 | −0,10 | 55 % |
| Contre-attaque A | 0,3 % | −0,05 | −0,21 | 6 matchs seulement |
| Contre-attaque B | 14 % | +0,57 | +0,02 | 53 % |

1. **Au sein d'une équipe, non** : une équipe ne prend pas plus de points les jours où elle passe plus (−0,14, IC 95 % −0,22 à −0,07). Passer plus n'est pas une recette match par match.
2. **Entre équipes, une piste à confirmer** : celles qui passent le plus ont pris plus de points (+0,56, et +0,77 dans le dernier tiers), mais sur 16 équipes l'intervalle à 95 % du +0,56 va de −0,05 à +0,85, et le lien ne se retrouve pas nettement dans quatre autres championnats (étude 6). *(Lecture corrigée en décembre 2026 : une première version disait « entre équipes, oui ».)*
3. **Le duel direct est un pile ou face** : l'équipe qui passe le plus gagne 51 % des 196 matchs décisifs.
4. **La définition de la contre-attaque change tout** : 0,3 % du temps de possession avec A, 14 % avec B.

Fichiers : `resultats/etude5_resultats.csv`, `etude5_rangs.csv`, `etude5_equipes_matchs.csv`.

**Limites.**
- Une seule saison, 16 équipes : la corrélation entre équipes repose sur 16 points (intervalle à 95 % de +0,56 : −0,05 à +0,85) ; voir l'étude 6, qui refait le calcul sur cinq championnats.
- Le temps de possession est reconstruit à partir des événements, pas mesuré.
- Corrélation, pas causalité : une équipe qui mène peut passer moins pour gérer.

---

## Étude 6 — Cinq championnats féminins : le même lien partout ? Le même style ?

![Matrice de style de cinq championnats féminins](visuels/etude6_style_ligues.png)

**Questions.** (1) Le résultat de l'étude 5 sur la Liga F tient-il dans d'autres championnats ? (2) Les championnats féminins ont-ils chacun leur style ?

**Données.** FA WSL, Frauen-Bundesliga, Liga F et Serie A Women 2023/24, NWSL 2023 (saison régulière) : 766 matchs, 62 équipes (StatsBomb Open Data).

**Méthode.**
- Phases : mêmes définitions que l'étude 5 (contre-attaque B). Points par match. Les cinq ligues réunies : écarts à la moyenne de chaque ligue. Intervalles à 95 % par bootstrap, sur les équipes (entre équipes) ou sur les matchs (au sein d'une équipe) ; Wilson pour le duel direct.
- Style : huit dimensions choisies avant de regarder les résultats, une valeur par équipe sur la saison, puis la moyenne de la ligue. Écart à la moyenne des cinq ligues, en écarts-types entre équipes d'une même ligue. **A** au moins +0,5 ; **B** entre 0 et +0,5 ; **C** entre −0,5 et 0 ; **D** −0,5 ou moins ; **=** quand l'intervalle à 95 % (bootstrap sur les équipes) contient 0. Une lettre dit « plus » ou « moins », jamais « mieux ».
- Forme inspirée de la matrice physique de SkillCorner et SCOUTED (décembre 2026), qui porte sur des données de tracking ; ici, seulement des événements.

**Résultat 1 : passer plus et prendre des points.**

| Championnat | Entre équipes (r) | Au sein d'une équipe (r) | L'équipe qui passe le plus gagne |
|---|---|---|---|
| FA WSL | −0,07 [−0,58 ; +0,58] | −0,02 [−0,13 ; +0,11] | 44 % [35 ; 54], 108 matchs |
| Frauen-Bundesliga | +0,31 [−0,26 ; +0,86] | −0,19 [−0,30 ; −0,08] | 45 % [36 ; 55], 108 matchs |
| Liga F | +0,56 [−0,05 ; +0,85] | −0,14 [−0,22 ; −0,07] | 51 % [44 ; 58], 196 matchs |
| Serie A Women | +0,14 [−0,46 ; +0,65] | +0,00 [−0,12 ; +0,11] | 54 % [45 ; 63], 107 matchs |
| NWSL 2023 | −0,10 [−0,58 ; +0,35] | −0,09 [−0,19 ; +0,01] | 45 % [36 ; 55], 99 matchs |
| Cinq ligues | +0,29 [+0,01 ; +0,51] | −0,10 [−0,14 ; −0,05] | 49 % [45 ; 52], 618 matchs |

1. **Le lien entre équipes de la Liga F ne se retrouve pas nettement ailleurs** : les intervalles sont larges (10 à 16 équipes par ligue) et contiennent tous 0, Liga F comprise. Les cinq ligues réunies, il est faible (+0,29 [+0,01 ; +0,51]), plus net dans le dernier tiers (+0,41 [+0,13 ; +0,60]).
2. **Au sein d'une équipe, l'absence de gain se confirme** : −0,10 [−0,14 ; −0,05]. Passer plus que d'habitude ne va pas avec plus de points.
3. **Le duel direct reste un pile ou face** : 49 % de 618 matchs décisifs. Dans le tiers défensif, l'équipe qui passe le plus gagne même moins souvent (43 % [39 ; 46]), peut-être parce qu'une équipe menée garde davantage le ballon derrière (non testé).

**Résultat 2 : la matrice de style.**

| Dimension | WSL | Frauen-Bundesliga | Liga F | Serie A | NWSL | Part de la ligue |
|---|---|---|---|---|---|---|
| Passes par minute de possession | A | = | = | D | = | 10 % |
| Part de passes longues (32 m et plus) | C | = | = | = | = | 1 % |
| Part de passes vers l'avant (à 45° ou moins de l'axe) | D | = | = | = | = | 3 % |
| Mètres de conduite vers l'avant par minute de possession | D | = | C | A | = | 14 % |
| Part du temps de possession en transition rapide | D | = | = | A | = | 14 % |
| Centres pour 100 passes dans le dernier tiers | D | A | = | = | = | 15 % |
| Pressions par minute de possession adverse | = | = | = | D | = | 1 % |
| Part des pressions dans le tiers offensif | = | = | = | = | = | 0 % |

« Part de la ligue » : part des écarts entre équipes expliquée par le championnat (oméga carré).

1. **Le style est surtout celui des équipes** : le championnat explique de 0 à 15 % des écarts, et 28 cases sur 40 ne montrent pas de différence nette.
2. **La WSL est la plus reconnaissable** : plus de passes par minute de possession, moins de conduites, de transitions rapides, de centres et de passes vers l'avant.
3. **La Serie A est son contraire** : moins de passes, plus de conduites et de transitions, et moins de pressions.
4. **Le pressing haut ne distingue aucun championnat.**

Fichiers : `resultats/etude6_phases.csv`, `etude6_style.csv`, `etude6_equipes.csv`, `etude6_equipes_matchs.csv.gz`. Commande : `python scripts/etude6_ligues.py` (télécharge environ 2,3 Go la première fois).

**Limites.**
- Une saison par championnat ; la Serie A finit en deux poules, son calendrier est déséquilibré.
- 40 comparaisons à 95 % : une ou deux lettres peuvent être dues au hasard. « = » veut dire « pas de différence nette », pas « identiques ».
- Les notes sont relatives aux cinq championnats de l'étude : elles changeraient avec d'autres.
- Données d'événements : ni vitesse, ni intensité, ni courses sans ballon.

---

## Étude 7 — Le grand stade, bonne affaire pour les équipes féminines ?

![Affluence médiane par club, stade habituel et grand stade](visuels/etude7_grand_stade.png)

**Questions.** En Women's Super League, les clubs font jouer certains matchs dans le stade principal de leur équipe masculine. (1) Combien de public en plus, à équipe et adversaire comparables ? (2) L'équipe y garde-t-elle son avantage du terrain ?

**Données.** Pages Wikipédia de la WSL et de ses clubs, 2018/19 à 2025/26 sans 2020/21 (huis clos) : 857 matchs joués, stade connu pour 837, affluence connue pour 96 %. Contrôle avec StatsBomb Open Data (quatre saisons) : scores identiques sur 457 matchs ; type de stade identique sur 435 des 438 renseignés.

**Méthode** (fixée avant de regarder les résultats ; détail dans `src/etudes/stade.py`).
- Grand stade : stade principal de l'équipe masculine à cette date. L'effet se lit dans les 52 clubs-saisons (14 clubs) qui ont joué dans les deux types de stade : chaque équipe est comparée à elle-même.
- Tribunes : logarithme de l'affluence, corrigé du club-saison, de l'adversaire et du week-end. Résultat : un multiplicateur.
- Terrain : écart de buts, puis écart de points, corrigés de la force des deux équipes la même saison. Intervalles à 95 %, erreurs groupées par club-saison.
- Quand les pages des deux clubs divergent, celle du club qui reçoit prime. Un stade corrigé à la main : Manchester United – West Ham du 25 mars 2023, joué à Old Trafford.

**Résultats.**

| Mesure | Effet du grand stade | IC 95 % | Matchs (dont grand stade) |
|---|---|---|---|
| Affluence | ×4,7 | ×3,9 à ×5,7 | 531 (128) |
| Écart de buts | −0,04 | −0,41 à +0,33 | 837 (128) |
| Écart de points | −0,03 | −0,49 à +0,44 | 837 (128) |

1. **Tribunes : près de cinq fois plus de public**, avec de grands écarts entre clubs : affluence médiane de 42 319 pour Arsenal, 2 261 pour Leicester.
2. **Terrain : pas de changement visible, mais pas de preuve qu'il n'y en a pas.** L'intervalle est plus large que l'avantage du terrain habituel lui-même (+0,13 but, d'environ 0 à +0,27).
3. **La comparaison brute trompe.** Sans correction, l'écart de buts tombe de +0,49 à −0,02 dans le grand stade. C'est que les six clubs les plus suivis représentent 64 % des adversaires dans le grand stade, contre 43 % ailleurs.
4. **Exploratoire : le multiplicateur baisse** d'environ 20 % par saison à clubs constants (×0,80 [0,74 ; 0,86]). Deux explications possibles, non départagées : le public du stade habituel a grandi, et les clubs ouvrent le grand stade à davantage de matchs.

**Robustesse.** Le multiplicateur reste entre ×4,4 et ×6,2 sans Arsenal, sans Chelsea, sans Leicester, sans les matchs au stade discuté, ou par période. Aucune variante ne montre d'effet net sur le terrain.

**Limites.**
- Les clubs choisissent leurs affiches : la correction porte sur l'adversaire et le week-end, pas sur la promotion, le prix des billets ou l'enjeu. Le multiplicateur n'est pas ce que gagnerait un match pris au hasard.
- L'affluence annoncée peut compter les billets vendus ou distribués, pas les personnes présentes.
- Recettes et coûts d'ouverture du stade ne sont pas mesurés : l'étude ne dit pas si l'opération est rentable.
- Everton 2025/26 joue à Goodison Park, ancien stade de l'équipe masculine, compté comme stade habituel ; sans cette saison, rien ne change.

Fichiers : `resultats/etude7_resultats.csv`, `etude7_clubs.csv`, `etude7_brut.csv`, `etude7_matchs.csv` (tiré de Wikipédia, CC BY-SA 4.0).

---

## Étude 1 — Quelles statistiques sont fiables sur une saison chez les joueuses ?

![Minutes nécessaires pour qu'une statistique soit fiable](visuels/etude1_fiabilite.png)

**Question.** Parmi les statistiques par 90 minutes utilisées en recrutement, lesquelles décrivent vraiment une joueuse sur une saison, et lesquelles changent au hasard d'une moitié de saison à l'autre ?

**Données.** FA WSL 2018/19, 2019/20, 2020/21 et 2023/24 (487 joueuses-saisons de champ ≥ 900 min). Contrôle féminin : Frauen-Bundesliga, Liga F et Serie A Women 2023/24, NWSL 2023 (619). Comparaison masculine : Premier League 2015/16 (300), contrôle Liga 2015/16 (320). Gardiennes exclues.

**Méthode.**
- Table joueuse × match : minutes jouées (titularisation, remplacements, cartons rouges) et 24 statistiques tirées des événements.
- Fiabilité par moitiés : les matchs de chaque joueuse sont répartis au hasard en deux moitiés. On calcule la statistique par 90 min sur chacune, puis la corrélation entre les deux moitiés sur toutes les joueuses. La formule de Spearman-Brown ramène le résultat à une saison entière. 200 tirages, médiane.
- Lecture : ≥ 0,7 fiable ; 0,5-0,7 à utiliser avec prudence ; < 0,5 bruit.
- **Comparaison à minutes égales** : une saison de WSL compte environ 22 matchs, contre 38 en Premier League (703 minutes par demi-saison contre 1 080). Pour comparer, la fiabilité est projetée à 1 000 minutes, et on donne les minutes nécessaires pour atteindre 0,7 (projection de Spearman-Brown).
- Seuils testés : 600, 900 et 1 500 minutes ; détail par poste (défense, milieu, attaque).

**Résultats.**
1. **Sur une saison, 22 statistiques sur 24 sont fiables en WSL**, toutes postes confondus. Seules les interceptions (0,70, à la limite) et les contres (0,62) demandent de la prudence.
2. **Les actions défensives demandent beaucoup plus de minutes.** Passes, conduites, pressions et tirs deviennent fiables en 160 à 330 minutes, soit 2 à 4 matchs. Tacles et récupérations demandent 900 à 1 000 minutes, fautes et interceptions 1 200 à 1 430, et les contres **2 026 minutes, plus qu'une saison complète de titulaire en WSL**.
3. **À minutes égales, les statistiques des joueuses sont aussi fiables que celles des joueurs** : écart moyen de −0,02 à 1 000 minutes. L'écart observé sur une saison vient surtout de la longueur des saisons (22 matchs contre 38). Seule exception nette : les duels aériens, moins reproductibles en WSL (0,82 contre 0,93 à 1 000 minutes).
4. **Poste par poste, il y a moins de statistiques fiables.** À 1 000 minutes, on compte 14 à 18 statistiques fiables sur 24 en WSL selon le poste. Le xG des défenseures est du bruit (0,48).

| Statistique (WSL, tous postes) | Fiabilité sur une saison | À 1 000 min, WSL | À 1 000 min, Premier League | Minutes pour 0,7, WSL | Minutes pour 0,7, Premier League |
|---|---|---|---|---|---|
| Passes réussies | 0,95 | 0,93 | 0,92 | 163 | 197 |
| Passes longues | 0,95 | 0,93 | 0,91 | 175 | 240 |
| Passes tentées | 0,95 | 0,93 | 0,92 | 178 | 200 |
| Dégagements | 0,93 | 0,91 | 0,93 | 230 | 186 |
| Pertes de balle | 0,93 | 0,91 | 0,92 | 237 | 192 |
| Conduites de balle | 0,93 | 0,90 | 0,91 | 265 | 221 |
| Passes progressives | 0,92 | 0,89 | 0,90 | 281 | 265 |
| Pressions | 0,92 | 0,89 | 0,88 | 292 | 324 |
| Tirs (hors penalty) | 0,91 | 0,88 | 0,86 | 327 | 380 |
| Centres | 0,91 | 0,88 | 0,88 | 331 | 308 |
| Conduites progressives | 0,90 | 0,87 | 0,90 | 353 | 257 |
| Dribbles tentés | 0,90 | 0,86 | 0,89 | 375 | 302 |
| Passes dans la surface | 0,89 | 0,85 | 0,86 | 415 | 367 |
| xG (hors penalty) | 0,88 | 0,84 | 0,79 | 434 | 614 |
| Duels aériens | 0,86 | 0,82 | 0,93 | 513 | 179 |
| Passes menant à un tir | 0,86 | 0,81 | 0,81 | 554 | 532 |
| Duels aériens gagnés | 0,85 | 0,80 | 0,91 | 567 | 237 |
| Dribbles réussis | 0,83 | 0,78 | 0,81 | 650 | 539 |
| Fautes subies | 0,80 | 0,74 | 0,77 | 830 | 710 |
| Récupérations | 0,78 | 0,72 | 0,77 | 925 | 705 |
| Tacles | 0,77 | 0,70 | 0,77 | 983 | 697 |
| Fautes commises | 0,73 | 0,66 | 0,65 | 1 212 | 1 280 |
| Interceptions | 0,70 | 0,62 | 0,65 | 1 426 | 1 239 |
| Contres | 0,62 | 0,54 | 0,48 | 2 026 | 2 536 |

Fichiers : `resultats/etude1_fiabilite.csv` (tous les groupes, seuils et postes), `resultats/etude1_joueuses_matchs.csv.gz` (table joueuse × match).

**Limites.**
- « Fiable » veut dire « reproductible d'une moitié de saison à l'autre ». Une partie de cette stabilité vient de l'équipe et de son style de jeu (une joueuse d'une équipe dominante fait plus de passes), pas seulement de la joueuse.
- Tous postes confondus, les différences entre postes gonflent la fiabilité : c'est pourquoi le détail par poste est donné.
- Les postes sont regroupés largement (une latérale et une axiale sont toutes deux en défense).
- La projection à 1 000 minutes suppose que la fiabilité suit la formule de Spearman-Brown.
- Comparaison masculine sur une seule saison (2015/16).
