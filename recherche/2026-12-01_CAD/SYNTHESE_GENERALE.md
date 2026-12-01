# APSAT : synthèse générale des recherches
**Point de référence : 1 décembre 2026.**

Ce document consolide le parcours de recherche depuis les premiers travaux APSAT jusqu'à la dualité des polarités. Il sert de point de reprise, et non d'annonce de résolution de P=NP. Les développements et les oracles expérimentaux sont conservés dans les dossiers liés ci-dessous. Les identités démontrables sont distinguées des observations, des restrictions de modèle et des conjectures. Les quatre dernières études sont archivées avec ce rapport. Les sources sont récupérées sous forme textuelle, avec normalisation éventuelle du saut de ligne final. Les expériences antérieures ne sont pas réexécutées lors de cette consolidation.

## 1. Objectif exact et notation
Une clause interdite est un cube C_i de {0,1,X}^n. X désigne une coordonnée libre, non une troisième valeur logique. |C_i|=2^(nombre de X). La liste conserve ses multiplicités. Pour chaque affectation x, t(x)=nombre de cubes contenant x. Posons S=sum_i |C_i|, U=|union_i C_i|, R=2^n-U et D=sum_x max(t(x)-1,0). Alors :

    D=S-U
    R=2^n-S+D.

D est le nombre d'occurrences excédentaires, non le nombre de points couverts plusieurs fois ni le nombre de paires d'occurrences. S-D est invariant sous toute réécriture préservant l'union ; D seul ne l'est pas. Toute réduction doit enregistrer les changements de poids et facteurs. SAT demande R>0 ; le calcul exact de D est équivalent à #SAT. Un algorithme polynomial général pour D impliquerait FP=#P et P=NP. L'objectif est universel, déterministe, en coût polynomial de la taille de l'entrée et des bits manipulés. La complexité exponentielle d'une représentation ou d'une méthode ne prouve pas l'impossibilité de toute méthode polynomiale.

## 2. Genèse : cubes, soustraction, compression
Les travaux historiques Java utilisent la soustraction de cubes, les fusions, l'absorption, les X et les familles. Une différence de deux cubes produit au plus n cubes disjoints (pour n>=1) et peut être pondérée exactement. La fusion de deux cubes ne différant que sur un bit fixé opposé remplace leurs deux cubes disjoints par un X. On cherche à éviter l'explosion du nombre de régions après soustractions répétées. La passe unique choisit les plus gros cubes actifs, soustrait leurs intersections aux autres originaux, puis met pivots et enfants à part ; au plus O(mn) cubes produits et O(m²) confrontations par passe. Une itération ne suffit pas à garantir la disjonction globale, et la répétition de passes n'est pas bornée polynomialement par cette propriété.

Les représentations ternaires/quaternaires, les masques de configurations et les familles affines ont été étudiés. Pour un domaine de taille b, D=S-b^n+R ; regrouper deux bits en quaternaire conserve les configurations. Un masque arbitraire sur k bits demande 2^k bits : changer d'alphabet n'est pas une preuve de réduction de complexité. Ces pistes sont suspendues, pas réfutées dans toute leur généralité.

Sources : [carnet historique](../CARNET.md), [fondements](FONDEMENTS.md), [structure des doublons](../STRUCTURE_DOUBLONS.md).

## 3. Ce que disent les doublons et ce qu'ils ne disent pas
Pour t>0, les paires valent binom(t,2), le vrai excédent t-1, la différence (t-1)(t-2)/2. Pour t=0 tous les excédents sont nuls. En choisissant un ordre sur les clauses, une paire i<j ne compte que sur (C_i∩C_j) privé de l'union des clauses intermédiaires. D est la somme de ces crédits : t occurrences donnent t-1 paires consécutives. Une intersection peut être entièrement utile, redondante ou mixte. Une paire, un triple, ou une intersection d'ordre fixé se calcule polynomialement ; l'agrégation de tous les ordres ne suit pas.

