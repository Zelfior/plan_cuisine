# Plans de découpe optimisés

Trait de scie : **5 mm**. Rotation des pièces autorisée.
Placage de chant : **4.43 €/m**. Découpe : **3.88 €/m**.

La longueur de découpe correspond aux segments internes des pièces. Les coupes partagées par deux pièces séparées par le trait de scie ne sont comptées qu’une fois et les bords déjà finis du brut sont exclus. Les déplacements à vide et les coupes d’accès dans les chutes ne sont pas comptés.

Depuis la racine du dépôt, régénérez les fichiers avec :

```bash
python3 -m furniture_calculator.nesting
```

L’algorithme MaxRects compare 48 combinaisons de tri et de placement. La borne surfacique est un minimum théorique ; elle ne garantit pas que toutes les pièces puissent être imbriquées sans chute.

| Matériau | Planche brute (mm) | Pièces | Borne surfacique | Planches | Remplissage | Coût panneaux |
|---|---:|---:|---:|---:|---:|---:|
| PlancheBlanc | 2070×2800 | 74 | 4 | 5 | 75.4% | 580.76 € |
| PlancheVert | 2070×2800 | 22 | 2 | 2 | 51.7% | 653.21 € |
| PlancheFond | 600×1200 | 12 | 8 | Bloqué | — | — |
| PlanchePlan | 650×4100 | 1 | 1 | 1 | 48.3% | 189.43 € |
| PlanchePlanFin | 650×3600 | 1 | 1 | 1 | 23.1% | 232.46 € |

## Coûts détaillés

| Matériau | Chant (m) | Placage | Découpe (m) | Découpe | Total |
|---|---:|---:|---:|---:|---:|
| PlancheBlanc | 67.424 | 298.69 € | 87.607 | 339.91 € | 1219.36 € |
| PlancheVert | 46.368 | 205.41 € | 25.037 | 97.14 € | 955.76 € |
| PlancheFond | — | — | — | — | — |
| PlanchePlan | 0.000 | 0.00 € | 0.650 | 2.52 € | 191.95 € |
| PlanchePlanFin | 0.000 | 0.00 € | 1.542 | 5.98 € | 238.44 € |

**Total placage + découpe : 949.65 €.**

**Total général : 2605.51 €** (hors matériaux bloqués).

## PlancheBlanc

![Plan de découpe PlancheBlanc](PlancheBlanc.svg)

- Coûts : panneaux 580.76 € ; placage 298.69 € (67.424 m) ; découpe 339.91 € (87.607 m).
- Planche 1 : 14 pièces, 94.5% remplie, 19.491 m de coupe.
- Planche 2 : 17 pièces, 93.1% remplie, 20.051 m de coupe.
- Planche 3 : 20 pièces, 90.0% remplie, 22.997 m de coupe.
- Planche 4 : 18 pièces, 85.9% remplie, 20.618 m de coupe.
- Planche 5 : 5 pièces, 13.4% remplie, 4.450 m de coupe.

## PlancheVert

![Plan de découpe PlancheVert](PlancheVert.svg)

- Coûts : panneaux 653.21 € ; placage 205.41 € (46.368 m) ; découpe 97.14 € (25.037 m).
- Planche 1 : 17 pièces, 90.3% remplie, 20.355 m de coupe.
- Planche 2 : 5 pièces, 13.1% remplie, 4.682 m de coupe.

## PlancheFond

Aucune découpe possible dans le format brut 600×1200 mm :

- `Droite 3 · Fond` : 1010×818 mm

## PlanchePlan

![Plan de découpe PlanchePlan](PlanchePlan.svg)

- Coûts : panneaux 189.43 € ; placage 0.00 € (0.000 m) ; découpe 2.52 € (0.650 m).
- Planche 1 : 1 pièce, 48.3% remplie, 0.650 m de coupe.

## PlanchePlanFin

![Plan de découpe PlanchePlanFin](PlanchePlanFin.svg)

- Coûts : panneaux 232.46 € ; placage 0.00 € (0.000 m) ; découpe 5.98 € (1.542 m).
- Planche 1 : 1 pièce, 23.1% remplie, 1.542 m de coupe.
