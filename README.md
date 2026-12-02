# Site Hypsign — hypsign.com

Site statique : du HTML, du CSS et un peu de JavaScript. Pas de WordPress, pas de base de données, rien à mettre à jour.
Hébergement gratuit sur GitHub Pages.

## Structure

```
index.html            → page d'accueil
epk/index.html        → page EPK (hypsign.com/epk/)
css/style.css         → tout le design (couleurs, polices, tailles, version mobile)
js/main.js            → menu mobile, carrousel vidéos, fenêtre vidéo
images/               → toutes les images (+ icons.svg pour les icônes réseaux)
CNAME                 → indique à GitHub le nom de domaine (hypsign.com)
```

## Modifs courantes

- **Nouvelle sortie** : dans `index.html`, section `DERNIÈRE SORTIE` → changer le titre, le lien du bouton LISTEN, et l'image de fond `images/Downfall-Banner-Website-copy.jpg` (dans `css/style.css`, bloc `.sortie`).
- **Ajouter une vidéo au carrousel** : copier une ligne `<button class="diapo" ...>` et changer l'identifiant YouTube (`data-youtube`) et la miniature.
- **Concerts** : rien à faire, le widget Bandsintown se met à jour tout seul.
- **Couleurs** : en haut de `css/style.css` (`--vert`, etc.).

## Publication

Chaque modification envoyée sur la branche `main` est mise en ligne automatiquement sur hypsign.com (GitHub Pages) en 1 à 2 minutes.

## Nouvelle sortie

Tout ce qui change à chaque sortie est regroupé :

| Élément | Où |
| --- | --- |
| Couleur des textes et icônes réseaux | `css/style.css` → `--accent` |
| Grande photo du groupe | `images/photo-groupe.jpg` |
| Sur-titre, titre, lien LISTEN | `index.html`, entre `SORTIE:DEBUT` et `SORTIE:FIN` |
| Fond du bloc sortie (généré depuis la pochette) | `images/sortie-fond.jpg` + `images/sortie-fond-mobile.jpg` |
| Clips du carrousel | `index.html`, sous le repère `CLIPS` |
| Fond texturé des sections non noires | `images/fond-texture.jpg` |

L'outil `outils/nouvelle_sortie.py` fait tout en une commande (voir l'aide : `python3 outils/nouvelle_sortie.py`).