Contre-exemple aux poids de paires : {00XX,0X0X,X00X} et {00XX,0X0X,0XX0} ont mêmes poids individuels 4 et doubles 2, mais D=4 et 5. Des contre-exemples aux signatures d'ordre 3 et des constructions paramétriques sont archivés dans FONDEMENTS.md. La reconstruction des poids d'intersection et leur agrégation sont différentes, y compris à largeur bornée. D et S ne suffisent pas à prévoir le crédit d'une nouvelle clause. Un état incrémental exact qui permet tous les ajouts détermine l'union, mais cela ne prouve pas une taille exponentielle de l'état.

Parité, moments et Gram : O=nombre de points de multiplicité impaire, B2=somme des poids des doubles. (S-O)/2 <= D <= (S-O+2B2)/4. Les égalités sont garanties respectivement si t<=2 ou t<=3. Les moments peuvent déterminer le résultat sous hypothèse sur le nombre de multiplicités distinctes. Les indicatrices ont une matrice de Gram calculable ; leur projection orthogonale donne une borne et un certificat exact sous condition (voir FONDEMENTS.md). Il ne s'agit pas de méthodes complètes. Ne pas confondre cette Gram des indicatrices avec la tentative ultérieure de représentation par mineurs principaux. Les anciens tests Gram, parité, ternaire non retrouvés restent à reproduire.

Sources : [fondements](FONDEMENTS.md), [moments](../MOMENTS_MULTIPLICITE.md), [équivalences numériques](../EQUIVALENCE_NUMERIQUE.md), [symétries](../SYMETRIES_NATIVES.md).

## 4. CAD : comprendre avant de réparer
CAD pur (comptage arborescent des doublons) choisit un arbre T de clauses, maximise le poids de ses arêtes par arbre couvrant maximal. Pour chaque affectation présente, les clauses qui la contiennent induisent une forêt à c_T(x) composantes. D_T=sum_{ij∈T}|C_i∩C_j| ; D-D_T=sum_{t(x)>0}(c_T(x)-1). Exact si et seulement si chaque intersection de deux clauses est incluse dans toutes les clauses de leur chemin. Le test est polynomial ; l'existence d'un arbre exact n'est pas universelle. Si l'arbre maximal est inexact, aucun arbre ne suffit. Le déficit est réel mais les déficits des chemins peuvent compter plusieurs fois la même rupture.

CAD-J calcule le crédit de retrait L(C)=|C∩union des autres| en restreignant les jonctions aux X de C. CAD-L exploite l'élimination de variables à largeur bornée, la propagation et le conditionnement à profondeur bornée. CAD-R combine ces méthodes avec la découpe unique en cycles. Ces outils donnent des crédits exacts quand ils terminent, mais un échec signifie inconnu. Ni la taille cumulée ni le nombre de cycles ne sont bornés universellement. Une table de portée 5 correspond à largeur d'élimination au plus 4. Les améliorations sur petits cas ne constituent pas une preuve.

Diagnostic sur les cubes monotones de largeur 2 x_u=x_v=1 pour chaque arête de G : R=I(G), nombre d'ensembles indépendants. Pour e=uv, la région privée de C_e correspond aux ensembles indépendants sur H=G-N[u]-N[v]. L(C_e)=2^(n-2)-I(H). Un graphe arbitraire peut se retrouver dans H : le calcul local peut recréer un #SAT interne. Identité vérifiée dans les expériences exhaustives sur les graphes à cinq sommets. Les graphes réguliers synthétiques de 40 sommets ont montré des noyaux résistants au compteur borné ; des contrôles groupés de même taille/degré étaient résolubles. Les jumeaux, modules pondérés, symétries et séparateurs peuvent compresser des graphes de grande largeur, sans mécanisme général démontré. Les noyaux dits autoréproducteurs sont relatifs à la méthode et à ses limites, pas une impossibilité universelle.

Sources : [CAD et résultats historiques](CAD.md), [archive](archive/README.md), [reprise initiale](REPRISE.md). Les chiffres anciens doivent être lus avec les scripts et sorties originales ; aucune validation hors échantillon ne doit être déduite d'un choix de variantes après échecs.

