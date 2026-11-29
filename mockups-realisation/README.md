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

## Couleur de fond

Le fond du gabarit (tout ce qui n'est pas un écran) est **recoloré** à chaque Réalisation ; dégradés, grain et ombres conservés.

**Règle : le fond doit contraster avec les captures, jamais reprendre leur couleur dominante.**

1. Relever sur les captures les couleurs qui couvrent plus de 10 % de la surface (fond du site, bandeaux).
2. Candidats, dans cet ordre : couleur d'accent de la marque (boutons, icônes) → blanc → couleur foncée de la marque → fond du site.
3. Retenir le premier candidat dont l'écart (ΔE) avec toutes ces couleurs dépasse 35 (fonction `couleur_de_fond` de `outils/compose.py`).
4. Indiquer le choix et les écarts dans le compte rendu.

Exemple Piveteau (site beige 66 %, bleu 20 %) : rouge des boutons `#B44D3F` retenu (écart 68) ; blanc écarté (6), bleu (0) et beige (2) aussi.

Les gabarits photo (`mise-en-avant/`, décor réel) ne sont pas recolorés.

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
