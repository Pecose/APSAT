# Moments de multiplicité et comptage exact des doublons — 30 novembre 2026

Suite du carnet APSAT. Cette étape privilégie une propriété intrinsèque de la multiplicité plutôt que la recherche de permutations conditionnelles annoncée précédemment. Les permutations restent à explorer.

## Définitions et théorème

Pour les cubes interdits C_i (répétitions incluses), t(x) est le nombre de cubes contenant x. S = somme_x t(x), U = nombre de x tels que t(x)>0, D=S-U, R=2^n-U. On veut D sans connaître l'identité des doublons.

Moment binomial B_j = somme_x binom(t(x),j) = somme des poids des intersections de j clauses distinctes par leurs indices. B_0=2^n. Moment ordinaire P_j = somme_x t(x)^j, P_0=2^n. Pour j>=1, P_j = somme_{i=1}^j i! Stirling(j,i) B_i. P_1=S. Un nombre fixé de moments se calcule en temps polynomial en la taille de la formule (degré potentiellement élevé), sans énumérer les affectations. Les intersections incompatibles sont éliminées. Les clauses identiques sont regroupées avec leur multiplicité, sans perdre leurs contributions.

**Cas d'un seul niveau positif.** Si P_1>0, Cauchy-Schwarz implique P_1 P_3 >= P_2^2, avec égalité si et seulement si toutes les multiplicités positives sont identiques. Si égalité, U=P_1^2/P_2 et D=P_1-P_1^2/P_2. Ne pas supposer cette égalité sans vérification.

**Cas de k niveaux positifs distincts, inconnus a priori.** Former la matrice H_ij=P_(i+j+1), i,j=0..k-1, et résoudre H a = -[P_(k+1),...,P_(2k)]. Le polynôme monique q(t)=t^k+sum_(j<k) a_j t^j est candidat. Certifier exactement Q=sum_(i,j=0..k) q_i q_j P_(i+j+1)=0. En effet Q=sum_x t(x) q(t(x))^2, somme de termes non négatifs ; Q=0 force q(t(x))=0 pour tout point couvert. Si q_0 est non nul, alors U= -sum_(j=1..k) q_j P_j / q_0. Aucun calcul des racines ni de l'histogramme nécessaire. On peut essayer k=1,2,...,K. Si le nombre de valeurs positives distinctes vaut exactement k, H est définie positive (Vandermonde pondérée) et le produit des k facteurs (t-r) fournit la solution certifiée. Si ce nombre est supérieur à k, aucune certification n'est possible. Si P_1=0, U=0 directement. Le code expérimental calcule d'avance jusqu'à 2K+1 moments ; une implémentation adaptative pourrait éviter les ordres inutiles.

Complexité : pour K fixé, au plus O(m^(2K+1)) sous-ensembles de clauses, opérations sur masques et grands entiers. La complexité est polynomiale pour une borne constante sur le nombre de niveaux positifs, pas en général ; elle peut être prohibitive même pour K=1. Le nombre de visites compatibles rapporté ne comprend pas les tentatives incompatibles. La méthode exacte renvoie un échec de certification et non une approximation en cas de spectre trop large.

Ce cadre relève des moments binomiaux et du problème des moments discrets, ainsi que des matrices de Hankel/Prony. Pas de revendication de nouveauté : https://encyclopediaofmath.org/index.php?title=Inclusion-exclusion_formula ; https://arxiv.org/abs/2505.12243 .

## Expériences réellement exécutées

Python 3.13.5, graine 20261130. Le script compare chaque moment au calcul exhaustif sur les petites dimensions, puis vérifie que la certification réussit exactement lorsque le nombre de niveaux positifs <=3. 4096 sous-ensembles des 12 cubes de largeur 2 à 3 variables, et 2000 formules de largeur 3 à 4 variables, tirages avec remise. Total 6096 ; aucun échec des assertions. Cas vide inclus. À 3 variables, la multiplicité ne peut dépasser 3 dans cette classe sans répétition, ce qui explique la certification systématique.

4 variables, 500 instances par nombre de clauses : 4 -> 500 certifiées ; 8 -> 466 ; 12 -> 219 ; 24 -> 1. Ne pas extrapoler ces taux à des benchmarks industriels. La méthode ne calcule jamais l'histogramme dans le solveur ; l'oracle le calcule uniquement pour vérifier.

Test répété : trois cubes fixant trois bits distincts à 1, chacun répété 1000 fois, n=10000. Les niveaux positifs sont 1000,2000,3000. 7 intersections de groupes compatibles, D à 3014 chiffres, calcul en 0,648 ms. Exemple très favorable avec seulement 3 cubes distincts et 9997 variables libres, pas une performance de solveur général.

Test connecté, sans doublons de clauses et sans aucune fusion binaire APSAT directe : reprendre la partition bloquée 000,01X,111,1X0,X01, la répéter sur des triplets de variables privées, avec un bit central commun fixé à 1. Chaque bloc partitionne exactement la moitié de l'univers. Pour k blocs, t(x)=k si le centre vaut 1 et 0 sinon. D=(k-1)*2^(3k). Le programme ne reçoit pas cette propriété et la certifie par les trois premiers moments. À 121 variables, 200 clauses distinctes (40 blocs), 1 254 700 intersections compatibles de taille au plus 3, 763,131 ms. Les cubes originaux sont volontairement construits pour posséder cette propriété. Ce cas est intéressant car les fusions binaires seules sont bloquées, mais une fusion collective ou la décomposition conditionnelle peuvent aussi le résoudre.

## Contre-exemple général aux signatures de moments tronquées

Pour tout q>=1, sur 2^q points, construire deux distributions de multiplicité : A contient binom(q+1,t) points de multiplicité t pour t pair, B le même coefficient pour t impair. Chacune a 2^q points. Les moments ordinaires jusqu'à l'ordre q coïncident, car somme_t (-1)^t binom(q+1,t)t^j=0 pour j<=q (différences finies). A a exactement un point à zéro, B aucun. Donc même signature de moments tronquée, mais R différent d'une unité. Réalisable comme benchmark APSAT en répétant chaque cube entièrement fixé t fois. Tests q=2,3,5,7. Pour q=3, P_0..P_3=(8,16,40,112), U_A=7 et U_B=8, D_A=9 et D_B=8. Les moments binomiaux de même ordre coïncident aussi.

Conclusion : aucun nombre constant de moments agrégés ne détermine D pour tous les benchmarks. Les distributions construites utilisent des clauses répétées ; ce résultat n'exclut pas une autre méthode exploitant leurs détails structurels. Autre échec de certification à K=3 : n cubes unitaires indépendants (t varie de 0 à n), même si leur comptage est trivial autrement.

## Pistes suivantes

1. Chercher une formule de moments locaux conditionnels, ou des signatures conjointes tenant compte des variables partagées, sans multiplier les sous-ensembles.
2. Exploiter les bornes de Bonferroni et le problème discret des moments : peut-on obtenir des bornes entières qui se rejoignent avant certification du spectre ? Distinguer preuve exacte et approximation.
3. Étudier une famille de transformations qui conserve D (ou R en conservant S,n initiaux) mais réduit le nombre de niveaux de multiplicité. Attention, supprimer des cubes redondants change S et t, mais pas R.
4. Reprendre la piste de permutations conditionnelles et la vérification de l'égalité des signatures sans construire leurs tables.
5. Tester des instances réelles et comparer les coûts aux algorithmes antérieurs. Aucune preuve de P=NP ou FP=#P, aucune revendication de méthode polynomiale générale.
