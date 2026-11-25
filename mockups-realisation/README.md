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

## Nommage

```
<dossier>/<variante>.png              gabarit (obligatoire)
<dossier>/<variante>--overlay.png     calque au-dessus des écrans (facultatif : reflets, ombres)
<dossier>/<variante>.json             contenu de chaque écran (facultatif)
```

- `<variante>` : minuscules, sans accents, mots séparés par des tirets. Commencer par l'appareil ou la composition, finir par le fond si utile : `imac-fond-clair`, `imac-fond-sombre`, `4-ecrans-inclines`, `2-pages-perspective`.
- Le gabarit est exporté **à la taille finale exacte** du dossier.

## Zones d'écran

Chaque écran est une zone de **couleur unie, 100 % opaque, sans dégradé ni ombre** :

| Couleur | Écran |
|---|---|
| `#FF00FF` magenta | 1 |
| `#00FFFF` cyan | 2 |
| `#FFFF00` jaune | 3 |
| `#00FF00` vert | 4 |
| `#FF8000` orange | 5 |

Les zones peuvent être en perspective (4 coins quelconques). Les coins arrondis sont respectés. Aucune autre partie du gabarit ne doit utiliser ces couleurs exactes.

## Contenu des écrans (`.json` facultatif)

Sans fichier `.json`, l'écran 1 reçoit le haut de la home, puis les sections suivantes dans l'ordre de la page.

```json
{
  "1": {"capture": "bureau", "contenu": "hero"},
  "2": {"capture": "bureau", "contenu": "services"},
  "3": {"capture": "interieure", "contenu": "page-entiere"},
  "4": {"capture": "mobile", "contenu": "hero"}
}
```

- `capture` : `bureau`, `mobile` ou `interieure` (capture d'une page intérieure).
- `contenu` : `hero`, `page-entiere`, ou le nom d'une section de la page (`services`, `equipe`, `contact`…).

## Choix de la variante

Quand un dossier contient plusieurs variantes, Claude choisit selon le site : fond clair ou sombre suivant les couleurs dominantes du site, nombre d'écrans suivant la richesse de la page. Le choix est indiqué dans le compte rendu de chaque Réalisation.
