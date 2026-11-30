"""Compose un mockup à partir d'un gabarit à écrans verts.

- détecte chaque zone verte (plusieurs écrans, perspective, rotation, écrans coupés par le bord) ;
- remplit chaque zone avec une capture (ordre de lecture : haut-gauche d'abord) ;
- recolore le fond du gabarit à la couleur du client (dégradés et ombres conservés) ;
- retire tout liseré vert et vérifie qu'il n'en reste pas.

Usage (module) : compose(gabarit, captures, sortie, fond=(r,g,b) ou None, taille=(w,h) ou None)
"""
import cv2
import numpy as np

def _green(img):
    b, g, r = [img[:, :, i].astype(np.int32) for i in range(3)]
    return (g > 120) & (g - r > 70) & (g - b > 70)

def _zones(img, alpha):
    """Renvoie une liste de quadrilatères (tl, tr, br, bl), triés en ordre de lecture."""
    H, W = img.shape[:2]
    best = None
    for thr in (70, 110, 150):                      # seuil plus strict si des écrans se touchent
        b, g, r = [img[:, :, i].astype(np.int32) for i in range(3)]
        m = (g > 120 + thr) & (g - r > thr) & (g - b > thr)
        if alpha is not None:
            m &= alpha > 0
        m = cv2.morphologyEx(m.astype(np.uint8) * 255, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        comps = [k for k in range(1, n) if st[k, 4] > 0.01 * H * W]
        if best is None or len(comps) > len(best[1]):
            best = (lab, comps)
    lab, comps = best
    quads = []
    zones = []
    for k in comps:
        zone = (lab == k).astype(np.uint8) * 255
        zones.extend(_split(zone))
    for zone in zones:
        cnt = max(cv2.findContours(zone, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea)
        (cx, cy), (rw, rh), ang = cv2.minAreaRect(cnt)
        if rw < rh:                                  # orientation : largeur = côté le plus "horizontal"
            rw, rh, ang = rh, rw, ang + 90
        if ang > 45: ang -= 90
        if ang < -45: ang += 90
        if abs(ang) < 1.5:                           # écran droit ou en perspective
            q = _coins_par_cotes(zone)
        else:                                        # écran tourné : rectangle tourné (coins arrondis ignorés)
            # boîte dans le repère tourné, à partir des seuls pixels visibles
            t = np.deg2rad(ang)
            R = np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
            pts = cnt.reshape(-1, 2).astype(np.float64) - [cx, cy]
            p = pts @ R.T
            x0, y0 = p.min(0); x1, y1 = p.max(0)
            box = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) @ R + [cx, cy]
            q = box.astype(np.float32)
        quads.append((q, zone))
    quads.sort(key=lambda z: (round(z[0][:, 1].mean() / (H * 0.25)), z[0][:, 0].mean()))
    return quads

def _split(zone):
    """Sépare deux écrans droits qui se touchent ou se chevauchent (profil haut/bas par colonne)."""
    ys, xs = np.nonzero(zone)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    fill = (zone > 0).sum() / ((x1 - x0 + 1) * (y1 - y0 + 1))
    if fill > 0.93:
        return [zone]
    cols = zone[:, x0:x1 + 1] > 0
    top = np.argmax(cols, 0); bot = cols.shape[0] - 1 - np.argmax(cols[::-1], 0)
    tol = max(8, int(0.01 * zone.shape[0]))
    runs, start = [], 0
    for i in range(1, len(top) + 1):
        if i == len(top) or abs(int(top[i]) - int(top[start])) > tol or abs(int(bot[i]) - int(bot[start])) > tol:
            runs.append((start, i)); start = i
    runs = [r for r in runs if r[1] - r[0] > 0.04 * zone.shape[1]]
    if len(runs) < 2:
        return [zone]
    out = []
    for a, b in runs:
        z = np.zeros_like(zone)
        z[:, x0 + a:x0 + b] = zone[:, x0 + a:x0 + b]
        out.append(z)
    return out

def _coins_par_cotes(zone):
    """4 coins d'un écran droit ou en perspective, coins arrondis compris.

    Les extrêmes en diagonale tombent sur les arrondis et faussent l'écran (inclinaison, rétrécissement).
    On ajuste donc une droite sur la partie centrale de chaque côté (bords arrondis exclus),
    puis on prend les intersections des 4 droites.
    """
    cnt = max(cv2.findContours(zone, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    c = cnt.reshape(-1, 2).astype(np.float32)
    s, d = c.sum(1), c[:, 0] - c[:, 1]
    rough = np.array([c[np.argmin(s)], c[np.argmax(d)], c[np.argmax(s)], c[np.argmin(d)]], np.float32)
    lines = []
    for i in range(4):
        a, b = rough[i], rough[(i + 1) % 4]
        ab = b - a; L = np.linalg.norm(ab)
        if L < 1:
            return rough
        u = ab / L; n = np.array([-u[1], u[0]])
        t = (c - a) @ u; dist = np.abs((c - a) @ n)
        sel = c[(t > 0.2 * L) & (t < 0.8 * L) & (dist < max(6, 0.05 * L))]
        if len(sel) < 5:
            return rough
        vx, vy, x0, y0 = cv2.fitLine(sel, cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
        lines.append((np.array([x0, y0]), np.array([vx, vy])))
    q = []
    for i in range(4):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]       # côté précédent et côté courant -> coin i
        A = np.array([d1, -d2]).T
        if abs(np.linalg.det(A)) < 1e-6:
            return rough
        t1, _ = np.linalg.solve(A, p2 - p1)
        q.append(p1 + t1 * d1)
    return np.array(q, np.float32)

def _recolor(img, bgmask, target):
    """Décale le fond vers la couleur cible en Lab : dégradés, grain et ombres conservés."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    ref = np.median(lab[bgmask], axis=0)
    tgt = cv2.cvtColor(np.uint8([[target[::-1]]]), cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)
    lab[bgmask] += tgt - ref
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)

def compose(tpl_path, shots, out, fond=None, taille=None):
    raw = cv2.imread(tpl_path, cv2.IMREAD_UNCHANGED)
    alpha = raw[:, :, 3].copy() if raw.shape[2] == 4 else None
    tpl = raw[:, :, :3].copy()
    H, W = tpl.shape[:2]
    green = _green(tpl)
    quads = _zones(tpl, alpha)
    if len(shots) < len(quads):
        raise SystemExit(f"{len(quads)} écrans détectés, {len(shots)} captures fournies")

    cover_all = cv2.dilate(green.astype(np.uint8), np.ones((5, 5), np.uint8), iterations=2) > 0
    if fond is not None:
        bgmask = ~green
        if alpha is not None:
            bgmask &= alpha > 0
        tpl = _recolor(tpl, bgmask, fond)

    res = tpl.astype(np.float32)
    b, g, r = [raw[:, :, i].astype(np.float32) for i in range(3)]
    greenness = np.clip((g - np.maximum(r, b) - 20) / 80, 0, 1)
    for (q, zone), shot in zip(quads, shots):
        w = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2
        h = (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2
        sh, sw = shot.shape[:2]
        ch = min(sh, int(sw * h / w))               # haut de la capture, au ratio de l'écran
        src = shot[:ch]
        M = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, ch], [0, ch]]), q)
        warped = cv2.warpPerspective(src, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        cov = cv2.dilate(zone, np.ones((3, 3), np.uint8), iterations=2).astype(np.float32) / 255
        mask = np.maximum((zone > 0).astype(np.float32), cov * greenness)
        mask = cv2.GaussianBlur(mask, (3, 3), 0)[:, :, None]
        res = res * (1 - mask) + warped.astype(np.float32) * mask

    # liseré vert résiduel : neutralisé
    rb = res[:, :, [0, 2]].max(2)
    spill = (res[:, :, 1] > rb + 3) & cover_all
    res[:, :, 1][spill] = rb[spill]
    res = np.clip(res, 0, 255).astype(np.uint8)
    if alpha is not None:
        stray = _green(raw[:, :, :3]) & ~np.any([cv2.dilate(z, np.ones((3, 3), np.uint8)) > 0 for _, z in quads], axis=0)
        alpha[cv2.dilate(stray.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 0
        res = np.dstack([res, alpha])

    if taille:
        TW, TH = taille
        sc = max(TW / W, TH / H)
        res = cv2.resize(res, (round(W * sc), round(H * sc)), interpolation=cv2.INTER_AREA)
        h2, w2 = res.shape[:2]
        x = (w2 - TW) // 2; y = (h2 - TH) // 2
        res = res[y:y + TH, x:x + TW]

    left = _green(res[:, :, :3]).sum()
    cv2.imwrite(out, res)
    print(f"{out} {res.shape[1]}x{res.shape[0]} écrans={len(quads)} pixels_verts_restants={int(left)}")
    return quads


def couleur_de_fond(captures, candidats, seuil=0.10):
    """Choisit la couleur de fond qui contraste le plus avec les couleurs dominantes des captures.

    candidats : liste de (nom, (r, g, b)), du plus souhaité au moins souhaité (accent de marque en premier).
    Renvoie (nom, couleur, scores) : le premier candidat dont l'écart minimal (ΔE) aux couleurs couvrant
    plus de `seuil` des captures dépasse 35 ; sinon celui qui a le meilleur écart.
    """
    px = []
    for c in captures:
        sm = cv2.resize(c, (200, max(1, int(200 * c.shape[0] / c.shape[1]))))
        px.append(cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).reshape(-1, 3))
    lab = np.vstack(px).astype(np.float32)
    _, lbl, ctr = cv2.kmeans(lab, 6, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1), 3, cv2.KMEANS_PP_CENTERS)
    part = np.bincount(lbl.ravel(), minlength=6) / len(lbl)
    dom = ctr[part >= seuil]
    def de(rgb):
        l = cv2.cvtColor(np.uint8([[rgb[::-1]]]), cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)
        # Lab OpenCV : L sur 0-255 -> ramené à 0-100
        d = dom.copy(); l = l.copy(); d[:, 0] *= 100 / 255; l[0] *= 100 / 255
        return float(np.min(np.linalg.norm(d - l, axis=1)))
    scores = [(n, c, round(de(c), 1)) for n, c in candidats]
    for n, c, sc in scores:
        if sc > 35:
            return n, c, scores
    n, c, _ = max(scores, key=lambda t: t[2])
    return n, c, scores


def palette(captures, k=8):
    """Couleurs des captures : liste de (rgb, part, L, chroma), de la plus présente à la moins présente."""
    px = []
    for c in captures:
        sm = cv2.resize(c, (240, max(1, int(240 * c.shape[0] / c.shape[1]))), interpolation=cv2.INTER_AREA)
        px.append(cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).reshape(-1, 3))
    lab = np.vstack(px).astype(np.float32)
    _, lbl, ctr = cv2.kmeans(lab, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 1), 4, cv2.KMEANS_PP_CENTERS)
    part = np.bincount(lbl.ravel(), minlength=k) / len(lbl)
    out = []
    for c, p in zip(ctr, part):
        bgr = cv2.cvtColor(np.uint8([[c]]), cv2.COLOR_LAB2BGR)[0, 0]
        L = c[0] * 100 / 255
        C = float(np.hypot(c[1] - 128, c[2] - 128))
        out.append((tuple(int(v) for v in bgr[::-1]), float(p), float(L), C))
    return sorted(out, key=lambda t: -t[1])

def deux_fonds(captures):
    """Deux propositions de fond, à faire choisir à l'utilisateur.

    A « ton sur ton » : la couleur de fond du site la plus présente, hors blanc et noir purs.
    B « contraste »   : la couleur de la marque présente sur le site (>= 3 %) la plus éloignée en luminosité
                        de la dominante, en écartant les couleurs très saturées (chroma > 45) ;
                        priorité aux couleurs un peu colorées (chroma >= 15) si l'écart de luminosité est >= 50.
    """
    pal = palette(captures)
    dom = pal[0]
    # A : la couleur de fond du site la plus présente qui ne soit ni blanc pur ni noir pur
    fond_site = [c for c in pal if c[1] >= 0.03 and 3 < c[2] < 99]
    a = (fond_site[0] if fond_site else dom)[0]
    cands = [c for c in pal[1:] if c[1] >= 0.03 and c[3] <= 45]
    # priorité aux vraies couleurs de marque (un peu colorées) assez éloignées en luminosité ;
    # sinon, la plus éloignée en luminosité (gris ou anthracite de la marque, ou ombres des photos)
    marque = [c for c in cands if c[3] >= 15 and abs(c[2] - dom[2]) >= 50]
    pool = marque or cands
    b = max(pool, key=lambda c: abs(c[2] - dom[2]))[0] if pool else ((40, 42, 48) if dom[2] > 50 else (245, 245, 245))
    return {"ton-sur-ton": a, "contraste": b}, pal


def _signature(img):
    """Empreinte visuelle grossière : grille 12x8 en Lab (couleurs + structure)."""
    t = cv2.resize(img, (12, 8), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(t, cv2.COLOR_BGR2LAB).astype(np.float32).ravel()

def choisir_ecrans(captures, n, ratio=0.62, seuil=300, profondeur=3):
    """Choisit n extraits différents (un par écran du gabarit), en restant dans le haut des pages.

    Priorité : le haut de chaque page, dans l'ordre fourni (la 1re = la home).
    Si un extrait ressemble trop à un extrait déjà retenu (même hero, par exemple), on descend
    d'un écran dans la même page, jusqu'à `profondeur` écrans ; le pied de page n'est jamais pris.
    Avec moins de pages que d'écrans, on complète par les écrans suivants des pages, en alternant.
    """
    fen = []  # (page, rang) dans l'ordre de priorité
    for k in range(profondeur):
        for i in range(len(captures)):
            fen.append((i, k))
    def extrait(i, k):
        c = captures[i]; h = int(c.shape[1] * ratio)
        y = min(k * h, max(0, int(c.shape[0] * 0.75) - h))   # jamais dans le dernier quart (pied de page)
        return y, c[y:y + h]
    chosen, sigs, pages_vues = [], [], set()
    # 1er passage : un extrait par page (le plus haut qui ne ressemble à rien de déjà retenu)
    for i in range(len(captures)):
        for k in range(profondeur):
            y, w = extrait(i, k)
            if w.size == 0 or w.std() < 18:
                continue
            sg = _signature(w)
            if all(np.linalg.norm(sg - t) >= seuil for t in sigs):
                chosen.append((i, y)); sigs.append(sg); break
        if len(chosen) == n:
            break
    # 2e passage : compléter avec les écrans suivants, toujours différents
    for i, k in fen:
        if len(chosen) == n:
            break
        y, w = extrait(i, k)
        if w.size == 0 or (i, y) in chosen or w.std() < 18:
            continue
        sg = _signature(w)
        if all(np.linalg.norm(sg - t) >= seuil for t in sigs):
            chosen.append((i, y)); sigs.append(sg)
    while len(chosen) < n:  # dernier recours : répéter
        chosen.append(chosen[-1] if chosen else (0, 0))
    return [captures[i][y:] for i, y in chosen]

def choisir_gabarit(fichiers, historique, client):
    """Rotation : le gabarit le moins utilisé (puis le plus anciennement utilisé).

    fichiers : liste de chemins de gabarits d'un dossier. historique : dict chargé depuis
    outils/historique-gabarits.json ({"<dossier>/<fichier>": ["client1", "client2", ...]}).
    Met à jour l'historique et renvoie le chemin retenu.
    """
    import os
    def cle(f):
        return os.path.basename(os.path.dirname(f)) + "/" + os.path.basename(f)
    def rang(f):
        u = historique.get(cle(f), [])
        return (len(u), max([historique.get("_ordre", []).index(x) for x in u if x in historique.get("_ordre", [])], default=-1))
    f = min(sorted(fichiers), key=rang)
    historique.setdefault(cle(f), []).append(client)
    historique.setdefault("_ordre", []).append(client)
    return f


def gabarit_miniature(captures, dossier="mockups-realisation/miniature-video"):
    """Gabarit de miniature vidéo selon le fond du site.

    Fond dominant blanc (L > 97, quasi sans couleur) -> video-Fond-gris.png ;
    sinon (fond coloré, beige, foncé) -> video-Fond-blanc.png.
    L'écran reçoit toujours le haut de la page (1re capture = la home).
    """
    dom = palette(captures)[0]
    blanc = dom[2] > 97 and dom[3] < 5
    return f"{dossier}/video-Fond-{'gris' if blanc else 'blanc'}.png"
