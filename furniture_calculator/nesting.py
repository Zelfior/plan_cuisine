"""Optimise les découpes et génère des plans SVG sans dépendance externe."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from math import ceil
from pathlib import Path
from xml.sax.saxutils import escape

from .devis import (
    ARTICLES_DEVIS,
    ARTICLES_PAR_MATERIAU,
    CATEGORIES,
    TOTAL_HT_DEVIS,
    TOTAL_TTC_DEVIS,
    TOTAL_TVA_DEVIS,
    ZERO,
    ArticleDevis,
    euros,
    generer_markdown as generer_devis_markdown,
)
from .model import (
    G1,
    G2,
    L1,
    L2,
    Planche,
    PlancheBlanc,
    PlancheFond,
    PlanchePlan,
    PlanchePlanFin,
    PlancheVert,
)
from .meubles.droite import inventaire_droite
from .meubles.gauche_bas import inventaire_gauche_bas
from .meubles.gauche_haut import inventaire_gauche_haut
from .meubles.plan_de_travail import inventaire_plan_de_travail

KERF_MM = 5.0
RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "decoupes"
EPSILON = 1e-6

MATERIAUX = {
    "PlancheBlanc": (PlancheBlanc, "#EDE6DA"),
    "PlancheVert": (PlancheVert, "#C8E6C9"),
    "PlancheFond": (PlancheFond, "#D7CCC8"),
    "PlanchePlan": (PlanchePlan, "#E0E0E0"),
    "PlanchePlanFin": (PlanchePlanFin, "#BDBDBD"),
}

PALETTE = [
    "#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2",
    "#EECA3B", "#B279A2", "#FF9DA6", "#9D755D", "#BAB0AC",
    "#1F77B4", "#FF7F0E", "#2CA02C", "#D62728", "#9467BD",
    "#8C564B", "#E377C2", "#7F7F7F", "#BCBD22", "#17BECF",
]


@dataclass(frozen=True)
class Piece:
    identifiant: int
    longueur: float
    largeur: float
    nom: str
    chant_mm: float = 0.0


@dataclass(frozen=True)
class FreeRect:
    x: float
    y: float
    w: float
    h: float


@dataclass(frozen=True)
class Placement:
    piece: Piece
    x: float
    y: float
    w: float
    h: float


@dataclass(frozen=True)
class Segment:
    orientation: str
    fixe: float
    debut: float
    fin: float
    cote: str


class Board:
    def __init__(self, largeur: float, hauteur: float):
        self.largeur = largeur
        self.hauteur = hauteur
        self.free = [FreeRect(0, 0, largeur, hauteur)]
        self.placed: list[Placement] = []

    def _score(self, rect: FreeRect, w: float, h: float, heuristique: str) -> tuple:
        reste_horizontal = abs(rect.w - w)
        reste_vertical = abs(rect.h - h)
        if heuristique == "BSSF":
            return min(reste_horizontal, reste_vertical), max(reste_horizontal, reste_vertical)
        if heuristique == "BLSF":
            return max(reste_horizontal, reste_vertical), min(reste_horizontal, reste_vertical)
        if heuristique == "BAF":
            return rect.w * rect.h - w * h, min(reste_horizontal, reste_vertical)
        return rect.y + h, rect.x

    def try_place(self, pw: float, ph: float, heuristique: str) -> tuple | None:
        meilleur = None
        for rect in self.free:
            for rotation in (False, True):
                w, h = (ph, pw) if rotation else (pw, ph)
                if w > rect.w + EPSILON or h > rect.h + EPSILON:
                    continue
                if not self._respecte_kerf(rect.x, rect.y, w, h):
                    continue
                score = self._score(rect, w, h, heuristique)
                if meilleur is None or score < meilleur[0]:
                    meilleur = score, rect, rotation, w, h
        return meilleur

    def _respecte_kerf(self, x: float, y: float, w: float, h: float) -> bool:
        for autre in self.placed:
            separes = (
                x + w + KERF_MM <= autre.x + EPSILON
                or autre.x + autre.w + KERF_MM <= x + EPSILON
                or y + h + KERF_MM <= autre.y + EPSILON
                or autre.y + autre.h + KERF_MM <= y + EPSILON
            )
            if not separes:
                return False
        return True

    def place(self, piece: Piece, rect: FreeRect, w: float, h: float) -> None:
        x, y = rect.x, rect.y
        self.placed.append(Placement(piece, x, y, w, h))
        self._split(x, y, w, h)

    def _split(self, px: float, py: float, pw: float, ph: float) -> None:
        nouveaux = []
        for rect in self.free:
            if (
                px + pw + KERF_MM <= rect.x + EPSILON
                or px >= rect.x + rect.w - EPSILON
                or py + ph + KERF_MM <= rect.y + EPSILON
                or py >= rect.y + rect.h - EPSILON
            ):
                nouveaux.append(rect)
                continue
            if px > rect.x + EPSILON:
                nouveaux.append(FreeRect(rect.x, rect.y, px - rect.x, rect.h))
            droite = px + pw + KERF_MM
            if droite < rect.x + rect.w - EPSILON:
                nouveaux.append(FreeRect(droite, rect.y, rect.x + rect.w - droite, rect.h))
            if py > rect.y + EPSILON:
                nouveaux.append(FreeRect(rect.x, rect.y, rect.w, py - rect.y))
            bas = py + ph + KERF_MM
            if bas < rect.y + rect.h - EPSILON:
                nouveaux.append(FreeRect(rect.x, bas, rect.w, rect.y + rect.h - bas))
        self.free = self._prune(nouveaux)

    @staticmethod
    def _prune(rects: list[FreeRect]) -> list[FreeRect]:
        uniques = []
        vus = set()
        for rect in rects:
            cle = tuple(round(v, 6) for v in (rect.x, rect.y, rect.w, rect.h))
            if rect.w > EPSILON and rect.h > EPSILON and cle not in vus:
                vus.add(cle)
                uniques.append(rect)
        conserves = []
        for i, a in enumerate(uniques):
            contenu = False
            for j, b in enumerate(uniques):
                if i == j:
                    continue
                if (
                    a.x >= b.x - EPSILON
                    and a.y >= b.y - EPSILON
                    and a.x + a.w <= b.x + b.w + EPSILON
                    and a.y + a.h <= b.y + b.h + EPSILON
                ):
                    contenu = True
                    break
            if not contenu:
                conserves.append(a)
        return conserves


def longueur_chant_mm(planche: Planche) -> float:
    return sum(
        planche.longueur if direction in (L1, L2) else planche.largeur
        for direction in planche.champ
    )


def collecter_pieces() -> dict[str, list[Piece]]:
    inventaires = (
        inventaire_gauche_bas,
        inventaire_gauche_haut,
        inventaire_droite,
        inventaire_plan_de_travail,
    )
    pieces: dict[str, list[Piece]] = defaultdict(list)
    identifiant = 0
    for inventaire in inventaires:
        for meuble in inventaire.meubles:
            for planche in meuble.planches:
                for _ in range(planche.compte):
                    pieces[planche.__class__.__name__].append(
                        Piece(
                            identifiant,
                            float(planche.longueur),
                            float(planche.largeur),
                            f"{meuble.nom} · {planche.nom}",
                            chant_mm=longueur_chant_mm(planche),
                        )
                    )
                    identifiant += 1
    return pieces


def dimensions_brutes_mm(classe: type) -> tuple[float, float]:
    """Convertit les dimensions en centimètres des classes Planche en millimètres."""
    return float(classe.longueur_defaut * 10), float(classe.largeur_defaut * 10)


def nest(
    pieces: list[Piece],
    largeur: float,
    hauteur: float,
    heuristique: str,
    tri: str,
    choix_planche: str,
) -> list[Board] | None:
    cles = {
        "area": lambda p: p.longueur * p.largeur,
        "max": lambda p: max(p.longueur, p.largeur),
        "min": lambda p: min(p.longueur, p.largeur),
        "width": lambda p: p.longueur,
        "height": lambda p: p.largeur,
        "perimeter": lambda p: p.longueur + p.largeur,
    }
    ordonnancement = sorted(pieces, key=cles[tri], reverse=True)
    planches: list[Board] = []

    for piece in ordonnancement:
        pw, ph = piece.longueur, piece.largeur
        candidat = None
        for index, planche in enumerate(planches):
            resultat = planche.try_place(pw, ph, heuristique)
            if resultat is None:
                continue
            if choix_planche == "first":
                candidat = index, resultat
                break
            if candidat is None or resultat[0] < candidat[1][0]:
                candidat = index, resultat

        if candidat is not None:
            index, resultat = candidat
            _, rect, _, w, h = resultat
            planches[index].place(piece, rect, w, h)
            continue

        if not (
            (pw <= largeur + EPSILON and ph <= hauteur + EPSILON)
            or (ph <= largeur + EPSILON and pw <= hauteur + EPSILON)
        ):
            return None
        planche = Board(largeur, hauteur)
        resultat = planche.try_place(pw, ph, heuristique)
        if resultat is None:
            return None
        _, rect, _, w, h = resultat
        planche.place(piece, rect, w, h)
        planches.append(planche)

    return planches


def optimiser(pieces: list[Piece], largeur: float, hauteur: float) -> list[Board] | None:
    meilleur = None
    for heuristique in ("BSSF", "BLSF", "BAF", "BL"):
        for tri in ("area", "max", "min", "width", "height", "perimeter"):
            for choix in ("first", "best"):
                planches = nest(pieces, largeur, hauteur, heuristique, tri, choix)
                if planches is not None and (
                    meilleur is None or len(planches) < len(meilleur)
                ):
                    meilleur = planches
    return meilleur


def valider(planches: list[Board], pieces: list[Piece], largeur: float, hauteur: float) -> None:
    placements = [placement for planche in planches for placement in planche.placed]
    if sorted(p.piece.identifiant for p in placements) != sorted(p.identifiant for p in pieces):
        raise ValueError("Toutes les pièces ne sont pas placées exactement une fois")

    for placement in placements:
        piece = placement.piece
        dimensions_correctes = (
            abs(placement.w - piece.longueur) <= EPSILON
            and abs(placement.h - piece.largeur) <= EPSILON
        ) or (
            abs(placement.w - piece.largeur) <= EPSILON
            and abs(placement.h - piece.longueur) <= EPSILON
        )
        if not dimensions_correctes:
            raise ValueError(f"Dimensions incorrectes pour {piece.nom}")

    for index, planche in enumerate(planches, start=1):
        for placement in planche.placed:
            if (
                placement.x < -EPSILON
                or placement.y < -EPSILON
                or placement.x + placement.w > largeur + EPSILON
                or placement.y + placement.h > hauteur + EPSILON
            ):
                raise ValueError(f"Pièce hors planche {index}: {placement.piece.nom}")
        for i, a in enumerate(planche.placed):
            for b in planche.placed[i + 1:]:
                separes = (
                    a.x + a.w + KERF_MM <= b.x + EPSILON
                    or b.x + b.w + KERF_MM <= a.x + EPSILON
                    or a.y + a.h + KERF_MM <= b.y + EPSILON
                    or b.y + b.h + KERF_MM <= a.y + EPSILON
                )
                if not separes:
                    raise ValueError(
                        f"Chevauchement ou trait de scie insuffisant sur planche {index}: "
                        f"{a.piece.nom} / {b.piece.nom}"
                    )


def fmt(valeur: float) -> str:
    return f"{valeur:.1f}".rstrip("0").rstrip(".")


def accord(nombre: int, singulier: str, pluriel: str) -> str:
    return f"{nombre} {singulier if nombre == 1 else pluriel}"


def surface(planches: list[Board]) -> float:
    return sum(p.w * p.h for planche in planches for p in planche.placed) / 1_000_000


def segments_internes(planche: Board, largeur: float, hauteur: float) -> list[Segment]:
    segments = []
    for placement in planche.placed:
        x, y, w, h = placement.x, placement.y, placement.w, placement.h
        if x > EPSILON:
            segments.append(Segment("V", x, y, y + h, "gauche"))
        if x + w < largeur - EPSILON:
            segments.append(Segment("V", x + w, y, y + h, "droite"))
        if y > EPSILON:
            segments.append(Segment("H", y, x, x + w, "haut"))
        if y + h < hauteur - EPSILON:
            segments.append(Segment("H", y + h, x, x + w, "bas"))
    return segments


def chevauchement_coupe_partagee(a: Segment, b: Segment) -> float:
    if a.orientation != b.orientation:
        return 0.0
    if a.orientation == "V":
        face_a = a.cote == "droite" and b.cote == "gauche"
        face_b = b.cote == "droite" and a.cote == "gauche"
    else:
        face_a = a.cote == "bas" and b.cote == "haut"
        face_b = b.cote == "bas" and a.cote == "haut"
    if face_a:
        distance = b.fixe - a.fixe
    elif face_b:
        distance = a.fixe - b.fixe
    else:
        return 0.0
    if abs(distance - KERF_MM) > EPSILON:
        return 0.0
    return max(0.0, min(a.fin, b.fin) - max(a.debut, b.debut))


def longueur_decoupe_mm(planches: list[Board], largeur: float, hauteur: float) -> float:
    total = 0.0
    for planche in planches:
        segments = segments_internes(planche, largeur, hauteur)
        total += sum(segment.fin - segment.debut for segment in segments)
        for index, a in enumerate(segments):
            for b in segments[index + 1:]:
                total -= chevauchement_coupe_partagee(a, b)
    if total < -EPSILON:
        raise ValueError("Longueur de découpe négative")
    return max(0.0, total)


def generer_svg(
    nom: str,
    planches: list[Board],
    largeur: float,
    hauteur: float,
    couleur: str,
    article: ArticleDevis,
) -> tuple[str, float]:
    nombre = len(planches)
    colonnes = min(3, nombre)
    lignes = ceil(nombre / colonnes)
    surface_brute = largeur * hauteur / 1_000_000
    surface_utile = surface(planches)
    remplissage = surface_utile / (nombre * surface_brute) * 100

    écart = 220
    hauteur_label = 160
    hauteur_titre = 300 if nombre == article.plaques else 350
    largeur_cellule = largeur
    hauteur_cellule = hauteur + hauteur_label
    largeur_total = colonnes * largeur_cellule + (colonnes + 1) * écart
    hauteur_total = lignes * hauteur_cellule + (lignes + 1) * écart + hauteur_titre

    parties = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{fmt(largeur_total)}" '
        f'height="{fmt(hauteur_total)}" viewBox="0 0 {fmt(largeur_total)} {fmt(hauteur_total)}" '
        f'role="img" aria-label="Plan de découpe {escape(nom)}">',
        f"<title>Plan de découpe {escape(nom)}</title>",
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{fmt(largeur_total / 2)}" y="90" font-size="72" text-anchor="middle" '
        f'font-family="sans-serif" font-weight="bold">{escape(nom)} — brut '
        f'{fmt(largeur)}×{fmt(hauteur)} mm — trait de scie {fmt(KERF_MM)} mm</text>',
        f'<text x="{fmt(largeur_total / 2)}" y="170" font-size="56" text-anchor="middle" '
        f'font-family="sans-serif" fill="#444">{accord(nombre, "planche", "planches")} '
        f'— remplissage {remplissage:.1f}%</text>',
        f'<text x="{fmt(largeur_total / 2)}" y="245" font-size="40" text-anchor="middle" '
        f'font-family="sans-serif" font-weight="bold" fill="#212121">Devis TTC : '
        f'{euros(article.total_ttc)} € — '
        f'{accord(article.plaques, "plaque facturée", "plaques facturées")}</text>',
    ]
    if nombre != article.plaques:
        parties.append(
            f'<text x="{fmt(largeur_total / 2)}" y="305" font-size="34" text-anchor="middle" '
            f'font-family="sans-serif" font-weight="bold" fill="#B71C1C">'
            f'Attention : nesting {nombre} plaques / devis {article.plaques}</text>'
        )

    for index, planche in enumerate(planches):
        ligne, colonne = divmod(index, colonnes)
        ox = écart + colonne * (largeur_cellule + écart)
        oy = hauteur_titre + écart + ligne * (hauteur_cellule + écart)
        parties.append(f'<g transform="translate({fmt(ox)},{fmt(oy)})">')
        parties.append(
            f'<rect x="0" y="0" width="{fmt(largeur)}" height="{fmt(hauteur)}" '
            f'fill="{couleur}" stroke="#212121" stroke-width="8"/>'
        )
        for index_piece, placement in enumerate(planche.placed):
            x, y, w, h = placement.x, placement.y, placement.w, placement.h
            couleur_piece = PALETTE[index_piece % len(PALETTE)]
            etiquette = escape(
                f"{placement.piece.nom} — {fmt(w)}×{fmt(h)} mm"
            )
            parties.append(f"<g><title>{etiquette}</title>")
            parties.append(
                f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" '
                f'fill="{couleur_piece}" stroke="#212121" stroke-width="2"/></g>'
            )
            if w > 280 and h > 130:
                taille = min(52, w / 7, h / 4)
                nom_piece = escape(placement.piece.nom[:26])
                parties.append(
                    f'<text x="{fmt(x + w / 2)}" y="{fmt(y + h / 2 - 10)}" '
                    f'font-size="{fmt(taille)}" text-anchor="middle" '
                    f'font-family="sans-serif" fill="#111">{nom_piece}</text>'
                )
                parties.append(
                    f'<text x="{fmt(x + w / 2)}" y="{fmt(y + h / 2 + taille)}" '
                    f'font-size="{fmt(taille * 0.85)}" text-anchor="middle" '
                    f'font-family="sans-serif" fill="#111">{fmt(w)}×{fmt(h)}</text>'
                )
        surface_planche = sum(p.w * p.h for p in planche.placed) / 1_000_000
        taux = surface_planche / surface_brute * 100
        parties.append(
            f'<text x="{fmt(largeur / 2)}" y="-40" font-size="64" text-anchor="middle" '
            f'font-family="sans-serif" font-weight="bold" fill="#212121">Planche '
            f'{index + 1}/{nombre} — {taux:.1f}% — '
            f'{accord(len(planche.placed), "pièce", "pièces")}</text>'
        )
        parties.append("</g>")

    parties.append("</svg>")
    return "".join(parties), remplissage


def generer_readme(resultats: list[dict]) -> str:
    lignes = [
        "# Plans de découpe et devis aligné",
        "",
        f"Source de facturation : devis Dispano n° 2037091955. "
        f"Total **{euros(TOTAL_TTC_DEVIS)} € TTC**, soit {euros(TOTAL_HT_DEVIS)} € HT "
        f"+ {euros(TOTAL_TVA_DEVIS)} € de TVA.",
        "",
        "Les montants facturés reprennent le devis. Le nesting sert à visualiser les "
        "dispositions et à comparer les longueurs théoriques ; les longueurs de coupe "
        "et de placage facturées sont celles du devis, pas les périmètres des pièces.",
        "",
        "[Détail ligne à ligne du devis](devis.md)",
        "",
        "Depuis la racine du dépôt, régénérez les fichiers avec :",
        "",
        "```bash",
        "python3 -m furniture_calculator.nesting",
        "```",
        "",
        "## Coûts du devis",
        "",
        "| Matériau | Panneaux TTC | Découpe TTC | Rouleaux TTC | Placage TTC | Autres TTC | Ajustement | Total TTC |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for article in ARTICLES_DEVIS:
        categories = " | ".join(
            f"{euros(article.total_categorie_ttc(categorie))} €"
            for categorie in CATEGORIES
        )
        lignes.append(
            f"| {article.materiau} | {categories} | "
            f"{euros(article.ajustement_ttc)} € | **{euros(article.total_ttc)} €** |"
        )
    categories_totales = " | ".join(
        f"**{euros(sum((article.total_categorie_ttc(categorie) for article in ARTICLES_DEVIS), ZERO))} €**"
        for categorie in CATEGORIES
    )
    ajustement_total = sum(
        (article.ajustement_ttc for article in ARTICLES_DEVIS),
        ZERO,
    )
    lignes.append(
        f"| **Total** | {categories_totales} | **{euros(ajustement_total)} €** | "
        f"**{euros(TOTAL_TTC_DEVIS)} €** |"
    )

    lignes.extend([
        "",
        "L’ajustement réconcilie la somme des lignes recalculées avec les totaux "
        "des articles du devis. Les éco-contributions sont comprises dans ces totaux.",
        "",
        "## Comparaison nesting / devis",
        "",
        "| Matériau | Plaques nesting | Plaques devis | Coupe nesting (m) | Coupe devis (m) | Chant nesting (m) | Placage devis (m) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for resultat in resultats:
        article = resultat["article"]
        if resultat.get("planches") is None:
            plaques_nesting = "—"
            decoupe_nesting = "—"
        else:
            plaques_nesting = str(len(resultat["planches"]))
            decoupe_nesting = f"{resultat['decoupe_m']:.3f}"
        lignes.append(
            f"| {resultat['nom']} | {plaques_nesting} | {article.plaques} | "
            f"{decoupe_nesting} | {article.decoupe_m:.3f} | "
            f"{resultat['chant_m']:.3f} | {article.placage_m:.3f} |"
        )

    ecarts = [
        resultat["nom"]
        for resultat in resultats
        if resultat.get("planches") is not None
        and len(resultat["planches"]) != resultat["article"].plaques
    ]
    if ecarts:
        lignes.extend([
            "",
            f"> **Attention** : le nesting et le devis diffèrent pour {', '.join(ecarts)}. "
            "La facturation reste alignée sur le devis, mais la disposition fournisseur "
            "doit être vérifiée avant commande.",
        ])

    for resultat in resultats:
        article = resultat["article"]
        lignes.extend(["", f"## {resultat['nom']}", ""])
        if resultat.get("planches") is None:
            lignes.append("Aucune disposition valide n’a été trouvée avec le format actuel.")
            continue
        lignes.extend([
            f"![Plan de découpe {resultat['nom']}]({resultat['nom']}.svg)",
            "",
            f"- **Devis** : {euros(article.total_ttc)} € TTC, "
            f"{accord(article.plaques, 'plaque facturée', 'plaques facturées')}.",
            f"- **Nesting** : {accord(len(resultat['planches']), 'plaque', 'plaques')}, "
            f"remplissage {resultat['remplissage']:.1f} %.",
            f"- **Découpe** : {resultat['decoupe_m']:.3f} m théoriques ; "
            f"{article.decoupe_m:.3f} m facturés.",
            f"- **Chant** : {resultat['chant_m']:.3f} m théoriques ; "
            f"{article.placage_m:.3f} m de placage facturés.",
        ])
        surface_brute = resultat["brut"][0] * resultat["brut"][1] / 1_000_000
        for index, planche in enumerate(resultat["planches"], start=1):
            surface_planche = sum(p.w * p.h for p in planche.placed) / 1_000_000
            decoupe_m = longueur_decoupe_mm(
                [planche], resultat["brut"][0], resultat["brut"][1]
            ) / 1000
            lignes.append(
                f"- Planche {index} : "
                f"{accord(len(planche.placed), 'pièce', 'pièces')}, "
                f"{surface_planche / surface_brute * 100:.1f} % remplie, "
                f"{decoupe_m:.3f} m de coupe théorique."
            )
    lignes.extend([
        "",
        "## Total du devis",
        "",
        f"- HT : **{euros(TOTAL_HT_DEVIS)} €**",
        f"- TVA 20 % : **{euros(TOTAL_TVA_DEVIS)} €**",
        f"- **TTC : {euros(TOTAL_TTC_DEVIS)} €**",
        "",
        "Hors quincaillerie.",
        "",
    ])
    return "\n".join(lignes)


def main() -> None:
    pieces_par_materiau = collecter_pieces()
    SORTIE.mkdir(exist_ok=True)
    resultats = []

    for nom, (classe, couleur) in MATERIAUX.items():
        pieces = pieces_par_materiau[nom]
        article = ARTICLES_PAR_MATERIAU[nom]
        brut = tuple(sorted(dimensions_brutes_mm(classe)))
        largeur, hauteur = brut
        surface_brute = brut[0] * brut[1] / 1_000_000
        surface_utile = sum(p.longueur * p.largeur for p in pieces) / 1_000_000
        borne = max(1, ceil(surface_utile / surface_brute - EPSILON))
        resultat = {
            "nom": nom,
            "article": article,
            "brut": brut,
            "pieces": len(pieces),
            "borne": borne,
            "planches": None,
            "chant_m": sum(piece.chant_mm for piece in pieces) / 1000,
        }

        planches = optimiser(pieces, largeur, hauteur)
        if planches is None:
            resultat["trop_grandes"] = [
                piece
                for piece in pieces
                if not (
                    (piece.longueur <= largeur + EPSILON and piece.largeur <= hauteur + EPSILON)
                    or (piece.largeur <= largeur + EPSILON and piece.longueur <= hauteur + EPSILON)
                )
            ]
            print(f"{nom}: aucune disposition valide")
        else:
            valider(planches, pieces, largeur, hauteur)
            svg, remplissage = generer_svg(
                nom, planches, largeur, hauteur, couleur, article
            )
            (SORTIE / f"{nom}.svg").write_text(svg, encoding="utf-8")
            resultat.update(
                planches=planches,
                remplissage=remplissage,
                decoupe_m=longueur_decoupe_mm(planches, largeur, hauteur) / 1000,
            )
            print(
                f"{nom}: nesting {accord(len(planches), 'plaque', 'plaques')} / "
                f"devis {article.plaques}, total TTC {euros(article.total_ttc)} €"
            )
        resultats.append(resultat)

    (SORTIE / "README.md").write_text(generer_readme(resultats), encoding="utf-8")
    (SORTIE / "devis.md").write_text(generer_devis_markdown(), encoding="utf-8")
    print(f"Total devis : {euros(TOTAL_TTC_DEVIS)} € TTC")
    print(f"Fichiers générés dans {SORTIE}")


if __name__ == "__main__":
    main()
