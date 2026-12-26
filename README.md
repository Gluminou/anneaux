# Anneaux dans l'eau

Petit jeu d'adresse, façon jouet à eau : deux boutons, deux jets, six anneaux à enfiler.

Page : https://gluminou.github.io/anneaux/

## Accès

Le jeu ne s'ouvre qu'avec le lien complet, code compris. Le code est la partie après `#` : le navigateur ne l'envoie jamais au serveur. Sans lui, la page n'affiche qu'un écran qui le demande.

La photo de fond n'est ici que chiffrée (`photo.enc`, AES-GCM). La photo en clair et le code ne doivent jamais être commités.

C'est une exception au système commun de Gluminou/app-common (clé GitHub par personne et dépôt privé de données) : des amis sans compte GitHub doivent pouvoir jouer. Le meilleur temps reste donc sur chaque appareil, sans synchronisation.

## Changer la photo ou le code

```
node tools/photo.mjs photo.jpg          # nouveau code : les anciens liens ne marchent plus
node tools/photo.mjs photo.jpg <code>   # même code, nouvelle photo
```

La photo doit être au format 1080 x 1320. Le contour de la tige (`TIGE` dans `index.html`) suit cette photo. L'historique git garde l'ancienne version chiffrée, lisible par ceux qui ont l'ancien code.

## Musique

*L'Entrée des gladiateurs* de Julius Fučík (1897, domaine public), jouée par `tools/musique.py` à partir de la banque de sons libre TimGM6mb. Un bouton du jeu la coupe. Pour la refaire : `python3 tools/musique.py TimGM6mb.sf2`.

## Publier une version

```
node tools/release.mjs patch "Ce qui a changé"
```

## Vérification automatique

À chaque push, GitHub Actions vérifie la syntaxe, la version, le chargement de la page, les fichiers manquants et l'absence de photo en clair. En local : `node .github/verify.mjs .` (Node 22 et Playwright).
