#!/usr/bin/env python3
"""
HYPSIGN — outil « nouvelle sortie »
====================================
Met à jour le site pour une sortie, en une commande. Chaque option est facultative :
on ne change que ce qu'on donne.

Exemple complet :
  python3 outils/nouvelle_sortie.py \
      --couleur "#C8A2FF" \
      --photo ~/Desktop/photo-groupe.jpg \
      --sur-titre "THE NEW SINGLE" --titre "MON TITRE" --lien "https://hyperfollow.com/xxx" \
      --pochette ~/Desktop/pochette-3000.jpg \
      --clip "https://youtu.be/XXXXXXXXXXX" --miniature ~/Desktop/miniature.jpg \
      --fond ~/Desktop/texture.jpg

Ce que fait chaque option :
  --couleur     couleur des textes (menu, titres, contacts) et des icônes réseaux → css/style.css
  --photo       grande photo du groupe sous l'en-tête                → images/photo-groupe.jpg
  --sur-titre / --titre / --lien   bloc « dernière sortie »          → index.html
  --pochette    pochette CARRÉE → fond large flouté pour ordinateur  → images/sortie-fond.jpg
                                 + fond carré pour téléphone         → images/sortie-fond-mobile.jpg
  --clip        lien YouTube : ajouté en 1re position du carrousel
  --miniature   miniature du clip (sinon celle de YouTube)           → images/clips/<id>.jpg
  --titre-clip  nom du clip (facultatif, sinon le titre de la sortie)
  --fond        fond texturé des sections non noires                 → images/fond-texture.jpg
"""
import argparse, html, re, sys
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

RACINE = Path(__file__).resolve().parent.parent
IMG = RACINE / "images"
QUALITE = dict(format="JPEG", quality=82, optimize=True, progressive=True)


def ouvrir(chemin):
    im = Image.open(Path(chemin).expanduser())
    im = ImageOps.exif_transpose(im)          # respecte l'orientation des photos de téléphone
    return im.convert("RGB")


def recadrer(im, largeur, hauteur):
    """Recadre au centre et redimensionne exactement à largeur × hauteur."""
    return ImageOps.fit(im, (largeur, hauteur), Image.LANCZOS, centering=(0.5, 0.5))


# ---------- couleur ----------
def couleur(hexa):
    hexa = hexa.strip().lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", hexa):
        sys.exit(f"Couleur invalide : #{hexa} (attendu : #RRGGBB)")
    r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4))
    # version plus sombre pour le survol : même teinte, mélangée à 50 % de noir
    fonce = "#{:02x}{:02x}{:02x}".format(*(round(x * 255 * 0.5) for x in (r, g, b)))
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if lum < 0.12:
        print(f"  ⚠️  #{hexa} est très sombre : les textes seront peu lisibles sur les fonds noirs.")
    css = RACINE / "css/style.css"
    s = css.read_text()
    s = re.sub(r"--accent: #[0-9a-fA-F]{6};", f"--accent: #{hexa.lower()};", s)
    s = re.sub(r"--accent-fonce: #[0-9a-fA-F]{6};", f"--accent-fonce: {fonce};", s)
    css.write_text(s)
    print(f"✔ couleur #{hexa.lower()} (survol {fonce})")


# ---------- photo du groupe ----------
def photo(chemin):
    im = ouvrir(chemin)
    if im.width > 1920:
        im = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS)
    im.save(IMG / "photo-groupe.jpg", **QUALITE)
    print(f"✔ photo du groupe ({im.width}×{im.height})")


# ---------- bloc sortie ----------
def bloc_sortie(sur_titre, titre, lien):
    index = RACINE / "index.html"
    s = index.read_text()
    m = re.search(r"<!-- SORTIE:DEBUT -->.*?<!-- SORTIE:FIN -->", s, re.S)
    if not m:
        sys.exit("Repères SORTIE introuvables dans index.html")
    ancien = m.group(0)
    garder = lambda motif, defaut: (re.search(motif, ancien, re.S).group(1) if re.search(motif, ancien, re.S) else defaut)
    sur_titre = html.escape(sur_titre) if sur_titre else garder(r'class="sur-titre">(.*?)</p>', "THE LATEST SINGLE")
    titre = html.escape(titre) if titre else garder(r"<h2>(.*?)</h2>", "")
    lien = html.escape(lien, quote=True) if lien else garder(r'href="(.*?)"', "#")
    nouveau = f"""<!-- SORTIE:DEBUT -->
    <section class="sortie">
      <p class="sur-titre">{sur_titre}</p>
      <h2>{titre}</h2>
      <a class="bouton-blanc" href="{lien}" target="_blank" rel="noopener">LISTEN</a>
    </section>
    <!-- SORTIE:FIN -->"""
    index.write_text(s.replace(ancien, nouveau))
    print(f"✔ bloc sortie : {html.unescape(sur_titre)} / {html.unescape(titre)} → {html.unescape(lien)}")


