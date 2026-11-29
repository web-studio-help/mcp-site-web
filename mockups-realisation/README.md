# Gabarits de mockups — Réalisations web-studio.fr

Un sous-dossier par emplacement d'image dans la Réalisation. Le dossier dit **où** va le visuel ; le nom du fichier dit **quelle variante** c'est.

| Dossier | Emplacement dans la Réalisation | Taille finale |
|---|---|---|
| `mise-en-avant/` | Image mise en avant (bandeau du haut + grilles « Nos autres réalisations ») | 2063 × 1536 |
| `mockup-1/` | Image carrée à gauche de « Notre approche » | 1568 × 1568 |
| `mockup-2/` | Image sous le texte « Notre approche » | 1600 × 1200 |
| `mobile/` | Les 3 écrans sous « Une expérience mobile… » (un gabarit sert aux 3) | 440 × 901 |
| `miniature-video/` | Miniature de la vidéo | 1474 × 830 |

La photo de fond pleine largeur n'a pas de gabarit : c'est une photo du site client.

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

## Écrans multiples

Les écrans sont remplis dans l'ordre de lecture (rangée du haut d'abord, puis de gauche à droite).
Deux écrans droits qui se touchent ou se chevauchent sont séparés automatiquement ; les écrans tournés et coupés par le bord sont gérés.
Par défaut : écran 1 = haut de la home, écrans suivants = sections suivantes (ou page intérieure si fournie).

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
