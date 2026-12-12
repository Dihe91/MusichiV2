# Musichi V2

Musichi + Ytb by Musichi réunis : tes fichiers audio et YouTube dans une seule app, avec la direction artistique de Musichi (aura de couleurs tirée de chaque pochette, carte à glisser, forme d'onde).

## Bibliothèque

| Onglet | Contenu |
|---|---|
| Tout | Fichiers + titres YouTube enregistrés, du plus récent au plus ancien |
| Mes fichiers | Fichiers importés depuis le téléphone (marchent sans internet) |
| YouTube | Titres YouTube enregistrés (♥, ajout à une playlist ou ••• › Enregistrer) |
| Écoutés | Historique, fichiers et YouTube mélangés |
| ♥ Favoris | Favoris des deux sources (badge rouge = YouTube) |
| À suivre | File d'attente |
| Playlists | Peuvent mélanger fichiers et YouTube |

La recherche cherche d'abord dans ta bibliothèque, puis sur YouTube (clé API dans les réglages). Coller un lien YouTube propose de lire le titre ou d'importer la playlist.

## Reprise des données

Au premier lancement, les favoris, playlists, écoutes et réglages de MusichiYtb2 sont repris automatiquement (même site `dihe91.github.io`). Les fichiers de l'ancienne Musichi (artifact Claude) sont stockés ailleurs : il faut les réimporter une fois.

## Mise en ligne

Settings → Pages → Deploy from a branch → `main` / `(root)`. L'app sera sur `https://dihe91.github.io/MusichiV2/`. Sur iPhone : Safari → Partager → Sur l'écran d'accueil.

## Limites imposées par YouTube

- La lecture YouTube s'arrête quand l'écran est verrouillé (astuce dans les réglages). Les fichiers continuent normalement.
- Musichi affiche la pochette à la place de la vidéo, ce qui va contre les règles de YouTube.
- Certaines vidéos refusent la lecture intégrée : Musichi passe au titre suivant.

## Hors ligne et sauvegarde

- `sw.js` garde une copie de l'app sur le téléphone : elle s'ouvre sans internet. Avec du réseau, la page est rechargée normalement, donc les mises à jour arrivent toujours.
- Réglages › Sauvegarde crée un fichier `.musichi` (léger, ou complet avec l'audio) et sait le restaurer sans doublons.

## Intro de lancement

`intro.mp4` (3 s, 1080×1080) : animation rendue avec Blender (`intro-src/blender_scene.py`, police Unbounded) et bruitage « ta-dum » composé en Python (`intro-src/ta-dum_son.py`). iOS n'autorise le son qu'après un toucher : si le son est refusé, l'app affiche « Touche pour entrer ». Réglages › Lecture › Intro au lancement : avec son, sans son ou désactivée.
