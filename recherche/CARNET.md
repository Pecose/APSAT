# APSAT — Carnet de recherche sur les compressions natives et les doublons

**État arrêté au 30 novembre 2026.** Projet de recherche de Cédric (Pecose), discussions avec ChatGPT. Ce carnet conserve les intuitions, les expériences et les impasses ; il ne constitue ni une preuve de P = NP ni une revendication de nouveauté scientifique.

## 0. Point de reprise et méthode

L'idée essentielle retrouvée dans la discussion : lorsqu'une explosion combinatoire survient, ne pas commencer par inventer un outil de compression. Chercher plutôt si les objets sont **déjà implicitement compactés par la structure mathématique du problème**. Les familles affines ont été une piste utile mais ne doivent pas devenir un présupposé. Reproduire la méthode initiale de Cédric : résoudre à la main des instances minuscules, écrire des problèmes équivalents de plusieurs manières, observer les récurrences et invariants, réduire au cas élémentaire, puis généraliser et chercher des contre-exemples.

Hypothèse de recherche (non démontrée) : une succession de changements de représentation pourrait repousser les obstacles exponentiels de plus en plus loin. Une infinité d'améliorations superpolynomiales ne constitue pas pour autant un algorithme polynomial uniforme. L'objectif immédiat est le calcul du nombre exact de doublons, sans les identifier ni les matérialiser.

## 1. Origine : APSAT (2021)

Le dépôt historique contient [APSAT.java](../APSAT/src/apsat/APSAT.java). Premier commit le 7 avril 2021, dernière révision historique le 20 avril 2021, SHA 1983153a595e99eac05a834cce44d642e3ab287b. Ne pas modifier ce code historique dans le cadre de l'archivage.

Cédric avait étudié à la main de petits problèmes SAT, leurs récurrences et les différentes écritures menant aux mêmes solutions. Dans le cas d'une seule variable, le motif sans valeur fixée est équivalent à la réunion des deux possibilités 0 et 1. L'intuition est que les clauses ne sont pas des objets élémentaires : elles constituent déjà une compression exponentielle de « clauses virtuelles » complètes. Une clause logique est fausse sur un sous-cube de l'espace booléen ; une variable absente est libre dans ce sous-cube.

Notation : 0/1 fixés, X libre (pas une troisième valeur de vérité). Avec n variables et k X, le poids est 2^k. La clause vide logique interdit tout l'univers ; une formule sans clauses accepte tout. Dans le Java original, les signes sont encodés dans l'espace opposé aux affectations satisfaisantes : l'inversion est volontaire, car une clause virtuelle complète ne peut être falsifiée que par son complément bit à bit. Les exemples de ce carnet utilisent directement les motifs interdits, sans cette inversion de convention.

APSAT initialise un cube universel X...X et soustrait successivement les cubes interdits. `supprimerMdeK` explore récursivement les branches, s'arrête dès la première solution par défaut ; `verifierEgaliteVirtuel` détecte si deux motifs sont compatibles. Les clauses sont triées par taille. Soustraire 10XX à XXXX donne 0XXX et 11XX, disjoints. Une soustraction isolée reste polynomiale et symbolique ; la multiplication des branches successives est le vrai obstacle. Le code original ne matérialise pas toutes les branches simultanément, mais peut en visiter exponentiellement beaucoup.

Points techniques à corriger seulement dans une future version de travail : l'en-tête DIMACS standard est p cnf nombre_variables nombre_clauses ; les deux champs sont inversés dans le Java historique. Les tautologies (x OU NON x) doivent être ignorées, et les clauses réparties sur plusieurs lignes doivent être correctement lues. Ne pas corriger l'inversion intentionnelle des signes. Attention aux limites de pile, aux allocations de tableaux denses, à la distinction entre SAT et #SAT.