## 5. Reformuler les doublons : sept études
Développements et preuves détaillés : [suite/README.md](suite/README.md), scripts et JSON dans [suite/experiences](suite/experiences/).

| Piste | Résultat exact ou limite |
|---|---|
| Coefficients d'intersection | Transformée de Möbius des supports contenant une clause ; un seul coefficient peut coder #IS. |
| Conflits purs | Même si chaque intersection non vide est unique et tous ses coefficients sont +/-1, R encode tout le polynôme d'indépendance d'un graphe par lecture en base 2^k. Les répétitions ne sont donc pas la cause nécessaire de la difficulté. |
| Couvertures signées | R = couvertures paires moins impaires dans une construction à 3 symboles et 3 contraintes par variable ; équivalent à I_G(-1) du graphe biparti d'incidence à 6n+m sommets, donc à moins la caractéristique d'Euler réduite de son complexe d'indépendance. |
| Annulation symétrique | Une paire d'occurrences d'un point présent t>=2 fois reçoit 2/t ; somme exacte t-1. Le calcul d'une contribution isolée peut être #P-difficile par interpolation. |
| Rang d'incidence | D est le rang du bloc d'incidence des occurrences, somme de rangs t-1. Si les arêtes sont les colonnes, leurs dépendances forment le noyau ; les triangles l'engendrent mais ne sont pas tous indépendants. |
| Projecteur symbolique | c_i=indicatrice de C_i, a_i=c_i produit_{j<i}(1-c_j), P=diag(c)-a c^T. P(x)^2=P(x) et trace(P(x))=max(t(x)-1,0). D=sum_x trace(P(x)). Circuit partagé polynomial O(mn+m²), évaluation globale non démontrée polynomiale. |
| Projection/consensus | D=D_P+D_C-W ; deux listes sur n-1 variables, W somme des intersections croisées 0/1 après projection. Équivalent à D_P+D_F-H, H ponts fantômes, F clauses X. |
| Indépendance des branches | Le gadget 00F_i,01X^n,11G_j encode deux problèmes arbitraires F,G : D_P=D_F+S_G, D_C=D_G, W=S_G. L'origine commune des branches ne garantit pas la simplification. |
| Quantification de deux variables | Les deux configurations en damier sont les seuls défauts de commutation mixte OR/AND. Les défauts s'annulent entre orientations, mais leur nombre peut coder #SAT, même lorsque les quantifications homogènes sont constantes. |

Correction de vocabulaire : l'expression rang symbolique ne signifie pas le rang sur un corps de fractions. Il s'agit du rang point par point dans l'algèbre booléenne x²=x puis de sa somme. La construction compacte de relations indépendantes ne fournit pas leur mesure globale.

## 6. Le changement de méthode : leçons des ruptures historiques
[Étude historique et références](suite/HISTOIRE.md). Kirchhoff compte les arbres par un déterminant de taille polynomiale, avec annulation automatique des ensembles d'arêtes invalides. Edmonds utilise une caractérisation d'optimalité par absence de chemin augmentant et les contractions de fleurs ; Khachiyan change l'espace de faisabilité de la programmation linéaire ; AKS utilise une caractérisation algébrique de la primalité avec un nombre et une taille polynomiaux de vérifications. Le permanent, #P-complet, est un avertissement : écrire une somme courte ne suffit pas à la calculer. Ces exemples étaient combinatoirement immenses ou sans algorithme polynomial connu ; ils n'étaient pas tous démontrés exponentiels avant leur résolution. Chercher une caractérisation suffisante et une loi d'évaluation plutôt qu'un inventaire des objets.

