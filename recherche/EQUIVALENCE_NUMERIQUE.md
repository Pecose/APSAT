# APSAT — Équivalence numérique conditionnelle (30 novembre 2026)

Suite du [carnet](CARNET.md), §9. Objectif : compter exactement les doublons excédentaires D, sans les identifier, en recherchant des invariants numériques natifs. Cette étape ne résout pas #SAT général ni P = NP.

## Théorème de substitution par interface

Soit G un groupe d'interdictions, sur les variables de bord B et les variables internes I. Le reste H du benchmark ne contient aucune variable de I. Pour chaque affectation b du bord, définir w_G(b) = nombre d'affectations de I qui évitent toutes les interdictions de G.

Le nombre de solutions du benchmark entier vaut R = somme_b w_G(b) * w_H(b), où w_H compte les affectations externes valides conditionnellement à b. Cela découle directement de la partition des affectations par leur restriction au bord. Ainsi, deux blocs ayant la même signature w sont substituables pour le comptage dans tout contexte ne touchant pas leurs variables internes, même s'ils n'ont pas les mêmes solutions. Il s'agit d'un invariant relatif à l'interface, pas d'une simple égalité du nombre total de solutions.

Si B={a,b}, w est une matrice 2x2. Si elle est non nulle et son déterminant est nul, elle se factorise en produit de deux fonctions unaires (facteurs rationnels ou entiers selon normalisation), ce qui efface le couplage *numérique* entre les deux variables. Ce phénomène ne signifie pas que les solutions elles-mêmes sont indépendantes. Pour un bord plus grand, une factorisation analogue peut être cherchée, mais une table brute peut avoir 2^|B| entrées et son calcul est lui-même difficile.

## Exemple concret

Variables dans l'ordre a,b,c,d, c,d privées. Cubes interdits du bloc G :
0X0X, 0XX0, X00X, X1X0.

Pour ab=00,01,10,11, les ensembles de prolongements cd sont respectivement {11}, {11}, {10,11}, {01,11}. La signature est (1,1,2,2) : b change les solutions mais pas leur nombre.

Bloc G' : XXX0 et 0X0X. Les mêmes quatre comptes sont (1,1,2,2), mais pour ab=10 les prolongements sont {01,11}. Le bloc est numériquement équivalent à G, et b peut être entièrement retirée de sa représentation. Une permutation conditionnelle des deux variables internes, selon b, explique cette égalité. Plus généralement, si les contraintes communes sont invariantes sous une permutation des variables privées et les contraintes conditionnelles se correspondent par cette permutation, la variable de contrôle disparaît du comptage.

Attention : le nombre de doublons n'est pas invariant sous changement du poids S des clauses. R est invariant ; pour obtenir D du benchmark original, conserver son S et son n originaux et appliquer D=S-2^n+R. Dans l'exemple S=16 et R=6 pour G, donc D=6 ; G' a S'=12, D'=2.

## Tests exécutés

- 4096 sous-ensembles des 12 cubes à deux bits fixés sur 3 variables : 166 ensembles de solutions distincts, 23 signatures à une variable de bord, dont 19 regroupent plusieurs ensembles distincts ; plus grande classe 20 ensembles.
- 55454 formules à 4 variables, 1 à 5 cubes distincts de largeur 2 choisis parmi 24 : 4153 ensembles de solutions distincts, 326 signatures sur deux variables de bord, 311 signatures regroupant des ensembles distincts. Les 32 formules à matrice de rang 1 positive, connexes et irrédundantes, toutes de 4 clauses, se répartissent en 4 signatures (critères simultanés, ce n'est pas le nombre total de matrices de rang 1).
- 2000 contextes externes pseudo-aléatoires sur a,b,z (graine 20261130) : G et G' ont toujours donné le même nombre de solutions ; 647 contextes ont des ensembles de solutions réellement différents.
- Contrôle négatif : à 3 variables, dans la classe de 2 à 4 clauses de largeur 2, les 14 signatures canoniques des poids individuels et intersections par paire suffisent à distinguer les poids d'union. Mais à 4 variables ce n'est plus vrai : {00XX,0X0X,X00X} et {00XX,0X0X,0XX0} ont les mêmes poids de paires, unions 8 et 7. Ne pas généraliser la régularité observée à 3 variables.

## Chaîne connectée de blocs

Assembler k copies de G en partageant la variable de bord droite d'un bloc avec la variable de bord gauche du suivant, sans partager les variables privées. Le graphe des variables est connecté, n=3k+1, m=4k. La matrice T=[[1,1],[2,2]] vérifie T²=3T. R= [1,1] T^k [1,1]^T = 2*3^k. Poids original S=4k*2^(n-2) ; D=S-2^n+2*3^k.
Vérifié indépendamment par énumération pour k=1,2,3,4 (n=4,7,10,13, R=6,18,54,162). Calcul numérique de la chaîne avec k=3333, n=10000, m=13332 : R de 1591 chiffres et D de 3014 chiffres. Mesure de la boucle arithmétique et calcul de D : 0,002169 s sur la machine de test. Ne comprend ni lecture de CNF, ni détection automatique de blocs, ni recherche de séparateurs ; ne pas présenter comme temps d'un solveur général.

## Limites et suite

Les signatures conditionnelles et matrices de transfert sont des techniques mathématiques établies (élimination de variables, comptage de modèles, graphes de facteurs). Pas de revendication de nouveauté. Les cas synthétiques et les tests sur 3-4 variables ne garantissent aucun gain sur des benchmarks arbitraires. La détection de petits blocs à interface réduite, de symétries conditionnelles et de factorisations doit être étudiée, sans présupposer que la structure est disponible. Chercher aussi des blocs de bord large dont la signature se factorise sans construire la table, puis des contre-exemples. La complexité générale demeure ouverte. L'original de 2021 reste inchangé.