Cédric se souvient d'instances généralistes CNF-SAT de l'ordre de 10 000 variables résolues sur son ordinateur, puis de difficultés sur les benchmarks de compétition de 100 000 à un million de variables. Ce souvenir ne vaut pas benchmark comparatif. DPLL et CDCL peuvent aussi être déterministes. Une heuristique n'est pas nécessairement probabiliste.

## 2. L'objectif exact : les doublons

Soient C_1,...,C_m les sous-cubes interdits, U leur union, S = somme des poids, n le nombre de variables. Pour chaque affectation a, multiplicité t(a) = nombre de cubes qui la contiennent.

D = somme sur a de max(t(a)-1,0) = S - |U|.

Le nombre R de solutions SAT est donc exactement R = 2^n - S + D. D est le nombre d'occurrences excédentaires, et non le nombre de points qui apparaissent au moins deux fois. Un triplon contribue 2, un quadruplon 3. L'utilisateur ne cherche ni les identités des doublons ni leur répartition : seulement l'entier D.

Calculer D en temps polynomial pour toutes les entrées CNF serait équivalent au comptage exact #SAT en temps polynomial (les autres termes se calculent aisément). Cela impliquerait P = NP, mais P = NP seul ne suffit pas à établir FP = #P. Le comptage est #P-complet même pour certaines classes de 2-CNF monotones. Aucune preuve générale obtenue ici, ni preuve d'impossibilité inconditionnelle.

## 3. Fusion classique, fragmentation et fusion collective

Fusion binaire APSAT : 01 + 11 = X1 ; les cubes non inclus doivent avoir les mêmes positions libres et une seule différence sur un bit fixé. Les grandes instances peuvent rendre les paires éligibles rares, mais cela dépend de la structure, pas seulement du nombre de variables.

Contre-exemple exact à 3 variables, partition de XXX :
- 000
- 01X
- 111
- 1X0
- X01

Poids 1+2+1+2+2 = 8, aucun chevauchement et aucune fusion classique directe. Une défusion suffit : 01X -> 010 + 011 ; 000 + 010 -> 0X0 ; 0X0 + 1X0 -> XX0 ; 011 + 111 -> X11 ; X11 + X01 -> XX1 ; XX0 + XX1 -> XXX. En autorisant la défusion jusqu'aux points, toute partition complète est reconstructible, mais potentiellement au coût exponentiel.

Fusion collective (déjà envisagée par Cédric auparavant) : si les objets sont disjoints, calculer leur plus petit cube englobant E. Si somme des poids = poids(E), leur union = E, indépendamment des fusions binaires. Même principe avec l'enveloppe affine. La difficulté est de garantir l'absence de doublons et/ou de trouver le bon sous-groupe. La condition n'est pas valide avec des chevauchements non comptabilisés.

Chiffres historiques annoncés dans la discussion, sans script brut retrouvé pour cette expérience : partitions à 3 variables 154, dont 8 bloquées ; à 4 variables 89 512, dont 1 016 bloquées immédiatement et 27 800 sans chemin de fusion classique. Une égalité des nombres bloqués sous fusion affine avait aussi été annoncée. **À recalculer avant de les citer comme résultats vérifiés**. Ne pas considérer la généralisation à toutes dimensions de l'égalité des possibilités de fusion comme démontrée ici.

## 4. Familles affines : première tentative de second niveau

Une famille est un ensemble structuré de sous-cubes ou de points. Intuition retrouvée de Cédric : compresser les familles comme les clauses virtuelles, éventuellement répéter le processus. Il faut pouvoir effectuer les opérations au nouveau niveau sans développer son contenu.

Les motifs X sont des produits cartésiens, avec symétrie des deux branches à chaque X. On peut introduire des variables libres liées : aa = {00,11}, a¬a = {01,10}, aaX = {000,001,110,111}. En généralisant aux relations XOR, les quatre points 000,011,101,110 deviennent (a,b,a XOR b). Toutes ces représentations sont des espaces affines sur F2 ; le cube APSAT est un cas particulier.

