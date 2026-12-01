# CAD : comptage arborescent des doublons

## CAD pur

Choisir un arbre T sur les m clauses. D_T=sum_{ij∈T}|C_i∩C_j|. Pour chaque x présent, T induit une forêt sur ses t(x) occurrences, avec c_T(x) composantes. Il y a t(x)-c_T(x) arêtes, donc D-D_T=sum_{x:t>0}(c_T(x)-1)>=0. C'est l'identité exacte du déficit de rupture. Une occurrence est continue si son ensemble de clauses induit un sous-arbre connexe. Le terme « doublon de rupture » désigne une contribution excédentaire manquée par l'arbre ; la contribution dépend du choix d'arbre.

CAD exact si et seulement si pour chaque paire i,j, C_i∩C_j est inclus dans toutes les clauses situées sur leur chemin. Test par intersections de cubes, sans énumération. Le maximum de D_T est obtenu par arbre couvrant de poids maximal (poids des intersections). Si cet arbre est inexact, aucun arbre du même benchmark ne peut être exact. Un déficit de paire |C_i∩C_j|-|intersection des clauses du chemin| détecte une rupture, mais les déficits de paires peuvent compter plusieurs fois la même rupture. Ne pas les sommer comme D-D_T. Exemple cycle A={00XX,0X0X,0XX0} : D_T=4, D=5 ; toute arête perdue a une partie propre.

## CAD-J : jonctions multiples / élimination exacte de clauses

Pour retirer une clause C du benchmark B, le crédit exact est L(C)=|C∩union(B\{C})|. En effet, D(B)=D(B\{C})+L(C). Les jonctions sont C∩B_j, restreintes aux X de C. Leur union est un sous-problème de comptage. Absorption, fusion, composantes disjointes et inclusion-exclusion bornée permettent de compter certaines contributions sans enfants. Si une jonction contient toutes les autres, son poids suffit. Si les jonctions se factorisent sur des variables distinctes, multiplier les comptes des compléments. Les bornes de jonctions sont fixes dans les expériences. L'ordre de jonction résiduel désigne le nombre de jonctions à traiter ensemble après compression ; ce n'est pas un invariant complet de difficulté.

## Découpe APSAT unique (proposition de Cédric)

Choisir la clause de plus gros poids parmi celles encore actives. Pour chaque autre clause qui l'intersecte, remplacer celle-ci par sa différence disjointe avec la clause pivot, comptabiliser le poids de l'intersection et mettre les enfants de côté. Mettre aussi le pivot de côté ; recommencer sur les clauses originales restantes. Les enfants ne participent jamais à la même passe. Une différence de cubes génère au plus n enfants, donc pour n>=1 au plus mn clauses en sortie ; au plus m(m-1)/2 confrontations. Pour n=0 utiliser une borne m max(1,n). L'union reste inchangée et les poids retirés sont des crédits exacts de D. La répétition de passes n'est pas bornée polynomialement par ce seul résultat.

## CAD-L : largeur limitée

Compter localement l'union des jonctions par comptage du complément, puis élimination de variables avec facteurs numériques. Un facteur de portée k peut demander 2^k entrées. Le plafond de 5 variables inclut celle éliminée, donc correspond à une largeur arborescente au plus 4 pour l'élimination structurelle pure. Propagation unitaire locale, conditionnement de profondeur fixée, décomposition et fusion des conséquences. Un échec est un résultat inconnu, pas UNSAT. Pour des limites fixes et un seul pipeline sans récursion non bornée, chaque étape peut être exécutée en temps polynomial ; cela ne démontre ni complétude ni un temps polynomial pour tous les benchmarks. Une famille de taille finie ne démontre pas une classe de complexité. Les tables de rang 1, symétries et modules sont des simplifications conditionnelles, pas des solutions générales.

## CAD-R : cycles

Normalisation -> découpe unique -> comptage local et suppression des clauses dont le crédit est certifié -> recommencer sur le noyau. Maintenir les crédits exacts et ne pas additionner deux fois la borne CAD sur le résidu. La taille d'une passe est bornée, pas le nombre de cycles ni leur taille cumulée. La réduction observée du résidu ne garantit rien sur une entrée quelconque.

## Diagnostic exact du SAT interne

Pour les cubes monotones interdisant x_u=x_v=1 sur les arêtes d'un graphe G, R est le nombre I(G) d'ensembles indépendants. Pour une clause e=uv, la région de cette clause qui n'est couverte par aucune autre correspond aux ensembles indépendants sur H=G-N[u]-N[v] (voisinages fermés). Les deux sommets u,v sont fixés à 1, leurs autres voisins à 0. Donc L(C_e)=2^(n-2)-I(H). Cette identité explique précisément pourquoi le compteur local peut recréer un problème de comptage complet. Le calcul de I(H) peut porter toute la difficulté du problème original ; on peut même joindre un graphe arbitraire à une arête disjointe. La largeur arborescente et le remplissage lors de l'élimination expliquent les échecs du compteur borné étudié, pas les limites de toute représentation numérique.

