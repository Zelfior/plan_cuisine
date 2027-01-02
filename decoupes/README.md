# Plans de découpe et devis aligné

Source de facturation : devis Dispano n° 2037091955. Total **3744.56 € TTC**, soit 3120.47 € HT + 624.09 € de TVA.

Les montants facturés reprennent le devis. Le nesting sert à visualiser les dispositions et à comparer les longueurs théoriques ; les longueurs de coupe et de placage facturées sont celles du devis, pas les périmètres des pièces.

[Détail ligne à ligne du devis](devis.md)

Depuis la racine du dépôt, régénérez les fichiers avec :

```bash
python3 -m furniture_calculator.nesting
```

## Coûts du devis

| Matériau | Panneaux TTC | Découpe TTC | Rouleaux TTC | Placage TTC | Autres TTC | Ajustement | Total TTC |
|---|---:|---:|---:|---:|---:|---:|---:|
| PlancheBlanc | 573.11 € | 563.38 € | 52.45 € | 388.07 € | 85.20 € | 0.00 € | **1662.21 €** |
| PlancheVert | 653.23 € | 232.80 € | 61.20 € | 265.80 € | 0.00 € | 0.00 € | **1213.03 €** |
| PlancheFond | 59.51 € | 116.64 € | 0.00 € | 0.00 € | 0.00 € | -0.03 € | **176.12 €** |
| PlanchePlanFin | 373.85 € | 18.62 € | 0.00 € | 0.00 € | 0.00 € | 0.00 € | **392.47 €** |
| PlanchePlan | 291.41 € | 9.31 € | 0.00 € | 0.00 € | 0.00 € | 0.01 € | **300.73 €** |
| **Total** | **1951.11 €** | **940.75 €** | **113.65 €** | **653.87 €** | **85.20 €** | **-0.02 €** | **3744.56 €** |

L’ajustement réconcilie la somme des lignes recalculées avec les totaux des articles du devis. Les éco-contributions sont comprises dans ces totaux.

## Comparaison nesting / devis

| Matériau | Plaques nesting | Plaques devis | Coupe nesting (m) | Coupe devis (m) | Chant nesting (m) | Placage devis (m) |
|---|---:|---:|---:|---:|---:|---:|
| PlancheBlanc | 5 | 5 | 87.607 | 121.000 | 67.424 | 73.000 |
| PlancheVert | 2 | 2 | 25.037 | 50.000 | 46.368 | 50.000 |
| PlancheFond | 3 | 2 | 16.841 | 30.000 | 0.000 | 0.000 |
| PlanchePlan | 1 | 1 | 0.650 | 2.000 | 0.000 | 0.000 |
| PlanchePlanFin | 1 | 1 | 1.542 | 4.000 | 0.000 | 0.000 |

> **Attention** : le nesting et le devis diffèrent pour PlancheFond. La facturation reste alignée sur le devis, mais la disposition fournisseur doit être vérifiée avant commande.

## PlancheBlanc

![Plan de découpe PlancheBlanc](PlancheBlanc.svg)

- **Devis** : 1662.21 € TTC, 5 plaques facturées.
- **Nesting** : 5 plaques, remplissage 75.4 %.
- **Découpe** : 87.607 m théoriques ; 121.000 m facturés.
- **Chant** : 67.424 m théoriques ; 73.000 m de placage facturés.
- Planche 1 : 14 pièces, 94.5 % remplie, 19.491 m de coupe théorique.
- Planche 2 : 17 pièces, 93.1 % remplie, 20.051 m de coupe théorique.
- Planche 3 : 20 pièces, 90.0 % remplie, 22.997 m de coupe théorique.
- Planche 4 : 18 pièces, 85.9 % remplie, 20.618 m de coupe théorique.
- Planche 5 : 5 pièces, 13.4 % remplie, 4.450 m de coupe théorique.

## PlancheVert

![Plan de découpe PlancheVert](PlancheVert.svg)

- **Devis** : 1213.03 € TTC, 2 plaques facturées.
- **Nesting** : 2 plaques, remplissage 51.7 %.
- **Découpe** : 25.037 m théoriques ; 50.000 m facturés.
- **Chant** : 46.368 m théoriques ; 50.000 m de placage facturés.
- Planche 1 : 17 pièces, 90.3 % remplie, 20.355 m de coupe théorique.
- Planche 2 : 5 pièces, 13.1 % remplie, 4.682 m de coupe théorique.

## PlancheFond

![Plan de découpe PlancheFond](PlancheFond.svg)

- **Devis** : 176.12 € TTC, 2 plaques facturées.
- **Nesting** : 3 plaques, remplissage 61.1 %.
- **Découpe** : 16.841 m théoriques ; 30.000 m facturés.
- **Chant** : 0.000 m théoriques ; 0.000 m de placage facturés.
- Planche 1 : 4 pièces, 79.3 % remplie, 6.409 m de coupe théorique.
- Planche 2 : 5 pièces, 67.3 % remplie, 6.808 m de coupe théorique.
- Planche 3 : 3 pièces, 36.6 % remplie, 3.624 m de coupe théorique.

## PlanchePlan

![Plan de découpe PlanchePlan](PlanchePlan.svg)

- **Devis** : 300.73 € TTC, 1 plaque facturée.
- **Nesting** : 1 plaque, remplissage 48.3 %.
- **Découpe** : 0.650 m théoriques ; 2.000 m facturés.
- **Chant** : 0.000 m théoriques ; 0.000 m de placage facturés.
- Planche 1 : 1 pièce, 48.3 % remplie, 0.650 m de coupe théorique.

## PlanchePlanFin

![Plan de découpe PlanchePlanFin](PlanchePlanFin.svg)

- **Devis** : 392.47 € TTC, 1 plaque facturée.
- **Nesting** : 1 plaque, remplissage 23.1 %.
- **Découpe** : 1.542 m théoriques ; 4.000 m facturés.
- **Chant** : 0.000 m théoriques ; 0.000 m de placage facturés.
- Planche 1 : 1 pièce, 23.1 % remplie, 1.542 m de coupe théorique.

## Total du devis

- HT : **3120.47 €**
- TVA 20 % : **624.09 €**
- **TTC : 3744.56 €**

Hors quincaillerie.