Deux espaces affines non vides fusionnent exactement en un seul si l'un contient l'autre, ou s'ils sont disjoints et parallèles (même sous-espace directeur). Pour deux cubes classiques de même motif de X, plusieurs bits fixés peuvent désormais différer. Une famille affine non vide a un poids puissance de deux. Les intersections et inclusions se calculent par élimination de Gauss sur F2.

Soustraction A\B : si A∩B vide, garder A ; si A inclus dans B, rien ; sinon, si dim(A)=d et dim(A∩B)=e, la différence se décompose en exactement d-e espaces affines disjoints. Preuve constructive : choisir d-e équations indépendantes définissant A∩B à l'intérieur de A, puis partitionner selon la première équation violée. Minimalité : le poids 2^d-2^e a d-e bits à 1, et une somme de puissances de deux exige au moins autant de termes. Ce résultat limite une soustraction isolée, mais ne borne pas polynomialement la suite des soustractions.

Exemple : aaX - 0X1 = 000 ∪ 11X (3 points, pas une seule famille affine) ; en sens inverse, 0X1 - aaX = 011. Un autre exemple : 00X ∪ 11X = aaX ; XXX - aaX = a¬aX. Les familles cardinales (p.ex. {00,01,10}, au plus un bit à 1) ont été évoquées puis mises de côté. Les relations affines sont connues, pas une découverte originale.

Expériences annoncées antérieurement (à reproduire, scripts non retrouvés pour cette phase) : sur 65 535 sous-ensembles non vides des 16 points à 4 variables, compression optimale disjointe moyenne 4,16 cubes vs 2,90 familles affines ; 53 382 améliorés ; maxima 8 vs 4 ; 81 cubes et 307 espaces affines non vides. Les nombres de familles affines (51 en dimension 3, 307 en dimension 4) se déduisent aussi des coefficients binomiaux gaussiens. Des tests de fusions gloutonnes ont montré des gains variables, parfois une dégradation quand la suppression des chevauchements impose de fragmenter des objets. Ne pas confondre minimum théorique et coût de recherche du minimum. Le coût d'une représentation affine peut dépasser celui d'un cube.

Recyclage concret : 00XX ∪ X00X ∪ 111X = 00XX ∪ 100X ∪ 111X = 00XX ∪ 1aaX. On retire l'intersection de X00X avec 00XX, puis on fusionne le reste avec 111X. Autre représentation : 00XX ∪ X00X = X0XX - 101X (enveloppe et exception). Si 101X arrive ensuite, il comble le trou. Cette dernière piste est exploratoire.

## 5. Triangulation et comptage des multiplicités

Intuition de Cédric : transformer les représentations par fusion/défusion afin de révéler les doublons naturellement compactés, et peut-être déduire leur nombre sans savoir lesquels ils sont.

Les poids individuels et intersections deux à deux ne déterminent pas D :
A = {00XX,0X0X,X00X} ; B = {00XX,0X0X,0XX0}. Les poids valent 4 chacun ; intersections doubles de taille 2 dans les deux cas. Triple de taille 2 dans A, 1 dans B. Unions 8 vs 7, D=4 vs 5.