## 7. Tentative de Kirchhoff : caractérisation des mineurs
Pour une famille de cubes non vides, posons p_i=|C_i|/2^n et p_J=|intersection_{i∈J} C_i|/2^n. On cherche une matrice symétrique positive semi-définie K dont chaque mineur principal K[J] a pour déterminant p_J. Conditions nécessaires et suffisantes :
- toute paire compatible doit avoir des supports valorisés disjoints ;
- le graphe d'incompatibilité doit être une union disjointe de cliques (en ajoutant l'égalité, incompatibilité transitive).

Preuve : Hadamard impose p_ij<=p_i p_j ; une paire compatible avec support partagé viole cette borne. Une incompatibilité force deux vecteurs de Gram non nuls à être colinéaires. Cette colinéarité est transitive. Les paires compatibles disjointes imposent orthogonalité. Réciproquement, assigner une direction orthogonale par clique et longueur sqrt(p_i) donne les mineurs voulus : toute sélection contenant une incompatibilité a déterminant nul ; sinon les supports sont disjoints et le déterminant vaut le produit des p_i. Cela caractérise cette représentation, pas toute réduction à un déterminant.

Exemple non représentable même par une matrice réelle 4x4 non symétrique : 111XX,11X1X,11XX1,1XX11. Toutes les clauses sont compatibles, même poids 4, sans absorption ; S=16,U=9,D=7. Normaliser les lignes par p_i, puis conjuguer par une matrice diagonale pour fixer les entrées de la première ligne hors diagonale à 1. Les mineurs d'ordre 2 imposent les produits hors diagonale, ceux d'ordre 3 contenant le premier indice imposent des équations quadratiques sur les autres entrées. Huit candidats restent, aucun ne possède simultanément les deux mineurs restants requis (voir valeurs rationnelles du JSON). La compatibilité générale viole aussi l'axiome d'échange des matroïdes (exemple 0XXXX,11XXX,X0XXX). Rien n'interdit a priori d'autres objets algébriques ou des gadgets de dimension supérieure.

Expérience enregistrée : 5000 instances, 3889 violations par corrélation positive, 125 incompatibilités non transitives parmi les restantes, 986 représentables. Ces taux dépendent du générateur.
[Script](suite/experiences/apsat_kirchhoff.py) · [Données](suite/experiences/apsat_kirchhoff.json).

## 8. Composition : séparer dimension et coût
Pour deux listes A,B, K(A,B)=D(A+B)-D(A)-D(B)=|U_A∩U_B|. Pour chaque affectation a, construire n cubes disjoints interdisant exactement toutes les affectations sauf a (préfixe identique, bit suivant opposé, reste X). Tous ont D=0,S=2^n-1. La matrice des rencontres entre ces 2^n listes vaut (2^n-2)J+I, où J est la matrice de tous les 1. Pour n>=1 elle a rang 2^n sur les réels. Donc tout résumé de r composantes composé bilinéairement exige r>=2^n (si un biais est permis, le compter comme une composante). Pour une combinaison polynomiale de degré au plus d dans les composantes d'un côté, le rang est au plus binom(r+d,d), donc cette quantité doit être >=2^n. Cela exclut r polynomial et d constant pour ce modèle.

Mais cette même matrice se calcule entrée par entrée avec K(a,b)=2^n-2+produit_i(1-a_i-b_i+2a_i b_i), O(n) opérations. Rang exponentiel n'implique pas temps exponentiel pour évaluer un coefficient. Ne pas extrapoler cette borne aux circuits non linéaires généraux.

Expérience enregistrée : 1119488 entrées de matrices, rangs modulaires exacts de 16 à 1024, 2000 paires aléatoires et 2000 fusions de témoins. Le rang réel suit de la preuve, pas uniquement des tests.
[Script](suite/experiences/apsat_caracterisation_composition.py) · [Données](suite/experiences/apsat_caracterisation_composition.json).

## 9. Factoriser l'effet, pas toutes les informations
Polynôme d'intersections F(z)=sum_{J⊆[m]} p_J produit_{j∈J} z_j, avec p_vide=1. F(-1,...,-1)=R/2^n. Pour une bipartition A,B, F se factorise intégralement sur les deux groupes si et seulement si aucun bit valorisé n'est commun aux deux groupes. Preuve : l'indépendance des paires est nécessaire (coefficient des monômes de degré 2) ; deux cubes partageant un bit sont soit incompatibles, soit positivement corrélés. La disjonction des supports est suffisante.

