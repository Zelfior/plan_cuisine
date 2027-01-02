import unittest
from decimal import Decimal

from .devis import (
    ARTICLES_DEVIS,
    ARTICLES_PAR_MATERIAU,
    CATEGORIES,
    TOTAL_HT_DEVIS,
    TOTAL_TTC_DEVIS,
    TOTAL_TVA_DEVIS,
    ZERO,
    generer_markdown,
)


class DevisTest(unittest.TestCase):
    def test_total_ht_tva_ttc(self):
        self.assertEqual(TOTAL_HT_DEVIS, Decimal("3120.47"))
        self.assertEqual(TOTAL_TVA_DEVIS, Decimal("624.09"))
        self.assertEqual(TOTAL_TTC_DEVIS, Decimal("3744.56"))
        self.assertEqual(TOTAL_HT_DEVIS + TOTAL_TVA_DEVIS, TOTAL_TTC_DEVIS)

    def test_totaux_des_articles(self):
        attendus = {
            "PlancheBlanc": ("1662.21", 5),
            "PlancheVert": ("1213.03", 2),
            "PlancheFond": ("176.12", 2),
            "PlanchePlanFin": ("392.47", 1),
            "PlanchePlan": ("300.73", 1),
        }
        self.assertEqual(set(ARTICLES_PAR_MATERIAU), set(attendus))
        for materiau, (total, plaques) in attendus.items():
            article = ARTICLES_PAR_MATERIAU[materiau]
            self.assertEqual(article.total_ttc, Decimal(total))
            self.assertEqual(article.plaques, plaques)
        self.assertEqual(
            sum((article.total_ttc for article in ARTICLES_DEVIS), ZERO),
            TOTAL_TTC_DEVIS,
        )

    def test_ajustements_reconcilient_les_lignes(self):
        attendus = {
            "PlancheBlanc": Decimal("0.00"),
            "PlancheVert": Decimal("0.00"),
            "PlancheFond": Decimal("-0.03"),
            "PlanchePlanFin": Decimal("0.00"),
            "PlanchePlan": Decimal("0.01"),
        }
        for materiau, ajustement in attendus.items():
            article = ARTICLES_PAR_MATERIAU[materiau]
            self.assertEqual(article.ajustement_ttc, ajustement)
            self.assertEqual(
                article.total_calcule_ttc + article.ajustement_ttc,
                article.total_ttc,
            )

    def test_longueurs_et_rouleaux_factures(self):
        decoupe = {
            "PlancheBlanc": Decimal("121"),
            "PlancheVert": Decimal("50"),
            "PlancheFond": Decimal("30"),
            "PlanchePlanFin": Decimal("4"),
            "PlanchePlan": Decimal("2"),
        }
        placage = {
            "PlancheBlanc": Decimal("73"),
            "PlancheVert": Decimal("50"),
            "PlancheFond": ZERO,
            "PlanchePlanFin": ZERO,
            "PlanchePlan": ZERO,
        }
        for materiau, article in ARTICLES_PAR_MATERIAU.items():
            self.assertEqual(article.decoupe_m, decoupe[materiau])
            self.assertEqual(article.placage_m, placage[materiau])
        self.assertEqual(ARTICLES_PAR_MATERIAU["PlancheBlanc"].rouleaux, Decimal("1"))
        self.assertEqual(ARTICLES_PAR_MATERIAU["PlancheVert"].rouleaux, Decimal("1"))

    def test_categories_et_markdown(self):
        total_categories = sum(
            (
                article.total_categorie_ttc(categorie)
                for article in ARTICLES_DEVIS
                for categorie in CATEGORIES
            ),
            ZERO,
        )
        ajustements = sum((article.ajustement_ttc for article in ARTICLES_DEVIS), ZERO)
        self.assertEqual(total_categories + ajustements, TOTAL_TTC_DEVIS)
        markdown = generer_markdown()
        self.assertIn("3744.56", markdown)
        self.assertIn("1911/103594", markdown)
        self.assertIn("1911/103599", markdown)


if __name__ == "__main__":
    unittest.main()