## Historique expérimental (à lire avec les sorties brutes)

Les expériences sont synthétiques, à graines fixes ; leurs taux ne sont pas extrapolables. Les scripts exécutés antérieurement incluent des oracles indépendants ; ne jamais confondre l'oracle exhaustif avec le compteur testé. Aucun nouveau benchmark n'est exécuté pour cette archive.

- Confrontation : 600 instances à 8 variables, 200 par 8/16/24 clauses. Anciennes techniques sélectionnées 16/600, nouveau compteur 366/600, combinaison 518/600 (annonces de la discussion, à reproduire via script).
- Découpe unique : 597/600 à budget égal, portefeuille ancien/nouveau 598/600, variantes d'ordre choisies après échecs 600/600. Sur 150 nouvelles instances à 10 variables, budget égal : 3/50, 3/50, 1/50 pour 20/30/40 clauses. Les chiffres après choix des variantes ne sont pas une validation hors échantillon.
- CAD pur après découpe 41/600 ; CAD-J plafond 4 après découpe 583/600 ; avec compression locale 600/600. Sur 150 instances à 10 variables : 33,9,2 succès sur 50 par catégorie. Sur une autre série de 120 à 12 variables : 38,5,0 sur 40. Les séries suivantes peuvent utiliser d'autres graines.
- CAD-L : 300 instances à 10,12,14 variables ; annonces 195/300 (cap3), 285/300 (cap4), 299/300 (cap5), contrôle global direct cap5 19/300. Vérifier les totaux de chaque série à partir des résultats bruts avant citation. Témoin 14/40 : 98 cubes après coupe, 85 après CAD-J, 32 après CAD-L cap5 ; D résiduel 22041, dont 12185 non couverts par la borne arbre. Cap6, puis propagation locale à cap5, résolvent le témoin.
- Verrous : 20 instances nouvelles 14/40,16/45,18/55. CAD-L 10/20, propagation 13/20, conditionnement 20/20 selon résultats annoncés. Vérifier dans apsat_cad_verrous_results.txt. Profondeurs locales bornées à 1 ou 2 selon variante. Symétrie d'interchangeabilité étudiée séparément.
- Trois graphes réguliers degré 5, n=30 m=75 graines 0,1,2 : R=67447,67626,68089 ; CAD complet cap5 profondeur2 exact sans découpe. Compteur global seul en échec.
- Deux graphes réguliers degré5 n=40 m=100 graines 0,1 : CAD initial bloque. Trois cycles résolvent les deux. Graphe 0 : R=2787058 ; résidus 95,90,0 clauses ; déficits 6047316210587,2851860113075,0. Graphe 1 : R=2954396 ; 95,89,0 ; déficits 6047316336805,2817500628355,0. Graphe degré6 n40 m120 : R=1113930 par oracle, CAD initial bloque ; pas de résolution CAD-R revendiquée.
- Diagnostic : 42,42,39 sur 75 clauses sont initialement retirable par CAD sur les graphes n30 ; 0 sur 100,100,120 pour n40. Contrôle groupé n40 m100 : 100/100, R=900529. Largeur inférieure après deux pivots choisis : >=5 pour 319/320 ; borne initiale >=7 pour 159/320 implique largeur résiduelle >=5 après suppression de deux sommets quelconques. Attention à la différence entre le nombre de variables dans une table et la largeur du graphe.
- Structure : graphes n40 degré5 largeur bornée 8..15 et 8..16 ; degré6 10..16 ; contrôle groupé largeur 6 ; graphe biparti complet n40 largeur 20, quotient pondéré 2 sommets. Graphe complet n40 largeur39, quotient1. Modules internes C5 : 40→8, largeur14→2. Aucun module testé n2..8 dans les trois graphes résistants. La réorganisation générale n'est pas démontrée.
- Connexions réelles : 5000 instances à n=4,5,6,8,10, résultats dans le JSON associé. Les tests développent les affectations pour vérifier l'identité, non pour prouver un comptage polynomial. Les contre-exemples sont les résultats fondamentaux.

Les expériences historiques de parité, Gram et premières récursions dont les fichiers ne sont pas retrouvés dans les archives ne doivent pas être présentées comme reproductibles. Les scripts disponibles sont les sources de vérité pour les chiffres et les paramètres, non les résumés conversationnels.