En revanche, la valeur finale peut se factoriser lorsque les groupes sont corrélés au niveau de leurs constituants. Exemple : A={00XXX}, B={0X0XX,1X1XX}. |U_A|=8,|U_B|=16, intersection=4, exactement le produit normalisé ; deux effets +2 et -2 s'annulent. Il existe de telles factorisations non triviales.

Obstacle à un détecteur général : pour un benchmark F sur n bits, A={0X X^n}, B={00 X^n} union {10 C_i : C_i dans F}, sur n+2 bits (espaces de lisibilité seulement). M=2^(n+2), R_A=2^(n+1), R_B=2^(n+1)+R_F, R_AB=2^n+R_F. Le défaut M R_AB-R_A R_B=2^(n+1)R_F. La reconnaissance de l'égalité est donc coNP-difficile et son calcul exact #P-difficile. On n'en déduit pas l'impossibilité de toute annulation collective.

Expérience enregistrée : 1500 instances et 51348 bipartitions non ordonnées. 544 factorisations intégrales, 11959 factorisations seulement de la valeur finale, dont 2494 avec deux unions propres non vides ; 38845 sans factorisation. 1500 vérifications du gadget.
[Script](suite/experiences/apsat_factorisation_relations.py) · [Données](suite/experiences/apsat_factorisation_relations.json).

