# Projet Tetris + Algorithme Génétique

Notre algorithme génétique est capable de jouer tout seul à Tetris ou d'analyser vos parties pour vous montrer les meilleurs coups que vous auriez pu faire. Il se base sur plusieurs heuristiques pour évaluer la grille : la hauteur totale, le nombre de trous, les lignes complétées et la rugosité (les écarts de hauteur).

**Auteurs :** Ben hamouda Taysir / Zhou ludovic

## 1. dépendances requises
Ce projet fonctionne avec Python. Pour le faire tourner sur votre machine, il vous faut :
- Python 3.8 ou supérieur
- La bibliothèque **Pygame** (pour l'affichage du jeu)
- La bibliothèque **Matplotlib** (pour générer le graphique d'entraînement)

Pour installer les dépendances nécessaires, tapez dans votre terminal :
pip install pygame matplotlib
*(sur Linux ou macOS : `pip3 install pygame matplotlib`)*.

## 2. Lancer le jeu
Ouvrez un terminal à la racine du dossier du projet, et lancez la commande suivante :
python main.py

### pour jouer
Au lancement, un menu s'affiche avec :

- **JOUER :** c'est à vous de jouer.
  - `Flèches Droite / Gauche` : déplacer la pièce
  - `Flèche Haut` : Tourner la pièce
  - `Flèche Bas` : Accélérer la descente
  - `Espace` : faire tomber la pièce d'un coup (Hard Drop)

- **IA DEMO :** regardez l'algo jouer à votre place en utilisant ses meilleurs gènes (poids optimisés).

- **ANALYSE :** elle apparait quand vous perdez. Elle vous permet de revivre votre partie coup par coup. Sur chaque mouvement, le jeu compare ce que vous avez fait avec le coup optimal calculé par l'algo, avec un score un score de différence et des explications.


## 3. entraîner l'algo (génétique)
Si vous souhaitez relancer l'apprentissage de zéro ou continuer d'entraîner l'algo pour améliorer ses performances lancez :
python train_ai.py

### Fonctionnalités de l'entraînement :
- **selection/ mutation :** L'algorithme fait jouer une population d'IA, sélectionne les meilleures, croise leurs "gènes" (poids) et applique des mutations pour trouver la stratégie optimale.
- **sauvegarde automatique :** Le meilleur profil est sauvegardé en continu dans un fichier `ai_save.json`. Si vous coupez le script, il reprendra l'entraînement là où il s'est arrêté.
- **graphique :** A la fin de l'entraînement (ou Ctrl+C), un fichier evolution_ia.jpg est généré. Il retrace la courbe d'apprentissage de l'algo (évolution du meilleur score et du score moyen de la population par génération).