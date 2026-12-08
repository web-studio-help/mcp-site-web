# Gabarits de mockups — Réalisations web-studio.fr

Un sous-dossier par emplacement d'image dans la Réalisation. Le dossier dit **où** va le visuel ; le nom du fichier dit **quelle variante** c'est.

| Dossier | Emplacement dans la Réalisation | Taille finale |
|---|---|---|
| `mise-en-avant/` | Image mise en avant (bandeau du haut + grilles « Nos autres réalisations ») | 2063 × 1536 |
| `mockup-1/` | Image carrée à gauche de « Notre approche » | 1568 × 1568 |
| `mockup-2/` | Image sous le texte « Notre approche » | 1600 × 1200 |
| `mobile/` | Les 3 écrans sous « Une expérience mobile… » (un gabarit sert aux 3) | 440 × 901 |
| `miniature-video/` | Miniature de la vidéo | 1474 × 830 |

La photo pleine largeur (juste avant le bloc responsive) n'a pas de gabarit : c'est une photo du contexte client, **fournie par l'utilisateur** avec les captures et la vidéo, en paysage, 1920 px de large minimum.

## Méthode : écran vert

Chaque écran du gabarit est un **aplat vert vif** (type fond vert / chroma key, proche de `#00FF00`).
Claude détecte la zone (script `outils/compose.py`), recadre la capture au ratio de l'écran, la déforme sur les 4 coins (perspective comprise),
retire le liseré vert et vérifie qu'il ne reste aucun pixel vert.

- **JPEG accepté** (testé sur les gabarits `mise-en-avant/`). PNG recommandé pour le mobile (fond transparent).
- **Taille** : idéalement la taille finale. Un gabarit plus grand ou d'un autre format est recadré au centre, appareil entier.
- **Pas d'autre vert vif dans le décor** (plante très saturée, logo vert) : il serait pris pour l'écran.
- **Plusieurs écrans dans un gabarit** : un vert par écran ne suffit pas à les distinguer. Utiliser une couleur différente
  par écran (vert `#00FF00`, magenta `#FF00FF`, cyan `#00FFFF`, jaune `#FFFF00`) ou indiquer l'ordre dans un `.json`.

## Couleur de fond : règle « contraste »

Le fond des gabarits unis ou dégradés est recoloré ; dégradés, grain et ombres conservés. Les gabarits photo (`mise-en-avant/`) ne sont pas recolorés.

**Règle par défaut : contraste de luminosité, dans la palette de la marque.**
Le fond prend la couleur de marque présente sur le site (au moins 3 % des captures) la plus éloignée **en luminosité**
de la couleur dominante des captures, en écartant les couleurs très saturées (chroma > 45).
Site clair → fond sombre de la marque ; site sombre → fond clair. Sans couleur adaptée : anthracite `#282A30` ou gris très clair `#F5F5F5`.

Exemples : Piveteau → bleu `#00306C` ; Psychosanté → anthracite `#2D3039`.

Option « ton sur ton » (la couleur de fond du site la plus présente, hors blanc et noir purs) seulement si l'utilisateur la demande.
Calcul : `deux_fonds()` dans `outils/compose.py` (clé `contraste` par défaut).

## Écrans multiples : toujours des contenus différents

`choisir_ecrans(captures, n, ratio)` dans `outils/compose.py` :
- priorité au **haut de chaque page**, dans l'ordre fourni (la 1re capture = la home) ;
- si un extrait ressemble trop à un extrait déjà retenu (même hero sur deux pages, par exemple), on descend d'un écran dans la même page ;
- jamais le pied de page (dernier quart de la page) ;
- avec moins de pages que d'écrans, on complète par les sections suivantes, toujours différentes ;
- mockup 1 : deux pages différentes quand plusieurs captures sont fournies ; une seule capture → la même page (haut / suite).

Ordre de remplissage dans le gabarit : rangée du haut puis gauche → droite.

## Miniature vidéo

Deux gabarits (fenêtre de navigateur, 1474 × 830) dans `miniature-video/` :
- `video-Fond-gris.png` pour les sites à **fond blanc** (couleur dominante blanche) ;
- `video-Fond-blanc.png` pour les sites à **fond coloré sans blanc** (beige, couleur, foncé).

Choix automatique : `gabarit_miniature(captures)` dans `outils/compose.py`.
L'écran reçoit **toujours le haut d'une page** (haut de la home par défaut). Pas de recoloriage.
Exemples : Texeï, Psychosanté → gris ; Piveteau (fond beige) → blanc.

## Rotation des gabarits

`choisir_gabarit(fichiers, historique, client)` prend le gabarit **le moins utilisé**, puis le plus anciennement utilisé,
à partir de `outils/historique-gabarits.json` (mis à jour et poussé sur `main` après chaque Réalisation).
Exception possible si le gabarit désigné ne va pas du tout avec l'ambiance du site : le signaler et prendre le suivant.

## Contenu des écrans

Par défaut, un écran reçoit le **haut de la page d'accueil** (bureau pour un ordinateur, mobile pour un téléphone).
Pour un autre contenu, ajouter un fichier `<variante>.json` à côté du gabarit :

```json
{ "1": {"capture": "bureau", "contenu": "services"} }
```

- `capture` : `bureau`, `mobile` ou `interieure` (capture d'une page intérieure).
- `contenu` : `hero`, `page-entiere`, ou le nom d'une section (`services`, `equipe`, `contact`…).

## Nommage

`<dossier>/<variante>.<png|jpg|jpeg>` — minuscules, sans accents, tirets. Le numéro suffit (`mockup-mis-en-avant-4.jpeg`) ;
un nom descriptif aide au choix (`imac-bureau-bois.jpg`, `macbook-canape.jpg`).

## Choix de la variante

Quand un dossier contient plusieurs variantes, Claude choisit selon le site (ambiance, couleurs dominantes)
et indique son choix dans le compte rendu de chaque Réalisation.

## Carrousel Instagram (`instagram-carrousel/`)

Format 4:5, gabarits en 2160 × 2700 (sauf `fin.png`, 1080 × 1350). Export final : JPG 1080 × 1350 (l'API Instagram n'accepte que le JPEG).

| Ordre | Gabarit | Contenu |
|---|---|---|
| 1 | `couverture.png` | Fond = photo contexte de la Réalisation (recadrée, assombrie 25 %) ; titre = type de projet (« Site vitrine », « Site e-commerce », « Plateforme ») ; écran vert = haut de la page d'accueil ; en bas, l'adresse du site sans https ni www. |
| 2 | `debut.png` | Début du panorama : capture pleine page desktop tournée de 90° (haut de page à gauche), marge grise à gauche. |
| 3… | `suivants.png` | Suite du panorama, continue d'un visuel à l'autre. |
| dernier panorama | `debut.png` retourné | Fin du panorama, marge grise à droite. |
| avant-dernier | — | Les 3 vues mobiles (`web-studio-<client>-responsive-1..3.png`) sur fond gris #DFDFDF. |
| dernier | `fin.png` | Visuel Web Studio fixe. |

Panorama : 4 visuels au maximum ; si la page dépasse de moins d'un quart de visuel, la fin de page est coupée plutôt que d'ajouter un visuel presque vide.

Script : `outils/carrousel.py` (fonctions `couverture`, `panorama`, `mobiles`, `exporter`). Police des textes : `outils/polices/Archivo-wdth.ttf` (Archivo, licence SIL OFL), réglée en largeur 125 et graisse 900.