On peut stocker des familles pondérées de multiplicité k. Lors de l'ajout d'une clause B, scinder A en A\B (poids de multiplicité k) et A∩B (k+1). Les objets sont disjoints ; inclure aussi les régions initialement à multiplicité zéro (partir de l'univers). Fusionner si même multiplicité. Cette stratégie est exacte mais peut exploser. Des tests de 8 000 instances synthétiques à 4 variables avaient annoncé une réduction moyenne du nombre d'états pondérés par les familles affines ; données détaillées non retrouvées, à refaire.

Contre-exemple : k paires indépendantes de variables interdisant chacune 11. Les solutions sont {00,01,10}^k, cardinal 3^k. Une famille affine incluse dans cet ensemble a dimension au plus k (chaque projection sur une paire est un espace affine de dimension au plus 1 ; la projection combinée est injective). Donc toute couverture exacte par des familles affines nécessite au moins (3/2)^k objets. Pourtant D = k*4^(k-1) - 4^k + 3^k se calcule directement. C'est un pire cas de stockage affine, pas de calcul numérique. Ce contre-exemple montre que le comptage n'exige pas toujours une représentation explicite.

Polynôme de multiplicité P(t) = somme_a t^t(a). Son terme constant est R ; P'(1) = S. Pour des composantes sur variables disjointes, les polynômes se multiplient ; inclure les facteurs des variables libres. Les dépendances arbitraires restent ouvertes. La distribution entière est plus d'information que nécessaire pour D.

Autre ouverture : interdictions 00XX,11XX,X00X,X11X,0X0X,1X1X. Elles fusionnent en trois hyperplans affines interdisant x1=x2, x2=x3, x1=x3. Les compléments exigent trois inégalités incompatibles. R=0, S=24, D=8. Plus généralement, le complément d'un hyperplan affine est une équation XOR, donc si toutes les interdictions se regroupent en hyperplans, Gauss compte les solutions. On ne sait pas transformer ainsi tout CNF sans coût prohibitif.

## 6. Retour aux propriétés natives des intersections

Changement de cap décidé avec Cédric : ne pas partir des outils affines pour fabriquer une compression, mais observer ce que les doublons sont déjà.

- L'intersection de cubes compatibles est elle-même un cube, obtenu en réunissant les bits imposés ; sinon elle est vide. Cela compresse déjà exponentiellement les points communs.
- Propriété de Helly pour les sous-cubes : une collection a une intersection commune non vide si et seulement si chaque paire est compatible. Toute contradiction est portée par un conflit de deux clauses. L'existence des intersections est donc encodée par un graphe de compatibilité quadratique. Mais ce graphe seul, même avec les poids de paires, ne suffit pas à déterminer toutes les contributions.
- Plusieurs sous-ensembles de clauses peuvent produire exactement la même intersection. Les coefficients signés s'agrègent (inclusion-exclusion / inversion de Möbius). Ex. 00X,0X0,X00 : les 3 intersections doubles et la triple donnent toutes 000, D=2*poids(000).
- Exemple de cancellation : A=00XX, B=X00X, C=XX00. A∩C = A∩B∩C = 0000 ; les deux termes s'annulent. D=poids(000X)+poids(X000)=4. Toute affectation de A∩C est déjà dans B.

Mise à jour signée exacte de l'union : si U est représentée par somme de fonctions indicatrices c_A 1_A, ajouter B donne U' = U + 1_B - U*1_B. Accumuler +1 sur B, -c_A sur A∩B, supprimer coefficients nuls. Le poids total est somme c_A*poids(A). Cette opération ne développe pas les points. Les intersections distinctes et les états intermédiaires peuvent néanmoins être exponentiellement nombreux.

## 7. Compression verticale et comportementale

Lecture par colonnes : deux variables ayant exactement le même rôle dans toutes les clauses, ou le même rôle à inversion près, sont groupables. Pour un groupe de k colonnes identiques, les k bits tous nuls (poids 1), tous à un (1), mélangés (2^k-2) constituent au plus trois comportements vis-à-vis des clauses. Des comportements peuvent coïncider et être agrégés. Si une intersection impose une polarité du groupe, poids local 1 ; si elle n'impose rien, 2^k ; si elle impose les deux, 0.

Lecture par états de frontière : au fil des variables, garder uniquement l'ensemble des cubes interdits encore susceptibles de correspondre, parmi les clauses actives (commencées et non terminées). Deux préfixes laissant le même état ont les mêmes continuations ; additionner leurs poids. Si un cube interdit reste actif lorsqu'il est entièrement lu, rejeter la branche. C'est un comptage dynamique exact, pas une énumération des affectations. L'ordre de lecture peut faire exploser le nombre d'états.

Expériences historiques conservées dans le script apsat_intersections.py : 4096 sous-ensembles des 12 cubes de largeur 2 à 3 variables, puis 4*1000 instances aléatoires de largeur variable à 4 variables, plus 200 instances à 8/12 variables. **Total 8296** si l'on inclut ces 200 ; l'annonce de 8096 correspond aux deux premières séries. Vérification par force brute et comparaison des compteurs. Les moyennes de termes non vides avant / après agrégation signée rapportées : 4v/4c 6,53/4,08 ; 4v/8c 23,29/8,11 ; 4v/12c 66,12/11,39 ; 4v/24c 791,65/19,57 ; 8v/12c 100,07/60,15 ; 12v/20c 1548,27/587,30. Les temps sont des mesures de machine, pas des garanties.

Chaîne de clauses interdisant deux 1 adjacents : solutions F_(n+2) (F_0=0,F_1=1). Deux états simultanés pour l'ordre naturel ; 10 000 variables / 9999 clauses annoncées en 0,232 s. Toutes les intersections de sous-ensembles de clauses sont compatibles (2^(n-1)-1). Étoile : traiter la variable centrale en premier donne 2 états, en dernier 2^(n-1). Un seul groupe connecté ne garantit donc pas la difficulté, et la connectivité n'est pas suffisante pour la mesurer.

## 8. Compression par conséquences : dernier état de la recherche

Ne plus retenir l'identité des clauses originales mais uniquement les contraintes résiduelles après restriction. Exemple A=1X1, B=X11, C=11X : préfixes 01 et 10 laissent tous deux l'interdiction du bit 1 sur la dernière variable. Ils sont équivalents, même si leurs clauses d'origine diffèrent. Dédupliquer les résidus, puis supprimer ceux inclus dans une interdiction plus grande (absorption). Une même formule résiduelle peut être pondérée par le nombre de préfixes qui la produisent.

Script apsat_consequences.py et sortie apsat_consequences_results.txt : 4096 cas exhaustifs à 3 variables + 2550 cas aléatoires = 6646. Trois méthodes comparées (identité / conséquences / absorption), vérification brute. Les pics moyens d'états :
- 3 variables exhaustif : 2,329 / 1,988 / 1,988.
- 4 variables, 8 clauses largeur 3 : 5,679 / 3,879 / 3,820.
- 8 variables, 16 clauses largeur 3 : 23,95 / 17,45 / 14,533.
- 12 variables, 24 clauses : 111,355 / 74,75 / 56,205.
- 16 variables, 32 clauses : 436,36 / 277,10 / 191,12.

Éventail : k feuilles reliées en chaîne et à un centre traité en dernier, 2k-1 clauses. Pas de composantes indépendantes, signatures distinctes pour k>=4. Solutions F_(k+2)+1. Le pic d'états par identité croît comme F_(k+2), tandis que les résidus restent à 3 états. À 201 variables / 399 clauses, 1198 transitions, 98,104 ms sans absorption et 925,859 ms avec absorption (sur la machine de l'expérience). Le pic théorique de l'ancienne méthode est 734544867157818093234908902110449296423351, non mesuré. À 26 variables, le script impose un plafond et son pic 196418 est atteint avant arrêt ; les grandes valeurs suivantes sont extrapolées par la formule exacte, pas des exécutions de l'ancienne méthode.

