# Plans de découpe optimisés

Trait de scie : **5 mm**. Rotation des pièces autorisée.

Depuis la racine du dépôt, régénérez les fichiers avec :

```bash
python3 -m furniture_calculator.nesting
```

L’algorithme MaxRects compare 48 combinaisons de tri et de placement. La borne surfacique est un minimum théorique ; elle ne garantit pas que toutes les pièces puissent être imbriquées sans chute.

| Matériau | Planche brute (mm) | Pièces | Borne surfacique | Planches | Remplissage | Coût |
|---|---:|---:|---:|---:|---:|---:|
| PlancheBlanc | 2070×2800 | 74 | 4 | 5 | 75.4% | 580.76 € |
| PlancheVert | 2070×2800 | 22 | 2 | 2 | 51.7% | 653.21 € |
| PlancheFond | 600×1200 | 12 | 8 | Bloqué | — | — |
| PlanchePlan | 650×4100 | 1 | 1 | 1 | 48.3% | 189.43 € |
| PlanchePlanFin | 650×3600 | 1 | 1 | 1 | 23.1% | 232.46 € |

## PlancheBlanc

![Plan de découpe PlancheBlanc](PlancheBlanc.svg)

- Planche 1 : 14 pièces, 94.5% remplie.
- Planche 2 : 17 pièces, 93.1% remplie.
- Planche 3 : 20 pièces, 90.0% remplie.
- Planche 4 : 18 pièces, 85.9% remplie.
- Planche 5 : 5 pièces, 13.4% remplie.

## PlancheVert

![Plan de découpe PlancheVert](PlancheVert.svg)

- Planche 1 : 17 pièces, 90.3% remplie.
- Planche 2 : 5 pièces, 13.1% remplie.

## PlancheFond

Aucune découpe possible dans le format brut 600×1200 mm :

- `Droite 3 · Fond` : 1010×818 mm

## PlanchePlan

![Plan de découpe PlanchePlan](PlanchePlan.svg)

- Planche 1 : 1 pièce, 48.3% remplie.

## PlanchePlanFin

![Plan de découpe PlanchePlanFin](PlanchePlanFin.svg)

- Planche 1 : 1 pièce, 23.1% remplie.
