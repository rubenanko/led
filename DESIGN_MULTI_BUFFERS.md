# Conception du Système de Multi-Buffers pour `led`

## Objectif
Permettre à l'utilisateur de basculer entre le buffer principal (édition de fichier) et N buffers alternatifs indépendants. Ces buffers peuvent être utilisés pour saisir des commandes ou du texte temporaire sans affecter le fichier ouvert.

## Changements Structurels

### 1. État Global (`globals.py`)
Nous allons introduire une structure pour stocker l'état de chaque buffer.
- `GLOBALS["BUFFERS"]`: Une liste d'objets (dictionnaires) contenant l'état complet d'un buffer.
- `GLOBALS["CURRENT_BUFFER_INDEX"]`: L'index du buffer actuellement affiché.

Chaque objet buffer contiendra :
- `BUFFER` (les lignes)
- `LINE_INDEX`, `COLUMN_INDEX` (liste des longueurs de lignes)
- `LINE_BUFFER_LEFT`, `LINE_BUFFER_RIGHT`
- `FILENAME`
- `LEXER`
- `IS_FILE_SAVED`
- `TYPE`: `"FILE"` ou `"SCRATCH"`

### 2. Gestion des Événements (`base_events.py`)
- Ajout de `switch_buffer(direction)` : Sauvegarde l'état actuel dans `GLOBALS["BUFFERS"][current]` et charge `GLOBALS["BUFFERS"][new]`.
- Nouveaux raccourcis clavier :
    - `CTRL_B` : Créer/Basculer vers le buffer suivant.
    - `CTRL_G` : Revenir au buffer principal (index 0).
    - `CTRL_E` : (Dans un buffer alternatif) Exécuter le contenu comme une commande shell ou commande led.

### 3. Interface Utilisateur (`ui.py`)
- Mise à jour du bandeau supérieur pour afficher l'index du buffer actuel (ex: `[1/3]`) et son type.
- Si le buffer est de type `"SCRATCH"`, afficher un indicateur visuel différent.

### 4. Exécution de Commandes
- Un nouveau module ou une fonction dans `base_events.py` pour traiter le contenu d'un buffer alternatif.

## Flux de Travail
1. Modifier `globals.py` pour initialiser la liste des buffers.
2. Créer une fonction de synchronisation dans `base_events.py`.
3. Intercepter les touches de basculement.
4. Adapter `ui.py`.
5. Implémenter la logique d'exécution.
