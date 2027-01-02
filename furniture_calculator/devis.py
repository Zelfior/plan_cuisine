"""Données et calculs du devis Dispano n° 2037091955."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

TAUX_TVA = Decimal("0.20")
CENT = Decimal("0.01")
ZERO = Decimal("0")
TOTAL_HT_DEVIS = Decimal("3120.47")
TOTAL_TVA_DEVIS = Decimal("624.09")


def D(valeur: str) -> Decimal:
    return Decimal(valeur)


def monnaie(valeur: Decimal) -> Decimal:
    return valeur.quantize(CENT, rounding=ROUND_HALF_UP)


def euros(valeur: Decimal) -> str:
    return f"{monnaie(valeur):.2f}"


@dataclass(frozen=True)
class LigneDevis:
    categorie: str
    designation: str
    quantite: Decimal
    unite: str
    prix_unitaire_ht: Decimal

    @property
    def total_ht(self) -> Decimal:
        return self.quantite * self.prix_unitaire_ht

    @property
    def total_ttc(self) -> Decimal:
        return monnaie(self.total_ht * (1 + TAUX_TVA))


@dataclass(frozen=True)
class ArticleDevis:
    code: str
    materiau: str
    plaques: int
    lignes: tuple[LigneDevis, ...]
    total_ttc: Decimal

    @property
    def total_calcule_ttc(self) -> Decimal:
        return monnaie(sum((ligne.total_ttc for ligne in self.lignes), ZERO))

    @property
    def ajustement_ttc(self) -> Decimal:
        return monnaie(self.total_ttc - self.total_calcule_ttc)

    @property
    def decoupe_m(self) -> Decimal:
        return sum(
            (ligne.quantite for ligne in self.lignes if ligne.categorie == "decoupe"),
            ZERO,
        )

    @property
    def placage_m(self) -> Decimal:
        return sum(
            (ligne.quantite for ligne in self.lignes if ligne.categorie == "placage"),
            ZERO,
        )

    @property
    def rouleaux(self) -> Decimal:
        return sum(
            (ligne.quantite for ligne in self.lignes if ligne.categorie == "rouleau"),
            ZERO,
        )

    def total_categorie_ttc(self, categorie: str) -> Decimal:
        return monnaie(sum(
            (
                ligne.total_ttc
                for ligne in self.lignes
                if ligne.categorie == categorie
            ),
            ZERO,
        ))


ARTICLES_DEVIS = (
    ArticleDevis(
        code="1911/103594",
        materiau="PlancheBlanc",
        plaques=5,
        total_ttc=D("1662.21"),
        lignes=(
            LigneDevis("panneau", "Panneau mélaminé blanc 280×207 cm", D("28.980"), "M2", D("16.48")),
            LigneDevis("decoupe", "Découpe panneaux PPSM", D("121"), "M", D("3.88")),
            LigneDevis("rouleau", "Bande de chant ABS blanche, rouleau 75 m", D("1"), "RL", D("43.71")),
            LigneDevis("placage", "Placage de chant blanc", D("73"), "M", D("4.43")),
            LigneDevis("autre", "Forfait atelier", D("1"), "UN", D("37.00")),
            LigneDevis("autre", "Emballage atelier", D("1"), "PCE", D("34.00")),
        ),
    ),
    ArticleDevis(
        code="1911/103596",
        materiau="PlancheVert",
        plaques=2,
        total_ttc=D("1213.03"),
        lignes=(
            LigneDevis("panneau", "Panneau laqué vert eucalyptus 280×207 cm", D("11.592"), "M2", D("46.96")),
            LigneDevis("decoupe", "Découpe panneaux PPSM", D("50"), "M", D("3.88")),
            LigneDevis("rouleau", "Bande de chant ABS verte, rouleau 75 m", D("1"), "RL", D("51.00")),
            LigneDevis("placage", "Placage de chant vert", D("50"), "M", D("4.43")),
        ),
    ),
    ArticleDevis(
        code="1911/103597",
        materiau="PlancheFond",
        plaques=2,
        total_ttc=D("176.12"),
        lignes=(
            LigneDevis("panneau", "Panneau MDF prépeint blanc 244×122 cm", D("5.953"), "M2", D("8.33")),
            LigneDevis("decoupe", "Découpe panneaux bruts", D("30"), "M", D("3.24")),
        ),
    ),
    ArticleDevis(
        code="1911/103598",
        materiau="PlanchePlanFin",
        plaques=1,
        total_ttc=D("392.47"),
        lignes=(
            LigneDevis("panneau", "Plan compact HPL 360×65 cm, facturé au mètre linéaire", D("3.600"), "M", D("86.54")),
            LigneDevis("decoupe", "Découpe panneaux PPSM", D("4"), "M", D("3.88")),
        ),
    ),
    ArticleDevis(
        code="1911/103599",
        materiau="PlanchePlan",
        plaques=1,
        total_ttc=D("300.73"),
        lignes=(
            LigneDevis("panneau", "Plan postformé 410×65 cm, facturé au mètre linéaire", D("4.100"), "M", D("59.23")),
            LigneDevis("decoupe", "Découpe panneaux PPSM", D("2"), "M", D("3.88")),
        ),
    ),
)

ARTICLES_PAR_MATERIAU = {article.materiau: article for article in ARTICLES_DEVIS}
TOTAL_TTC_DEVIS = sum((article.total_ttc for article in ARTICLES_DEVIS), ZERO)
CATEGORIES = ("panneau", "decoupe", "rouleau", "placage", "autre")


def generer_markdown() -> str:
    lignes = [
        "# Détail du devis Dispano n° 2037091955",
        "",
        "Les prix unitaires et les totaux de lignes ci-dessous sont calculés en HT, "
        "puis convertis en TTC avec une TVA de 20 % et arrondis au centime. "
        "Les totaux des articles reprennent les montants du devis ; la ligne "
        "« ajustement » rend visibles les éventuels écarts d’arrondi ou de facturation.",
        "",
    ]
    for article in ARTICLES_DEVIS:
        lignes.extend([
            f"## {article.code} — {article.materiau}",
            "",
            "| Catégorie | Désignation | Quantité | Unité | PU HT | Total HT | Total TTC |",
            "|---|---|---:|---|---:|---:|---:|",
        ])
        for ligne in article.lignes:
            lignes.append(
                f"| {ligne.categorie} | {ligne.designation} | {ligne.quantite} | "
                f"{ligne.unite} | {euros(ligne.prix_unitaire_ht)} € | "
                f"{euros(ligne.total_ht)} € | {euros(ligne.total_ttc)} € |"
            )
        lignes.extend([
            f"| | **Total des lignes recalculé** | | | | | **{euros(article.total_calcule_ttc)} €** |",
            f"| | **Ajustement devis** | | | | | **{euros(article.ajustement_ttc)} €** |",
            f"| | **Total article devis** | | | | | **{euros(article.total_ttc)} €** |",
            "",
        ])
    lignes.extend([
        "## Total du devis",
        "",
        "| Poste | Montant |",
        "|---|---:|",
        f"| Total HT | {euros(TOTAL_HT_DEVIS)} € |",
        f"| TVA 20 % | {euros(TOTAL_TVA_DEVIS)} € |",
        f"| **Total TTC** | **{euros(TOTAL_TTC_DEVIS)} €** |",
        "",
        "Les éco-contributions mentionnées dans le devis sont comprises dans ses "
        "totaux. Le présent document ne rajoute pas de ligne afin de ne pas "
        "les compter deux fois.",
        "",
    ])
    return "\n".join(lignes)
