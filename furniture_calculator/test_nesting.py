import unittest

from .model import G1, G2, L1, PlancheBlanc
from .nesting import (
    PRIX_DECOUPE_M,
    PRIX_PLACAGE_CHANT_M,
    Board,
    Piece,
    Placement,
    calculer_couts,
    longueur_chant_mm,
    longueur_decoupe_mm,
)


def faire_piece(
    identifiant: int,
    chant_mm: float = 0.0,
    largeur: float = 1000.0,
) -> Piece:
    return Piece(identifiant, 600, largeur, f"Pièce {identifiant}", chant_mm)


def faire_planche(largeur: float, placements: list[Placement]) -> Board:
    planche = Board(largeur, 1000)
    planche.placed = placements
    return planche


class NestingCoutsTest(unittest.TestCase):
    def test_longueur_chant_utilise_les_directions(self):
        planche = PlancheBlanc(
            longueur=600,
            largeur=550,
            champ=[L1, G1, G2],
        )
        self.assertEqual(longueur_chant_mm(planche), 1700)

    def test_decoupe_exclut_les_bords_du_brut(self):
        piece = faire_piece(1)
        planche = faire_planche(600, [Placement(piece, 0, 0, 600, 1000)])
        self.assertEqual(longueur_decoupe_mm([planche], 600, 1000), 0)

    def test_decoupe_compte_une_seule_coupe_partagee(self):
        premiere = faire_piece(1)
        seconde = faire_piece(2)
        planche = faire_planche(
            1205,
            [
                Placement(premiere, 0, 0, 600, 1000),
                Placement(seconde, 605, 0, 600, 1000),
            ],
        )
        self.assertEqual(longueur_decoupe_mm([planche], 1205, 1000), 1000)

    def test_decoupe_separe_les_coupes_dans_une_chute(self):
        premiere = faire_piece(1)
        seconde = faire_piece(2)
        planche = faire_planche(
            1220,
            [
                Placement(premiere, 0, 0, 600, 1000),
                Placement(seconde, 620, 0, 600, 1000),
            ],
        )
        self.assertEqual(longueur_decoupe_mm([planche], 1220, 1000), 2000)

    def test_decoupe_partagee_partielle(self):
        premiere = faire_piece(1)
        seconde = faire_piece(2, largeur=500)
        planche = faire_planche(
            1205,
            [
                Placement(premiere, 0, 0, 600, 1000),
                Placement(seconde, 605, 200, 600, 500),
            ],
        )
        self.assertEqual(longueur_decoupe_mm([planche], 1205, 1000), 2200)

    def test_couts_appliquent_les_tarifs(self):
        piece = faire_piece(1, chant_mm=1000)
        planche = faire_planche(1200, [Placement(piece, 0, 0, 600, 1000)])
        couts = calculer_couts([planche], [piece], 1200, 1000, 10)
        self.assertAlmostEqual(couts.panneaux, 12)
        self.assertAlmostEqual(couts.chant_m, 1)
        self.assertAlmostEqual(couts.placage, PRIX_PLACAGE_CHANT_M)
        self.assertAlmostEqual(couts.decoupe_m, 1)
        self.assertAlmostEqual(couts.decoupe, PRIX_DECOUPE_M)
        self.assertAlmostEqual(
            couts.total,
            12 + PRIX_PLACAGE_CHANT_M + PRIX_DECOUPE_M,
        )


if __name__ == "__main__":
    unittest.main()
