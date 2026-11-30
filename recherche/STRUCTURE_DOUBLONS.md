# APSAT : comptage des doublons par relations (30 novembre 2026)

## Question
Les chevauchements ne sont pas nécessairement un défaut : une union de m cubes peut demander exponentiellement plus de cubes si l'on exige une partition disjointe. Il faut compter D, le nombre d'occurrences excédentaires, sans décompresser. Pour des cubes interdits C_i, S=somme |C_i|, R=2^n-S+D. Un point appartenant à k cubes contribue max(k-1,0).

## 1. Graphe de relations
Pour une affectation x, les cubes qui la contiennent sont les sommets actifs. Un arbre sur k sommets actifs compte exactement k-1. Dans le graphe global des intersections non vides, pondérer chaque arête ij par |C_i∩C_j|. Une forêt globale F compte au plus D : pour chaque x, son sous-graphe induit est une forêt, dont le nombre d'arêtes est k-c (c=nombre de composantes, pour k>0). Le déficit exact est la somme de c-1 sur les points couverts. Une forêt maximale pondérée se calcule par Kruskal. Elle est exacte ssi chaque paire compatible i,j a son intersection contenue dans chaque cube sur le chemin i..j. Tester les chemins et inclusions est polynomial. Si une forêt exacte existe, toute forêt de poids maximal est exacte. C'est une application de la borne de Hunter (1976), pas une revendication de nouveauté. Réf. https://doi.org/10.2307/3212481 (à vérifier avant publication); https://www.cambridge.org/core/journals/journal-of-applied-probability/article/an-upper-bound-for-the-probability-of-a-union/092D711504BA968EF0D1D903A2685D60 .

Exemple 00X,0X0,X00 : toute intersection vaut 000, deux arêtes suffisent, D=2. Généralisation : m variables et m cubes, chacun fixe tous les bits à 0 sauf une position distincte X. Toutes les intersections multiples valent 0^m ; D=m-1, même si 2^m-m-1 sous-ensembles de clauses de taille au moins 2 ont une intersection. A 200 variables/cubes, D=199, détection+certificat 78,09 ms en Python.

## 2. Comptage local sans générer d'enfants
Pour tout i, D(C)=D(C sans i)+|C_i ∩ union_{j≠i} C_j|. Ce n'est PAS une suppression équivalente de la formule : on retire une clause uniquement du calcul comptable après avoir crédité ses doublons. Former les intersections doubles avec i, dédupliquer et éliminer les intersections incluses dans une autre intersection. Si les maximales sont disjointes, leur somme donne le terme exact. Répéter en choisissant une clause admissible. Si toutes sont retirées, D exact ; sinon le crédit accumulé est une borne inférieure et le problème résiduel subsiste. Aucune fragmentation en enfants. Reste polynomial (nombre de clauses décroissant, comparaisons de paires et de cubes).

## 3. Tests réels (graine 20261130)
Oracle exhaustif des affectations indépendant; pour chaque test, forêt ≤ D, certificat forêt équivalent à égalité, crédit local ≤ D, retrait complet implique égalité. 59 850 formules, dont :
- n=3, tous 4096 sous-ensembles des 12 cubes à deux littéraux : forêt exacte 2656, retrait complet 4096. Parmi 2397 de multiplicité max ≥3 : forêt 1084, retrait 2397.
- n=4, 55454 ensembles de 1 à 5 parmi 24 cubes à deux littéraux : forêt exacte 35050, retrait complet 42238. Parmi 35904 de multiplicité max ≥3 : forêt 18944, retrait 22688.
- n=6,m=6, largeur 3, 100 aléatoires distincts : forêt 55, retrait 64.
- n=8,m=12 et n=12,m=24, largeur 3, 100 aléatoires chacun : aucun comptage complet par les deux méthodes.
- Cas de paires indépendantes interdisant 11 : D=m4^(m-1)-4^m+3^m. m=3,4,8 : forêt 8/48/28672 pour D=11/81/72097 ; retrait local impossible. Contre-exemple à la nécessité de la structure d'arbre, bien que le comptage soit facile par factorisation.

## 4. Corpus public, expérience distincte
Sources CNF individuelles, non fabriquées pour le test : https://github.com/seloufian/Intelligent-SAT-Solver/tree/master/examples et https://github.com/TimurIbrayev/SATsolver/tree/HEAD/benchmarks/dimacs_benchmark_instances . Tautologies ignorées (4 dans AIM UNSAT). Aucun résultat complet. Colonnes nom, n, m valide, paires compatibles, poids forêt, S, clauses retirées par comptage local, crédit :
uf20-01,20,91,3281,4423680,11927552,1,131072
uf50-01,50,218,21600,9394227347718144,30680772461461504,0,0
uf75-01,75,325,49505,435638308044724770963456,1534769106932634694451200,0,0
aim/sat_50_300/01,50,300,40884,14531145672687616,42361983994953728,0,0
aim/unsat_50_80/01,50,76,2599,3025855999639552,10836786603360256,0,0
phole/01,42,133,8526,67465346285568,139019501436928,0,0
La forêt donne respectivement environ 40,66%, 30,61–31,78%, 28,38–29,10%, 34,30–35,23%, 31,16%, 50,11% du D (UF20: R=8 vérifié antérieurement; deux UNSAT R=0; ailleurs intervalle S-2^n ≤ D ≤ S). Sur ces instances la borne triviale S-2^n est plus forte : ne pas présenter la forêt comme un progrès numérique de borne. Les tests publics sont exécutés en JS, les exhaustifs en Python.

## 5. Piste fondamentale et limite
Pour des cubes APSAT, toute clique du graphe de compatibilité possède une intersection commune non vide : une contradiction est toujours portée par une paire de valeurs opposées. Donc multiplicité maximale = taille de la clique maximale. Inversement tout graphe fini peut être réalisé par des cubes : une variable par non-arête, opposer les deux sommets concernés et mettre X ailleurs. La compression quadratique de la compatibilité est réelle mais la recherche générale des cliques demeure difficile, et leurs poids ne sont pas donnés par la seule compatibilité. Le comptage de D est équivalent à #SAT; aucune preuve polynomiale générale. Chercher des relations locales qui préservent la connectivité des ensembles actifs sans imposer une forêt globale, ou des corrections factorielles pour ses composantes ; éviter de confondre la représentation de D avec le calcul de D. La recherche d'invariants reste prioritaire sur la suppression des doublons. Code historique intact.