Peigne : chaîne de k variables x_i, avec chacune une feuille y_i. Lire toutes les x puis toutes les y donne les pics 13, 144, 1597, 6765 (respectivement 10,20,30,36 variables). Lire par paire ramène le pic à 2. Comptages vérifiés par récurrence. Même algorithme, ordre différent. Le nombre d'états n'est pas la complexité complète : taille des résidus, coût des normalisations, coût des grands entiers, mémoire et choix d'ordre comptent.

Ces techniques sont apparentées à la mémorisation des formules résiduelles, à la programmation dynamique sur largeur de frontière, à la compilation de connaissances et au comptage de modèles. Elles sont connues. Notre recherche les a retrouvées à partir des intuitions d'APSAT.

## 9. Prochaine étape : équivalence numérique, sans imposer de nouvel outil

Deux résidus peuvent avoir le même nombre de solutions sans avoir les mêmes solutions ni la même syntaxe. Exemple : 00X et X11 ont tous deux 6 solutions parmi 8. Chercher des transformations structurelles démontrablement préservant le nombre de solutions (ou D, en ajustant S et n). Renommage de variables, complémentation de bits, absorption, composantes indépendantes et équivalence logique sont des contrôles connus ; ne pas les confondre avec un nouvel invariant. Une égalité numérique constatée sur de petites instances ne constitue pas une règle générale.

