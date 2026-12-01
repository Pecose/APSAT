# APSAT : reprise actuelle (1 décembre 2026)

Lire d'abord [SYNTHESE_GENERALE.md](SYNTHESE_GENERALE.md). Les anciennes pistes et leurs limites sont archivées, les scripts récents sont dans suite/experiences/.

Objectif : exactitude pour tout benchmark, coût polynomial en opérations et en bits. D=S-2^n+R, donc exactitude de D équivalente à #SAT. Aucun algorithme général polynomial n'est démontré.

## Dernier état
L=nombre de littéraux valorisés (occurrences), v=nombre de variables utilisées, E=code dual des répétitions de chaque variable, parité paire sur ses occurrences. Pour les polarités b et les blocs w_i par clause :
R(b)=2^(n-L) sum_{w∈E} (-1)^(b·w) produit_i q_i(w_i), avec q_i(0)=2^k_i-1, q_i(w_i≠0)=-1.
Une clause vide au sens logique (cube entièrement X) impose R=0. Sans clause R=2^n.
La base de E est calculable polynomialement ; E possède 2^(L-v) mots. Les coefficients sont non nuls pour tout w de E si aucune clause n'est vide. La symétrie de translation exacte est E^perp. Le rang de la table des polarités à travers une coupure vaut 2^s pour s variables partagées (mêmes hypothèses). Cela exclut certains résumés linéaires, pas des circuits non linéaires.

## Question suivante
Peut-on évaluer globalement le poids signé de ce système de parité sans développer les mots, ou construire un autre objet dont seule la valeur finale coïncide ? Examiner d'abord ce que la pondération par blocs nuls/non nuls ajoute à l'algèbre linéaire. Ne pas appeler un compteur #SAT interne comme si c'était une opération élémentaire. Le modèle général doit inclure les conflits purs, les cubes compatibles de même poids, les graphes monotones entremêlés, les répétitions, les clauses vides et les variables inutilisées.

Astra : deux prompts potentiels, découverte indépendante puis audit contradictoire. Pas de mission lancée dans cette consolidation. Ne pas consacrer ces prompts à l'optimisation d'une somme exponentielle sans justification d'une voie nouvelle. Fournir l'index des résultats, les contraintes de complexité et les contre-exemples.

## Rigueur
- Distinguer identité, caractérisation, algorithme et preuve de complexité.
- Pour chaque proposition : preuve point par point, coût de construction, nombre et coût des opérations, taille des nombres ; tests adversariaux et oracle indépendant.
- Les expérimentations antérieures n'ont pas été réexécutées pour la synthèse. Ne pas déduire une garantie universelle des taux observés. Pas de revendication de priorité scientifique.
- Une réduction #P-difficile n'est pas une impossibilité inconditionnelle. L'échec d'une méthode ne ferme que la méthode ou le raccourci défini.
