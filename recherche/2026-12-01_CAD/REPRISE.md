# Point de reprise

Décision de Cédric : viser un algorithme polynomial général, ne pas se contenter d'accélérer l'exponentiel. Ne pas ajouter de nouvelles rustines à CAD avant d'avoir expliqué la structure de son échec. La base 4 est suspendue ; la clé recherchée est une compréhension nouvelle des doublons.

Questions ouvertes :
1. La distinction universelle entre occurrences excédentaires et interconnexions excédentaires est connue (voir FONDEMENTS). Peut-on représenter la formation des secondes sans développer les affectations, sans reconstruire un SAT interne et sans énumérer toutes les combinaisons ?
2. Un X représente déjà exponentiellement de points, avec un poids calculable. Les relations entre intersections possèdent-elles une compression naturelle universelle ? Chercher une loi, pas un masque de taille exponentielle.
3. Étudier la naissance, la conservation et l'annulation des doublons sous changements d'écriture. S-D est invariant mais n'est pas en soi une méthode de calcul.
4. Distinguer une information disponible polynomialement (la formule, les poids d'une intersection donnée) de son agrégation. Un nombre constant de niveaux de poids d'intersection ne suffit pas en SAT de largeur arbitraire. Trouver un invariant plus riche, ou un contre-exemple.
5. Conserver CAD comme outil de diagnostic : rupture, ordre de jonction, remplissage, SAT interne, noyau autoréproducteur. Ne pas extrapoler les réussites des petites instances. Si une propriété n'est vraie que sous hypothèses de structure, elle n'est pas la solution recherchée.
6. Reprendre à la main des exemples à 4 ou 5 variables et plus, avec clauses de largeur variée, puis générer des contre-exemples. Prouver toute identité candidate, examiner son coût en bits et en opérations. Une seule réfutation suffit à rejeter une prétention universelle.

Règle de rigueur : distinguer vrai pour tous les benchmarks, vrai sous conditions, conjecture, résultat négatif et mesure empirique. Une preuve d'incomplétude d'un compteur borné n'est pas une preuve d'impossibilité du comptage polynomial. Ni P=NP ni FP=#P ne sont revendiqués.