def pochette(chemin):
    im = ouvrir(chemin)
    if abs(im.width - im.height) > im.width * 0.02:
        print(f"  ⚠️  la pochette n'est pas carrée ({im.width}×{im.height}) : je la recadre au centre.")
    carre = recadrer(im, 1500, 1500)
    # Ordinateur : pochette agrandie à toute la largeur, floutée et assombrie pour que le texte reste lisible
    large = recadrer(carre, 1920, 780).filter(ImageFilter.GaussianBlur(28))
    large = ImageEnhance.Brightness(large).enhance(0.55)
    large.save(IMG / "sortie-fond.jpg", **QUALITE)
    # Téléphone : pochette carrée entière, légèrement floutée et assombrie
    mobile = carre.resize((900, 900), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
    mobile = ImageEnhance.Brightness(mobile).enhance(0.6)
    mobile.save(IMG / "sortie-fond-mobile.jpg", **QUALITE)
    print("✔ fonds de la sortie (ordinateur 1920×780 + téléphone 900×900)")


# ---------- clip ----------
def id_youtube(url):
    m = re.search(r"(?:youtu\.be/|v=|/embed/|/shorts/)([A-Za-z0-9_-]{11})", url)
    if not m:
        sys.exit(f"Lien YouTube non reconnu : {url}")
    return m.group(1)


def clip(url, miniature, titre):
    vid = id_youtube(url)
    if miniature:
        (IMG / "clips").mkdir(exist_ok=True)
        recadrer(ouvrir(miniature), 1280, 720).save(IMG / "clips" / f"{vid}.jpg", **QUALITE)
        fond = f"images/clips/{vid}.jpg"
    else:
        fond = f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg"
    index = RACINE / "index.html"
    s = index.read_text()
    if f'data-youtube="{vid}"' in s:
        print(f"  ℹ️  le clip {vid} est déjà dans le carrousel, je ne l'ajoute pas une 2e fois.")
        return
    repere = "<!-- CLIPS: les nouveaux clips s'ajoutent ici, en premier -->"
    label = html.escape(titre or "Clip", quote=True)
    ligne = f"""{repere}
            <button class="diapo" data-youtube="{vid}" style="background-image:url('{fond}')" aria-label="{label}"></button>"""
    index.write_text(s.replace(repere, ligne, 1))
    print(f"✔ clip {vid} ajouté en 1re position du carrousel")


# ---------- fond texturé ----------
def fond(chemin):
    im = ouvrir(chemin)
    if im.width > 1920:
        im = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS)
    im.save(IMG / "fond-texture.jpg", **QUALITE)
    print("✔ fond texturé des sections")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Met à jour hypsign.com pour une nouvelle sortie.")
    p.add_argument("--couleur"); p.add_argument("--photo")
    p.add_argument("--sur-titre"); p.add_argument("--titre"); p.add_argument("--lien")
    p.add_argument("--pochette"); p.add_argument("--clip"); p.add_argument("--miniature")
    p.add_argument("--fond"); p.add_argument("--titre-clip", help="nom du clip (accessibilité), facultatif")
    a = p.parse_args()
    if not any(vars(a).values()):
        p.print_help(); sys.exit(0)
    if a.couleur: couleur(a.couleur)
    if a.photo: photo(a.photo)
    if a.sur_titre or a.titre or a.lien: bloc_sortie(a.sur_titre, a.titre, a.lien)
    if a.pochette: pochette(a.pochette)
    if a.clip: clip(a.clip, a.miniature, a.titre_clip or a.titre)
    elif a.miniature: sys.exit("--miniature sans --clip : donne aussi le lien du clip.")
    if a.fond: fond(a.fond)
    print("Terminé. Vérifier le rendu, puis publier (git commit + push).")
