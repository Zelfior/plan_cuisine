import unittest

from .model import G1, G2, L1, L2, PlancheBlanc, PlancheFond
from .nesting import (
    Board,
    Piece,
    Placement,
    dimensions_brutes_mm,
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


class NestingTest(unittest.TestCase):
    def test_longueur_chant_utilise_les_directions(self):
        partielle = PlancheBlanc(longueur=600, largeur=550, champ=[L1, G1, G2])
        complete = PlancheBlanc(longueur=600, largeur=550, champ=[L1, L2, G1, G2])
        self.assertEqual(longueur_chant_mm(partielle), 1700)
        self.assertEqual(longueur_chant_mm(complete), 2300)

    def test_format_fond_correspond_au_devis(self):
        self.assertEqual(dimensions_brutes_mm(PlancheFond), (2440, 1220))

    def test_decoupe_exclut_les_bords_du_brut(self):
        piece = faire_piece(1)
        planche = faire_planche(600, [Placement(piece, 0, 0, 600, 1000)])
        self.assertEqual(longueur_decoupe_mm([planche], 600, 1000), 0)

    def test_decoupe_compte_une_seule_coupe_partagee(self):
        planche = faire_planche(
            1205,
            [
                Placement(faire_piece(1), 0, 0, 600, 1000),
                Placement(faire_piece(2), 605, 0, 600, 1000),
            ],
        )
        self.assertEqual(longueur_decoupe_mm([planche], 1205, 1000), 1000)

    def test_decoupe_separe_les_coupes_dans_une_chute(self):
        planche = faire_planche(
            1220,
            [
                Placement(faire_piece(1), 0, 0, 600, 1000),
                Placement(faire_piece(2), 620, 0, 600, 1000),
            ],
        )
        self.assertEqual(longueur_decoupe_mm([planche], 1220, 1000), 2000)

    def test_decoupe_partagee_partielle(self):
        planche = faire_planche(
            1205,
            [
                Placement(faire_piece(1), 0, 0, 600, 1000),
                Placement(faire_piece(2, largeur=500), 605, 200, 600, 500),
            ],
        )
        self.assertEqual(longueur_decoupe_mm([planche], 1205, 1000), 2200)


if __name__ == "__main__":
    unittest.main()
