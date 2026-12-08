"""Carrousel Instagram d'une Réalisation Web Studio.

Visuels produits (2160 x 2700 en interne, exportés en JPG 1080 x 1350) :
  01  couverture : photo contexte client + titre (type de projet) + haut de la home + adresse du site
  02… panorama   : capture pleine page desktop tournée de 90° (haut de page à gauche), continue d'un visuel à l'autre
  NN  mobiles    : les 3 vues mobiles (web-studio-<client>-responsive-1..3.png)
  NN  fin        : visuel Web Studio fixe

Gabarits (dossier gabarits/) : couverture.png, debut.png, suivants.png, fin.png (écran vert #00FF00).
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 2160, 2700
GRIS = (223, 223, 223)
POS_MOBILES = [(752, 258), (1354, 828), (752, 1392)]  # mesurées sur l'exemple FAND'O
TAILLE_MOBILE = (513, 1052)


def masque_vert(img):
    """Alpha 0..255 : 255 là où le gabarit est vert, bords adoucis."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    verdeur = np.clip(g - np.maximum(r, b), 0, 255)  # 255 sur le vert pur
    m = np.clip((verdeur - 60) * 255 / (200 - 60), 0, 255).astype(np.uint8)
    return Image.fromarray(m)


def boite(masque):
    ys, xs = np.where(np.asarray(masque) > 127)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def remplir(img, taille):
    """Recadrage centré type « cover »."""
    tw, th = taille
    s = max(tw / img.width, th / img.height)
    im = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x = (im.width - tw) // 2
    y = (im.height - th) // 2
    return im.crop((x, y, x + tw, y + th))


def police(cap_px, largeur_max, texte, chemin_police):
    """Archivo Expanded Black, taille réglée pour une hauteur de capitales donnée, réduite si trop large."""
    taille = int(cap_px / 0.72)
    while True:
        f = ImageFont.truetype(chemin_police, taille)
        f.set_variation_by_axes([900, 125])  # wght, wdth
        x0, y0, x1, y1 = f.getbbox(texte)
        if x1 - x0 <= largeur_max or taille < 20:
            return f
        taille -= 4


def texte_centre(draw, texte, y_haut, cap_px, largeur_max, chemin_police):
    f = police(cap_px, largeur_max, texte, chemin_police)
    x0, y0, x1, y1 = f.getbbox(texte)
    x = (W - (x1 - x0)) // 2 - x0
    draw.text((x, y_haut - y0), texte, font=f, fill=(255, 255, 255))


def couverture(gabarit, photo_fond, capture_home, titre, url, chemin_police, assombrir=0.18):
    gab = Image.open(gabarit).convert("RGB")
    m = masque_vert(gab)
    x0, y0, x1, y1 = boite(m)
    fond = remplir(Image.open(photo_fond).convert("RGB"), (W, H))
    if assombrir:
        fond = Image.blend(fond, Image.new("RGB", (W, H), (0, 0, 0)), assombrir)
    # haut de la page d'accueil, au ratio de l'écran
    cap = Image.open(capture_home).convert("RGB")
    ew, eh = x1 - x0, y1 - y0
    s = ew / cap.width
    cap = cap.resize((ew, math.ceil(cap.height * s)), Image.LANCZOS).crop((0, 0, ew, eh))
    fond.paste(cap, (x0, y0), m.crop((x0, y0, x1, y1)))
    d = ImageDraw.Draw(fond)
    texte_centre(d, titre.upper(), 360, 102, 1900, chemin_police)
    texte_centre(d, url.upper(), 2407, 53, 1500, chemin_police)
    return fond


def panorama(gab_debut, gab_suivants, capture_page, n_max=4):
    deb = Image.open(gab_debut).convert("RGB")
    sui = Image.open(gab_suivants).convert("RGB")
    md, ms = masque_vert(deb), masque_vert(sui)
    dx0, dy0, dx1, dy1 = boite(md)
    sx0, sy0, sx1, sy1 = boite(ms)
    bande_h = dy1 - dy0
    # page tournée : haut de page à gauche
    page = Image.open(capture_page).convert("RGB").rotate(90, expand=True)
    s = bande_h / page.height
    page = page.resize((math.ceil(page.width * s), bande_h), Image.LANCZOS)
    l_debut = dx1 - dx0
    l_milieu = sx1 - sx0
    # nombre de visuels : début + milieux + fin (fin = début en miroir)
    capacite = lambda k: l_debut * 2 + l_milieu * (k - 2)
    n = 2
    while n < n_max and capacite(n) < page.width:
        n += 1
    # pas de visuel presque vide : si le dépassement fait moins d'un quart de visuel, on coupe la fin de page
    if n > 2 and page.width - capacite(n - 1) < l_milieu * 0.25:
        n -= 1
    largeurs = [l_debut] + [l_milieu] * (n - 2) + [l_debut]
    total = sum(largeurs)
    bande = Image.new("RGB", (total, bande_h), GRIS)
    bande.paste(page.crop((0, 0, min(page.width, total), bande_h)), (0, 0))
    fin = deb.transpose(Image.FLIP_LEFT_RIGHT)
    mf = md.transpose(Image.FLIP_LEFT_RIGHT)
    fx0 = W - dx1
    visuels, x = [], 0
    for i, lw in enumerate(largeurs):
        gab, msk, gx = (deb, md, dx0) if i == 0 else ((fin, mf, fx0) if i == n - 1 else (sui, ms, sx0))
        v = gab.copy()
        morceau = bande.crop((x, 0, x + lw, bande_h))
        v.paste(morceau, (gx, dy0), msk.crop((gx, dy0, gx + lw, dy0 + bande_h)))
        visuels.append(v)
        x += lw
    coupe = page.width > total
    return visuels, coupe


def mobiles(vues):
    v = Image.new("RGB", (W, H), GRIS)
    for (x, y), chemin in zip(POS_MOBILES, vues):
        tel = Image.open(chemin).convert("RGBA").resize(TAILLE_MOBILE, Image.LANCZOS)
        v.paste(tel, (x, y), tel)
    return v


def reste_vert(img):
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    return int(((a[..., 1] > 200) & (a[..., 0] < 80) & (a[..., 2] < 80)).sum())


def exporter(visuels, prefixe):
    sorties = []
    for i, v in enumerate(visuels, 1):
        chemin = f"{prefixe}-{i:02d}.jpg"
        v.convert("RGB").resize((1080, 1350), Image.LANCZOS).save(chemin, "JPEG", quality=90, optimize=True, progressive=True)
        sorties.append((chemin, reste_vert(v)))
    return sorties
