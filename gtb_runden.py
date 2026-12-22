"""Kern 2: Runden in einer Basis, nächster Gitterpunkt, exakter Fehleranteil, Formel, Stichprobe (reine Ganzzahlen und Brüche).

**Runden:** ein Ziel t hat in der Basis B die Koordinaten c = t B^-1; der Rundungspunkt ist die Summe der gerundeten Koordinaten mal Basisvektor.
**Fehler:** der Rundungspunkt hat einen größeren Abstand zum Ziel als der nächste Gitterpunkt (Gleichstand zählt als richtig).
**Fehleranteil:** Anteil der Ziele mit Fehler, Ziele gleichverteilt modulo Gitter. Er wird exakt gerechnet (Rundungsquadrat in den Koordinaten c,
geschnitten mit der Voronoi-Zelle des Nullpunkts, in Brüchen) und zur Gegenprobe an einer Stichprobe von Zielen gezählt.

Ziele der Stichprobe sind ganzzahlig skaliert (T = D * t, D = 2^32); damit bleibt jede Abstandsrechnung eine Ganzzahlrechnung."""

import math
from fractions import Fraction

from gtb_gitter import Basis, Vektor, det, gauss_reduce, gram, normalform, runde_div
from gtb_rng import SplitMix64

SKALA = 1 << 32  # D: ein Ziel ist T / D mit ganzzahligem T


def koordinaten(basis: Basis, t: tuple[int, int], d: int = 1) -> tuple[int, int, int]:
    """Koordinaten c = t B^-1 des Ziels t = T / d als (Zähler1, Zähler2, Nenner) mit Nenner > 0: c = (Z1, Z2) / Nenner."""
    (p, q), (r, s) = basis
    de = det(basis)
    z1, z2 = t[0] * s - t[1] * r, p * t[1] - q * t[0]
    if de < 0:
        z1, z2, de = -z1, -z2, -de
    return z1, z2, de * d


def runden_in(basis: Basis, t: tuple[int, int], d: int = 1) -> tuple[int, int]:
    """Gerundete Koordinaten (u1, u2) des Ziels T / d in der Basis."""
    z1, z2, n = koordinaten(basis, t, d)
    return runde_div(z1, n), runde_div(z2, n)


def punkt(basis: Basis, u: tuple[int, int]) -> Vektor:
    (b1, b2) = basis
    return (u[0] * b1[0] + u[1] * b2[0], u[0] * b1[1] + u[1] * b2[1])


def abstand2(t: tuple[int, int], v: Vektor, d: int = 1) -> int:
    """d^2 mal das Abstandsquadrat zwischen dem Ziel T / d und dem Gitterpunkt v (ganzzahlig)."""
    return (t[0] - d * v[0]) ** 2 + (t[1] - d * v[1]) ** 2


def naechster_punkt(red: Basis, t: tuple[int, int], d: int = 1) -> Vektor:
    """Ein nächster Gitterpunkt zum Ziel T / d. Mit einer REDUZIERTEN Basis genügen die neun Nachbarn des Rundungspunkts (u + {-1,0,1}^2):
    die Voronoi-Zelle liegt in den Koordinaten c innerhalb von |c1| <= 1,08 und |c2| <= 1,16, das Rundungsquadrat in |c| <= 1/2."""
    u1, u2 = runden_in(red, t, d)
    beste = None
    for s1 in (-1, 0, 1):
        for s2 in (-1, 0, 1):
            v = punkt(red, (u1 + s1, u2 + s2))
            dd = abstand2(t, v, d)
            if beste is None or dd < beste[0]:
                beste = (dd, v)
    return beste[1]


def ist_fehler(basis: Basis, red: Basis, t: tuple[int, int], d: int = 1) -> bool:
    """Runden in `basis` liefert einen Punkt, der strikt weiter vom Ziel entfernt ist als der nächste Gitterpunkt (`red` ist die reduzierte Basis)."""
    v = punkt(basis, runden_in(basis, t, d))
    return abstand2(t, v, d) > abstand2(t, naechster_punkt(red, t, d), d)