Plan prioritaire :
1. Générer tous les ensembles de cubes non tautologiques sur n=2,3, puis des classes exhaustives ciblées sur n=4. Conserver les répétitions si l'on mesure D, les retirer uniquement si l'on ajuste S.
2. Grouper par propriétés natives : intersections distinctes, coefficients signés, graphe de compatibilité, profils de colonnes, rangs et tailles de résidus, symétries. Chercher systématiquement les contre-exemples aux invariants candidats (même signature mais R différent).
3. Rechercher des transformations locales qui changent la représentation mais préservent R de manière démontrable. Mesurer si elles réduisent la largeur de frontière ou le nombre d'états sur des instances connectées sans symétries triviales.
4. Tester d'abord des cas de 3-4 variables, avec preuve constructive ou contre-exemple ; ensuite familles paramétriques difficiles, ordres adversariaux, grilles, graphes à grande largeur, CNF aléatoires et instances officielles.
5. Comparer temps, mémoire, taille des signatures, opérations et courbes de croissance, avec solveurs déterministes SAT/#SAT de référence. Ne pas confondre une famille synthétique favorable et une borne générale.
6. Journaliser chaque résultat, même négatif, et conserver code, graines, version, résultats bruts et limites.

La question centrale reste : **si les clauses sont une compression native des affectations, quelle information native représente déjà les doublons et suffit à en calculer le nombre ?** Nous ne connaissons pas encore la réponse universelle.

## 10. Traçabilité et limites

Les comparaisons précédentes avec DPLL/Z3 portent sur des instances synthétiques, parfois des implémentations différentes et des coûts fixes non comparables. Le fichier java_results.csv donne les mesures historiques du cœur Java instrumenté. Ex. 10 000 variables : médiane 210,38 ms ; petites instances SAT 3,885 ms, UNSAT 2,081 ms ; pièges 10/16 : 0,802/60,291 ms ; pigeonniers 5/6 : 0,438/6,840 ms. Les limites à 1 s ne sont pas des résolutions. MiniSat, Kissat, CaDiCaL n'ont pas été testés. Les chiffres antérieurs non accompagnés d'un artefact ne sont pas certifiés par ce dépôt. Ne pas déduire d'un gain constant une meilleure complexité asymptotique.

Références conceptuelles à vérifier avant publication scientifique : sous-cubes booléens et couverture, inclusion-exclusion et inversion de Möbius, espaces affines sur F2, DPLL/CDCL, BDD/ZDD/d-DNNF, comptage de modèles avec cache de composantes, décomposition et largeur de frontière. Les annonces externes récentes sur les problèmes du millénaire/ETH ne font pas partie des résultats démontrés d'APSAT et doivent être vérifiées indépendamment ; aucune affirmation de résolution n'est retenue ici.

Les mesures de la discussion ne sont pas une preuve de complexité polynomiale générale. Le carnet documente une recherche, pas une solution achevée.
