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