# ---------------------------------------------------------------------------------------------------------------------
# Exakter Fehleranteil
# ---------------------------------------------------------------------------------------------------------------------
def _clip(poly, a, b, d):
    """Halbebene a x + b y <= d (Sutherland-Hodgman) auf ein konvexes Polygon aus Brüchen."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp = a * p[0] + b * p[1] - d
        fq = a * q[0] + b * q[1] - d
        if fp <= 0:
            out.append(p)
        if (fp < 0 and fq > 0) or (fp > 0 and fq < 0):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def _flaeche(poly) -> Fraction:
    if len(poly) < 3:
        return Fraction(0)
    s = Fraction(0)
    for i in range(len(poly)):
        s += poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
    return abs(s) / 2


def voronoi_koordinaten(basis: Basis, red: Basis) -> list[tuple[int, int]]:
    """Die Koordinaten (in `basis`) der Vektoren s1 r1 + s2 r2, s in {-1,0,1}, der reduzierten Basis: sie enthalten alle Voronoi-relevanten Vektoren."""
    out = []
    for s1 in (-1, 0, 1):
        for s2 in (-1, 0, 1):
            if (s1, s2) != (0, 0):
                v = (s1 * red[0][0] + s2 * red[1][0], s1 * red[0][1] + s2 * red[1][1])
                z1, z2, n = koordinaten(basis, v)
                assert z1 % n == 0 and z2 % n == 0
                out.append((z1 // n, z2 // n))
    return out


def fehleranteil_exakt(basis: Basis, red: Basis) -> Fraction:
    """Exakter Anteil des Rundungsquadrats [-1/2,1/2]^2 (Koordinaten c in `basis`), dessen nächster Gitterpunkt nicht der Nullpunkt ist."""
    g11, g12, g22 = gram(basis)
    poly = [(Fraction(-1, 2), Fraction(-1, 2)), (Fraction(1, 2), Fraction(-1, 2)), (Fraction(1, 2), Fraction(1, 2)), (Fraction(-1, 2), Fraction(1, 2))]
    for k1, k2 in voronoi_koordinaten(basis, red):
        poly = _clip(poly, 2 * (k1 * g11 + k2 * g12), 2 * (k1 * g12 + k2 * g22), k1 * k1 * g11 + 2 * k1 * k2 * g12 + k2 * k2 * g22)
    return 1 - _flaeche(poly)


def fehleranteil_formel(g11: int, g12: int, g22: int) -> Fraction:
    """Geschlossene Formel für die REDUZIERTE Basis: f = (k + l - 2kl) / (4 (1 - kl)) mit k = |g12|/g11 und l = |g12|/g22 (0 <= l <= k <= 1/2)."""
    return formel_kl(Fraction(abs(g12), g11), Fraction(abs(g12), g22))


def formel_kl(k: Fraction, l: Fraction) -> Fraction:
    return (k + l - 2 * k * l) / (4 * (1 - k * l))


def beide_anteile(a: int, m: int) -> tuple[Fraction, Fraction]:
    """(gegebene Basis, reduzierte Basis): exakte Fehleranteile des Gitters y = a x mod m. Die reduzierte Basis nimmt die Formel (an 1.626 Gittern
    gleich dem Polygonschnitt, `tests/test_runden.py`), die gegebene den Polygonschnitt."""
    gegeben = normalform(a, m)
    red = gauss_reduce(*gegeben).basis
    g11, g12, g22 = gram(red)
    return fehleranteil_exakt(gegeben, red), fehleranteil_formel(g11, g12, g22)


# ---------------------------------------------------------------------------------------------------------------------
# Stichprobe
# ---------------------------------------------------------------------------------------------------------------------
def zufallsziele(basis: Basis, n: int, rng: SplitMix64) -> list[tuple[int, int]]:
    """n Ziele T (skaliert mit SKALA), gleichverteilt im Rundungsquadrat der gegebenen Basis: T = (X1 b1 + X2 b2), X_i gleichverteilt in [-D/2, D/2)."""
    (b1, b2) = basis
    ziele = []
    for _ in range(n):
        x1 = rng.below(SKALA) - SKALA // 2
        x2 = rng.below(SKALA) - SKALA // 2
        ziele.append((x1 * b1[0] + x2 * b2[0], x1 * b1[1] + x2 * b2[1]))
    return ziele


def stichprobe_fehler(a: int, m: int, n: int, rng: SplitMix64) -> tuple[int, int, int]:
    """(Fehler in der gegebenen Basis, Fehler in der reduzierten Basis, n) bei n zufälligen Zielen des Gitters y = a x mod m."""
    gegeben = normalform(a, m)
    red = gauss_reduce(*gegeben).basis
    fg = fr = 0
    for t in zufallsziele(gegeben, n, rng):
        fg += ist_fehler(gegeben, red, t, SKALA)
        fr += ist_fehler(red, red, t, SKALA)
    return fg, fr, n


def wilson(k: int, n: int, z: float = 1.2815515655446004) -> tuple[float, float]:
    """Wilson-Bereich für einen Anteil k von n; z = 1,2816 gibt den 80-%-Bereich."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    z2 = z * z
    zentrum = (p + z2 / (2 * n)) / (1 + z2 / n)
    halb = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return (0.0 if k == 0 else max(0.0, zentrum - halb)), (1.0 if k == n else min(1.0, zentrum + halb))


def zufall_unter(rng: SplitMix64, n: int) -> int:
    """Ganzzahl in 0 bis n - 1 für beliebig große n: bis 63 Bit ein Zug (`rng.below`), darüber mehrere 64-Bit-Züge mit 64 Bit Überschuss (Rest der Division;
    der Fehler ist höchstens 2^-64). Ein einzelner 64-Bit-Zug erreicht bei m = 2^127 - 1 nur die kleinsten a."""
    if n.bit_length() <= 63:
        return rng.below(n)
    woerter = (n.bit_length() + 64 + 63) // 64
    wert = 0
    for _ in range(woerter):
        wert = (wert << 64) | rng.next_u64()
    return wert % n


def viele_gitter(m: int, anzahl: int, rng: SplitMix64) -> list[int]:
    """Zufällige Multiplikatoren a, gleichverteilt in 2 bis m - 2 (nicht nur Primitivwurzeln); bei m <= 4 gibt es nur a = 1 bis m - 1."""
    if m < 5:
        return list(range(1, m))
    return [2 + zufall_unter(rng, m - 3) for _ in range(anzahl)]
