# Archive des expériences CAD

Les 8 blocs binaires forment, dans l'ordre part00 à part07, une archive tar.xz de 23336 octets. Chaque bloc a été vérifié par son SHA Git lors du transfert. SHA-256 de l'archive entière : d8e830463ec3f5fc2f02449d04334026c2d91d37246f2a4cd715a96d23019d0b.

Depuis ce répertoire, exécuter `python reconstruire.py` pour reconstruire l'archive, vérifier son intégrité et extraire les 35 fichiers distincts dans `sources/`. Python 3 standard, aucune dépendance pour l'extraction. Les scripts expérimentaux eux-mêmes peuvent nécessiter NetworkX et d'autres dépendances. Les données sont conservées telles quelles, sans réexécution.

L'archive déduplique uniquement les fichiers strictement identiques présents dans plusieurs ZIP de la discussion. Elle contient tous les scripts et résultats retrouvés dans les 7 ZIP et les 5 fichiers autonomes disponibles. Certaines expériences historiques citées dans le carnet n'ont pas de fichier retrouvé et restent à reproduire.
