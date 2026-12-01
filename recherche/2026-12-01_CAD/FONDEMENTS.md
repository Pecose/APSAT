# Fondements mathématiques et distinctions

## Univers et invariants

Un cube interdit C_i de n bits utilise 0,1,X ; X est une variable libre, pas une valeur logique supplémentaire. Son poids est 2^(nombre de X). Soit t(x) le nombre de cubes contenant x, S=sum_i |C_i|, U=|union_i C_i|, R=2^n-U. Le poids excédentaire des doublons est D=sum_x max(t(x)-1,0)=S-U ; R=2^n-S+D. Les répétitions comptent dans S et D. Toute réécriture préservant l'union conserve S-D ; elle ne conserve pas nécessairement D. Conserver les S,n originaux. Une réduction préservant uniquement le comptage exige de conserver ses facteurs et poids.

Calculer D exactement pour toutes les CNF est équivalent à #SAT. Un algorithme polynomial général de comptage impliquerait P=NP et FP=#P. Aucun résultat de ce type n'est démontré. L'absence de méthode connue n'est pas une preuve d'impossibilité. SAT demande seulement R>0, équivalent à D>S-2^n.

## Interconnexions et vrais doublons

Pour une affectation présente t fois, les paires d'occurrences sont binom(t,2), mais les doublons excédentaires sont max(t-1,0). Pour t>=1 les interconnexions excédentaires sont (t-1)(t-2)/2 ; pour t=0 elles sont nulles. En fixant un ordre quelconque sur les clauses, les seules arêtes à retenir sont celles reliant deux occurrences consécutives de la même affectation. Une arête i<j contribue exactement sur
E_ij = (C_i ∩ C_j) \ union_{i<k<j} C_k.
D=sum_{i<j}|E_ij|. Preuve : sur t occurrences triées, il y a t-1 paires consécutives. Cette identité est universelle, mais calculer le poids des E_ij reste potentiellement #P-difficile. Ne pas confondre l'identité avec un algorithme polynomial.

Une intersection peut être mixte : A=0XXXX, B=X0XXX, C=XX0XX. A∩C=0X0XX pèse 8 ; 000XX (4) est redondant par B, 010XX (4) est nécessaire. Une paire peut être entièrement nécessaire, entièrement excédentaire ou mixte. Les catégories dépendent de l'ordre. L'objet mathématique indépendant de l'ordre est D.

Les intersections d'un nombre fixé k de clauses sont calculables polynomialement : incompatibilité si deux valeurs imposées se contredisent, sinon union des positions fixées. Le nombre de sous-ensembles d'ordre k vaut binom(m,k) ; un ordre qui croît avec m peut être exponentiel. La difficulté n'est pas de calculer une intersection triple donnée.

Contre-exemple à une signature de paires : A={00XX,0X0X,X00X}, B={00XX,0X0X,0XX0}. Poids 4,4,4 et intersections doubles 2,2,2 ; triple 2 contre 1 ; D=4 contre 5. Contre-exemple aux signatures triples, 8 variables : A={X00X0XX0,X0X0X0X0,XX00XX00,XXXX0000}, B={0XX0X00X,X0X0X0X0,XX00XX00,XXXX0000}. Poids 16 chacun, doubles 4, triples 2, quadruple 2 contre 1 ; D=18 contre 17. Voir apsat_ordres_intersections.py pour construction paramétrique et test de reconstruction à largeur 3 ; les poids des intersections et leur agrégation sont deux questions distinctes. Ne pas supposer que 3-SAT général est polynomial.

## Incrémentalité et information

D(U+C)=D(U)+|C∩U|, où D(U) désigne le poids excédentaire de la liste de cubes avant ajout. Le poids D seul ne suffit pas à prévoir le prochain incrément : 0X et X0 ont le même D et S, l'ajout de 0X donne respectivement 2 et 1 doublons. Deux unions distinctes peuvent être distinguées par une suite d'interdictions unitaires : choisir une affectation sur laquelle elles diffèrent et interdire toutes les autres. Si les poids de départ sont identiques, les incréments de D ne peuvent tous coïncider. Plus généralement, un état incrémental exact comprenant les comptes initiaux et capable de traiter tous les ajouts détermine l'union. Cela ne démontre pas une borne exponentielle sur la taille de l'état ni sur le temps : les cubes de départ sont déjà une représentation compacte.

## Pistes arithmétiques, sans promesse de généralisation

Parité O=nombre de x avec t(x) impair. (S-O)/2=sum_x floor(t(x)/2) <= D, égalité si t<=2. B2=sum_{i<j}|C_i∩C_j|. D <= (S-O+2B2)/4, égalité si t<=3. Ces inégalités se prouvent point par point. Par Lucas, bit k de t = binom(t,2^k) modulo 2. La parité du polynôme indicateur de multiplicité est calculable par algèbre quadratique si largeur <=2 ; les degrés supérieurs ne sont pas couverts par cette méthode. Les essais historiques de parité ne disposent pas ici de leurs scripts originaux.

Matrice de Gram G_ij=|C_i∩C_j|, w_i=|C_i|. Une dépendance linéaire entre indicatrices se détecte via G ; supprimer les indicatrices dépendantes d'une base conserve l'union. Résoudre Gα=w donne la projection orthogonale f=sum α_i 1_{C_i} de l'indicatrice de l'union sur leur espace. w^Tα=||f||² <= U, donc D<=S-w^Tα. Certificat Q=sum_x f²(f-1)²=0 : f est 0/1 et les équations normales imposent f=1 sur l'union. Q s'obtient par intersections jusqu'à l'ordre 4, en arithmétique exacte. Il peut être non nul. Ajouter des intersections enrichit l'espace, mais peut nécessiter un nombre exponentiel de termes. Les chiffres historiques des expériences Gram restent à reproduire.

## Bases supérieures

Domaine de taille b : le X complet a poids b, le poids d'un cube produit est le produit des cardinalités de ses coordonnées ; D=S-b^n+R. En ternaire il existe 7 sous-ensembles non vides, en quaternaire 15. Regrouper deux bits en un quaternaire conserve exactement l'univers, et permet des relations locales (égalité, opposition, ensembles de trois configurations). Un masque arbitraire sur k bits demande 2^k bits : l'agrandissement des blocs déplace l'exponentialité. Quaternaire mis de côté par choix de recherche, non réfuté dans son ensemble. Les tests de conversion ternaire annoncés dans la discussion sont non archivés et à reproduire.

## Limites des assertions externes

Les annonces antérieures sur ETH, sur des publications récentes et sur la complexité pratique de leurs algorithmes n'ont pas été vérifiées dans ce commit. Ne pas les utiliser comme prémisses. L'objectif polynomial reste une question ouverte, indépendamment de ces annonces.
