# Symétries natives par translation binaire — 30 novembre 2026

Suite de [EQUIVALENCE_NUMERIQUE.md](EQUIVALENCE_NUMERIQUE.md). But : détecter une équivalence conditionnelle sans construire une signature exponentielle, puis compter les doublons D=S-2^n+R du benchmark original. Ce n'est pas une preuve de P=NP ni une revendication de nouveauté.

## Théorie
Un cube interdit est (S,t), avec S masque des positions fixées et t motif de bits à 1 inclus dans S. Regrouper les cubes de même support S ; T_S est l'ensemble de leurs motifs. Une translation v (XOR) transforme chaque cube en (S,t XOR (v AND S)). Elle préserve syntaxiquement l'ensemble des cubes si pour chaque S, T_S XOR (v AND S)=T_S.

Pour chaque support, le stabilisateur H_S est un sous-espace sur F2 (contient zéro, fermé par XOR). Choisir t0 dans T_S : chaque translation candidate doit être t XOR t0 pour un t de T_S. Tester chacune contre T_S (au plus |T_S| candidats, |T_S| tests chacun). Calculer le complément orthogonal de H_S sur S, puis réunir toutes les équations linéaires obtenues. Leur noyau V est exactement le groupe des translations préservant l'ensemble de cubes. Toutes ces opérations sont polynomiales en n et m ; la détection ne nécessite pas de parcourir 2^n affectations. Le critère syntaxique n'est pas complet pour les symétries sémantiques, car des cubes redondants peuvent masquer celles-ci.

### Interface
Pour un bord B, si e_i (un seul bit du bord) appartient à la projection de V sur B, il existe une translation v qui inverse ce bit et éventuellement des variables privées mais aucun autre bit du bord. La bijection x -> x XOR v préserve le nombre de prolongements pour toutes les valeurs des autres bits. On peut remplacer le bloc par sa restriction i=0 en laissant i libre au niveau du contexte ; ne pas multiplier par 2 si des contraintes externes fixent ce bit. Plusieurs bits unitaires indépendants peuvent être supprimés simultanément. Une projection de rang r n'autorise pas nécessairement la suppression individuelle de r bits du bord : des relations entre eux peuvent subsister.

### Réduction globale
Pour la formule entière, si V a dimension r, choisir r positions pivots dont la projection de V est bijective sur F2^r. Chaque orbite de V contient exactement un représentant ayant ces bits à zéro, puisque l'action par translation est libre. Restreindre ces positions à zéro, supprimer les cubes incompatibles, retirer les positions fixées, dédupliquer. R_original = 2^r * R_restreint. Le facteur porte sur les solutions ; conserver n et S du benchmark d'origine pour calculer D. Une variable absente est aussi une symétrie triviale. Le script garde la numérotation originale, donc les bits retirés sont libres dans la formule réduite si on l'évalue encore sur n bits ; ne pas multiplier deux fois.

Exemple : cubes 001 et 111, translation 110, R=6=2*3. Ces symétries sont connues en SAT et en algèbre ; leur intérêt ici est leur détection directe sur la représentation APSAT.

## Tests effectués
3 variables : les 4096 sous-ensembles des 12 cubes de largeur 2 ; 4080 contiennent le bit de contrôle a. 1928 ont une signature indépendante de a (y compris cas UNSAT), 1928 possèdent une translation sémantique de a accompagnée éventuellement de bits privés, 272 détectés syntaxiquement, tous réduisent le nombre de cubes.
4 variables : 55454 ensembles de 1 à 5 cubes distincts de largeur 2 parmi 24 ; 53869 contiennent a. 6859 signatures indépendantes de a, 6363 translations sémantiques, 2221 détectées syntaxiquement, toutes strictement réductrices. Aucune fausse détection ; vérification de l'égalité de la signature complète et de la translation. Le bord est (a,b), les autres bits privés. Ce ne sont pas des échantillons représentatifs d'instances réelles.

Contre-exemple à la complétude de la translation : cubes (S,t) = (5,0),(9,1),(6,0),(10,0) dans la convention bit 0 à gauche : 0X0X,1XX0,X00X,X0X0. Signature (ordre numérique des bits du bord) [1,1,2,2], aucune translation privée fixe accompagnant l'inversion de a. Les permutations privées conditionnelles ou d'autres bijections peuvent aller plus loin. Même le critère sémantique des translations n'est pas complet.

Interface de k+1 bits et deux privés x,y : pour chaque garde b_i, quatre cubes fixant (a,x,b_i) à (0,0,1) ou (1,1,1), et (x,y,b_i) à (0,0,1) ou (1,1,1). Translation a,x,y. Pour k=1000 : 1003 variables, 4000 cubes -> 3000 cubes, une dépendance de bord retirée, 10,975 ms de détection sur la machine de test ; aucune table de 2^1001 entrées. Retirer un seul membre du dernier couple casse la symétrie syntaxique (test négatif). Les temps ne comprennent pas un solveur général.

## Réduction globale sur graphe de parités
Remplacer chaque variable logique i par la parité a_i XOR x_i. Pour chaque arête ij d'un graphe, interdire que les deux parités valent 1 : quatre cubes de largeur 4. Le graphe initial est connecté si le graphe logique est connecté et sans isolés ; l'inversion simultanée de chaque paire préserve les cubes. Les k translations sont indépendantes. Fixer un bit par paire transforme les quatre cubes d'une arête en un seul cube de largeur 2. Le nombre de solutions est 2^k fois le nombre d'ensembles indépendants du graphe. Test exhaustif par affectations sur 250 graphes pseudo-aléatoires (k=2..6, 50 chacun, graine 20261130). Aucun échec.

Chaînes de k sommets : R=2^k F_(k+2), D=4(k-1)*2^(2k-4)-2^(2k)+R. k=5000 : 10000 variables, 19996 cubes -> 5000 variables, 4999 cubes ; R a 2551 chiffres, D 3014. Temps de détection et restriction 6026,053 ms ; calcul du nombre par récurrence connue de la chaîne, pas par solveur général. Les chaînes n'ont pas été choisies pour démontrer une difficulté asymptotique (elles sont tractables par largeur de frontière). Sur un graphe arbitraire, le problème résiduel de comptage des ensembles indépendants reste #P-complet. On ne supprime donc pas la difficulté générale.

## Suite
Chercher des bijections conditionnelles plus larges que les translations (permutations privées, transformations affines, simplification sémantique par absorption), et mesurer leur détection sur de vrais benchmarks. Priorité : découvrir des invariants natifs ; distinguer compression, coût de détection, coût résiduel et calcul exact de D. Ne pas confondre symétrie syntaxique suffisante et équivalence numérique nécessaire.
