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
  --couleur-secondaire  ex. la couleur de la pochette : bouton LISTEN + survol du menu et des liens
  --photo       grande photo du groupe sous l'en-tête                → images/photo-groupe.jpg
  --photo-centrage  où recadrer une photo trop haute : 0 = haut, 0.5 = milieu (défaut 0.4)
  --sur-titre / --titre / --lien   bloc « dernière sortie »          → index.html
  --pochette    pochette CARRÉE → affichée nette au centre du bloc  → images/sortie-pochette.jpg
                                 + fond large flouté pour ordinateur → images/sortie-fond.jpg
                                 + fond carré pour téléphone         → images/sortie-fond-mobile.jpg
  --mode-sortie auto (défaut) / clair / sombre : couleur du texte selon la pochette
  --clip        lien YouTube : ajouté en 1re position du carrousel
  --miniature   miniature du clip (sinon celle de YouTube)           → images/clips/<id>.jpg
  --position-clip  place du clip dans le carrousel (1 = premier, par défaut)
  --titre-clip  nom du clip (facultatif, sinon le titre de la sortie)
  --fond        fond texturé des sections non noires                 → images/fond-texture.jpg
                + version plus foncée pour l'en-tête                 → images/entete-fond.jpg
"""
import argparse, html, re, sys
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageStat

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


def couleur_secondaire(hexa):
    """Couleur secondaire (souvent celle de la pochette) : bouton LISTEN + survol du menu et des liens."""
    hexa = hexa.strip().lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", hexa):
        sys.exit(f"Couleur invalide : #{hexa} (attendu : #RRGGBB)")
    r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4))
    texte = "#000" if 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.5 else "#fff"
    css = RACINE / "css/style.css"
    s = css.read_text()
    s = re.sub(r"--accent-fonce: #[0-9a-fA-F]{6};", f"--accent-fonce: #{hexa.lower()};", s)
    s = re.sub(r"--sortie-bouton-fond: [^;]+;", f"--sortie-bouton-fond: #{hexa.lower()};", s)
    s = re.sub(r"--sortie-bouton-texte: [^;]+;", f"--sortie-bouton-texte: {texte};", s)
    css.write_text(s)
    print(f"✔ couleur secondaire #{hexa.lower()} (bouton LISTEN + survols)")


# ---------- photo du groupe ----------
def photo(chemin, centrage):
    """Recadre la photo au format de la bande du site (1425:778).
    centrage = hauteur du recadrage : 0 = garde le haut de la photo, 0.5 = le milieu, 1 = le bas."""
    im = ouvrir(chemin)
    larg = min(im.width, 1920)
    haut = round(larg * 778 / 1425)
    im = ImageOps.fit(im, (larg, haut), Image.LANCZOS, centering=(0.5, centrage))
    im.save(IMG / "photo-groupe.jpg", **QUALITE)
    print(f"✔ photo du groupe ({im.width}×{im.height}, recadrage vertical {centrage})")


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
    titre = html.escape(titre) if titre else garder(r"<h2[^>]*>(.*?)</h2>", "")
    lien = html.escape(lien, quote=True) if lien else garder(r'class="bouton-blanc" href="(.*?)"', "#")
    nouveau = f"""<!-- SORTIE:DEBUT -->
    <section class="sortie">
      <p class="sur-titre">{sur_titre}</p>
      <h2 class="invisible">{titre}</h2>
      <a href="{lien}" target="_blank" rel="noopener"><img class="pochette" src="images/sortie-pochette.jpg" width="1000" height="1000" alt="{titre}"></a>
      <a class="bouton-blanc" href="{lien}" target="_blank" rel="noopener">LISTEN</a>
    </section>
    <!-- SORTIE:FIN -->"""
    index.write_text(s.replace(ancien, nouveau))
    print(f"✔ bloc sortie : {html.unescape(sur_titre)} / {html.unescape(titre)} → {html.unescape(lien)}")


def couleurs_sortie(texte, bouton_fond, bouton_texte):
    css = RACINE / "css/style.css"
    s = css.read_text()
    s = re.sub(r"--sortie-texte: [^;]+;", f"--sortie-texte: {texte};", s)
    s = re.sub(r"--sortie-bouton-fond: [^;]+;", f"--sortie-bouton-fond: {bouton_fond};", s)
    s = re.sub(r"--sortie-bouton-texte: [^;]+;", f"--sortie-bouton-texte: {bouton_texte};", s)
    css.write_text(s)


def pochette(chemin, mode):
    im = ouvrir(chemin)
    if abs(im.width - im.height) > im.width * 0.02:
        print(f"  ⚠️  la pochette n'est pas carrée ({im.width}×{im.height}) : je la recadre au centre.")
    carre = recadrer(im, 1500, 1500)
    if mode == "auto":   # luminosité moyenne de la pochette : claire → texte foncé, sinon texte blanc
        lum = ImageStat.Stat(carre.convert("L")).mean[0] / 255
        mode = "clair" if lum > 0.6 else "sombre"
    large = recadrer(carre, 1920, 780).filter(ImageFilter.GaussianBlur(28))
    mobile = carre.resize((900, 900), Image.LANCZOS)
    if mode == "clair":
        # Pochette claire : on garde le fond clair (flouté) et on passe le texte en noir
        mobile = mobile.filter(ImageFilter.GaussianBlur(10))
        couleurs_sortie("#111", "#111", "#fff")
    else:
        # Pochette sombre : fond flouté et assombri, texte blanc
        large = ImageEnhance.Brightness(large).enhance(0.55)
        mobile = ImageEnhance.Brightness(mobile.filter(ImageFilter.GaussianBlur(6))).enhance(0.6)
        couleurs_sortie("#fff", "#fff", "#000")
    large.save(IMG / "sortie-fond.jpg", **QUALITE)
    mobile.save(IMG / "sortie-fond-mobile.jpg", **QUALITE)
    carre.resize((1000, 1000), Image.LANCZOS).save(IMG / "sortie-pochette.jpg", **QUALITE)   # pochette nette affichée au centre
    print(f"✔ fonds de la sortie (mode {mode} : ordinateur 1920×780 + téléphone 900×900)")


# ---------- clip ----------
def id_youtube(url):
    m = re.search(r"(?:youtu\.be/|v=|/embed/|/shorts/)([A-Za-z0-9_-]{11})", url)
    if not m:
        sys.exit(f"Lien YouTube non reconnu : {url}")
    return m.group(1)


def clip(url, miniature, titre, position=1):
    vid = id_youtube(url)
    if miniature:
        (IMG / "clips").mkdir(exist_ok=True)
        recadrer(ouvrir(miniature), 1280, 720).save(IMG / "clips" / f"{vid}.jpg", **QUALITE)
        fond = f"images/clips/{vid}.jpg"
    else:
        fond = f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg"
    index = RACINE / "index.html"
    s = index.read_text()
    label = html.escape(titre or "Clip", quote=True)
    if f'data-youtube="{vid}"' in s:
        # Clip déjà présent : on met seulement à jour sa miniature et son nom, sans le dupliquer
        s = re.sub(rf'<button class="diapo" data-youtube="{re.escape(vid)}"[^>]*></button>',
                   f'<button class="diapo" data-youtube="{vid}" style="background-image:url(\'{fond}\')" aria-label="{label}"></button>', s)
        index.write_text(s)
        print(f"✔ clip {vid} déjà présent : miniature et nom mis à jour")
        return
    nouveau = f"<button class=\"diapo\" data-youtube=\"{vid}\" style=\"background-image:url('{fond}')\" aria-label=\"{label}\"></button>"
    existants = list(re.finditer(r'\n([ \t]*)<button class="diapo"[^>]*></button>', s))
    if not existants:
        sys.exit("Carrousel introuvable dans index.html")
    if position <= len(existants):          # avant le clip qui occupe cette place
        m = existants[max(position, 1) - 1]
        s = s[:m.start()] + f"\n{m.group(1)}{nouveau}" + s[m.start():]
    else:                                    # sinon à la fin
        m = existants[-1]
        s = s[:m.end()] + f"\n{m.group(1)}{nouveau}" + s[m.end():]
    index.write_text(s)
    print(f"✔ clip {vid} ajouté en position {min(max(position, 1), len(existants) + 1)} du carrousel")


# ---------- fond texturé ----------
def fond(chemin):
    im = ouvrir(chemin)
    if im.width > 1920:
        im = im.resize((1920, round(im.height * 1920 / im.width)), Image.LANCZOS)
    im.save(IMG / "fond-texture.jpg", **QUALITE)
    # En-tête (menu + logo) : même fond, bande centrale, en plus foncé
    entete = ImageOps.fit(im, (1920, 400), Image.LANCZOS, centering=(0.5, 0.5))
    ImageEnhance.Brightness(entete).enhance(0.55).save(IMG / "entete-fond.jpg", **QUALITE)
    print("✔ fond texturé des sections + version plus foncée pour l'en-tête")


def anti_cache():
    """Ajoute ?v=<date> aux fichiers CSS/JS/images : les navigateurs rechargent la nouvelle version
    au lieu d'afficher l'ancienne gardée en cache (GitHub Pages garde les fichiers 10 min)."""
    from datetime import datetime
    v = datetime.now().strftime("%Y%m%d%H%M")
    motif = re.compile(r"((?:css|js|images)/[^\"'()?#\s]+\.(?:css|js|jpg|jpeg|png|svg))(\?v=\d+)?")
    for f in [RACINE / "index.html", RACINE / "epk/index.html", RACINE / "css/style.css"]:
        if f.exists():
            f.write_text(motif.sub(rf"\1?v={v}", f.read_text()))
    print(f"✔ version {v} (anti-cache)")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Met à jour hypsign.com pour une nouvelle sortie.")
    p.add_argument("--couleur"); p.add_argument("--couleur-secondaire"); p.add_argument("--photo")
    p.add_argument("--photo-centrage", type=float, default=0.4, help="0 = haut de la photo, 0.5 = milieu (défaut 0.4)")
    p.add_argument("--sur-titre"); p.add_argument("--titre"); p.add_argument("--lien")
    p.add_argument("--pochette"); p.add_argument("--mode-sortie", choices=["auto", "clair", "sombre"], default="auto", help="texte foncé sur fond clair, ou blanc sur fond sombre (auto = selon la pochette)"); p.add_argument("--clip"); p.add_argument("--miniature")
    p.add_argument("--fond"); p.add_argument("--titre-clip", help="nom du clip (accessibilité), facultatif"); p.add_argument("--position-clip", type=int, default=1, help="place dans le carrousel (1 = premier)")
    a = p.parse_args()
    if not any(vars(a).values()):
        p.print_help(); sys.exit(0)
    if a.couleur: couleur(a.couleur)
    if a.photo: photo(a.photo, a.photo_centrage)
    if a.sur_titre or a.titre or a.lien: bloc_sortie(a.sur_titre, a.titre, a.lien)
    if a.pochette: pochette(a.pochette, a.mode_sortie)
    if a.clip: clip(a.clip, a.miniature, a.titre_clip or a.titre, a.position_clip)
    elif a.miniature: sys.exit("--miniature sans --clip : donne aussi le lien du clip.")
    if a.fond: fond(a.fond)
    if a.couleur_secondaire: couleur_secondaire(a.couleur_secondaire)
    anti_cache()
    print("Terminé. Vérifier le rendu, puis publier (git commit + push).")