## 10. Dernière piste : dualité des polarités
Séparer le support (graphe d'incidence clauses-variables) des bits b qui indiquent les valeurs interdites. L=nombre total d'occurrences valorisées ; v=nombre de variables utilisées. A chaque variable correspond un vecteur de longueur L égal à 1 sur toutes ses occurrences, 0 ailleurs. Ils engendrent un code linéaire C sur F_2 de dimension v ; le code dual E=C^perp est défini par la parité paire des occurrences sélectionnées pour chaque variable. Pour chaque clause de largeur k_i, w_i est la restriction du masque w à ses occurrences et q_i(0)=2^k_i-1, q_i(w_i≠0)=-1. Alors :

    R(b) = 2^(n-L) sum_{w∈E} (-1)^(b·w) produit_i q_i(w_i).

Preuve : le vecteur d'occurrences issu d'une affectation appartient à C, chacune étant comptée 2^(n-v) fois par les variables inutilisées. Une clause est satisfaite si sa restriction dans x+b est non nulle. L'indicatrice du bloc non nul a transformée de Walsh non normalisée q_i, et le produit sur des blocs disjoints a pour transformée le produit des q_i. La sommation sur C annule exactement les caractères hors E. Pour L=0 et aucune clause, R=2^n ; une clause entièrement X entraîne R=0 directement.

Deux théorèmes en résultent si toutes les clauses sont non vides :
- Symétries de translation des polarités pour toutes les polarités initiales : R(b+h)=R(b) pour tout b si et seulement si h∈C. Les coefficients sont non nuls sur tout E, donc la translation doit annuler tous ses caractères. Ce sont exactement les inversions simultanées de toutes les occurrences de chaque variable utilisée ; cela ne prétend pas caractériser toutes les symétries possibles (permutations, symétries propres à une instance).
- Rang de couplage : pour une partition des clauses en A,B, laisser varier indépendamment toutes les polarités des deux côtés. La matrice M(b_A,b_B)=R(b_A,b_B) a rang réel 2^s où s est le nombre de variables utilisées des deux côtés. La transformée de Walsh de part et d'autre donne des blocs disjoints indexés par les parités des variables partagées. Les parités internes doivent être nulles, les partagées égales entre les côtés. Chaque bloc est un produit extérieur de vecteurs de coefficients non nuls et a rang 1. Tous les 2^s blocs existent, en choisissant une occurrence de chaque variable partagée dans chaque groupe. Ainsi le rang est exact. Il ne concerne pas les résumés non linéaires.

E contient exactement 2^(L-v) éléments. L'élimination de Gauss permet une base de E mais ne calcule pas automatiquement la somme pondérée : la fonction q_i distingue le bloc nul des autres masques, ce qui n'est pas un poids linéaire. La pondération et les signes, pas la seule résolution des parités, constituent l'obstacle actuel. Cette formule est une forme de transformation de Fourier/dualité de codes ; sa nouveauté bibliographique n'est pas revendiquée.

Expériences enregistrées : 1500 structures synthétiques, 200 tables complètes, 152544 configurations de polarités, 647 tests de rang modularisés et sept témoins de rang 2^s pour s=4..10. Aucun écart signalé par le JSON ; les tests emploient des énumérations exponentielles.
[Script](suite/experiences/apsat_dualite_polarites.py) · [Données](suite/experiences/apsat_dualite_polarites.json).

## 11. Bilan : ce qui a changé
On sait construire polynomialement une description des intersections, des relations indépendantes et des parités. On sait démontrer des lois de conservation, de compensation et certaines caractérisations exactes. En revanche on ne sait toujours pas mesurer globalement le résultat sans opération potentiellement exponentielle. Une preuve de difficulté sur une contribution ou une représentation n'est pas une preuve d'impossibilité de toute méthode. Le défi est désormais une loi d'évaluation suffisante, et non une représentation complète plus compacte.

A ne pas relancer à l'identique : sommation brute des intersections, calcul séparé de chaque crédit local, signatures d'ordre constant, compression seule des relations, déterminant dont tous les mineurs sont les intersections, couplages bilinéaires de dimension polynomiale, détection universelle préalable des factorisations cachées. Les contre-exemples et conditions exactes sont documentés. Les outils restent valables comme diagnostics et sous-routines conditionnelles.

## 12. Point de départ pour la prochaine recherche et Astra
Question centrale : existe-t-il une opération algébrique uniforme qui évalue la somme pondérée sur E sans énumérer E, sans conserver tout le spectre et sans demander préalablement un comptage #P-difficile ? Une approche peut également abandonner E si elle caractérise seulement R ou D par un autre objet. Étudier l'interaction entre contraintes de parité linéaires et poids par blocs nuls/non nuls, la transformation de base, les annulations automatiques et le coût en bits. Ne pas supposer que l'élimination de Gauss, un déterminant, la largeur bornée ou le calcul d'un invariant global suffit. Exiger une preuve de conservation et un coût total polynomial, pas uniquement une petite description.

Deux missions éventuelles, non lancées :
1. Recherche indépendante : proposer une nouvelle caractérisation et un mécanisme d'évaluation, ou établir un obstacle précis. Connaître les résultats négatifs déjà obtenus pour ne pas refaire les mêmes essais.
2. Audit contradictoire : tenter de réfuter la proposition précédente par contre-exemples adversariaux, réduction de complexité, coût de construction et de calcul, croissance des entiers, cas limites. Vérifier les preuves et reproduire les tests.

Ne pas prétendre avoir résolu P=NP, FP=#P, ni démontré que la solution n'existe pas. Les études de cette synthèse n'ont pas fait l'objet d'une revue indépendante ni d'une recherche exhaustive de priorité scientifique. Les affirmations externes historiques non vérifiées dans les anciens rapports restent exclues des prémisses.

## 13. Index de conservation
- [Fondements](FONDEMENTS.md), [CAD](CAD.md), [reprise initiale](REPRISE.md)
- [Archives historiques et instructions](archive/README.md)
- [Suite : sept études](suite/README.md), [histoire du polynomial](suite/HISTOIRE.md)
- [Scripts et sorties des études récentes](suite/experiences/)
- [Point de reprise actuel et garde-fous](REPRISE_ACTUELLE.md)

Le code historique du solveur n'est pas modifié par cette consolidation. Les rapports et expériences antérieures sont conservés sans écrasement.
