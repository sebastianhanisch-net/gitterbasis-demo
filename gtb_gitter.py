"""Kern 1: Gitter in zwei Dimensionen, Lagrange-Gauß-Reduktion, Güte, Hermite-Normalform, Basiswechsel (reine Ganzzahlen).

Ein **Gitter** ist die Menge aller ganzzahligen Kombinationen von Basisvektoren (kein Raster aus Probepunkten). Hier das Kongruenzgitter
L(a, m) = {(x, y) in Z^2 : y = a*x (mod m)} mit Determinante m. Seine gegebene Basis (1, a), (0, m) ist zugleich die Hermite-Normalform.
Alle Rechnungen laufen in Python-Ganzzahlen: auch m = 2^127 - 1 verliert keine Stelle (kein float, kein numpy).

Die Regeln sind eigene Funktionen mit expliziten Ein- und Ausgaben (DEMO-PLAYBOOK §1b); die Prüfer stehen getrennt unter tests/
(Vollaufzählung, Brüche) und teilen keinen Code mit diesem Modul."""

import math
from dataclasses import dataclass

from gtb_rng import SplitMix64

Vektor = tuple[int, int]
Basis = tuple[Vektor, Vektor]

# Hermite-Konstante der Dimension 2: gamma_2 = 2 / sqrt(3) (Lesestufe G, Literatur; die Demo rechnet nur mit ihr, sie beweist sie nicht).
HERMITE_2 = 2 / math.sqrt(3)


def dot(u: Vektor, v: Vektor) -> int:
    return u[0] * v[0] + u[1] * v[1]


def det(basis: Basis) -> int:
    (p, q), (r, s) = basis
    return p * s - q * r


def runde_div(zaehler: int, nenner: int) -> int:
    """Nächste ganze Zahl zu zaehler / nenner (nenner > 0), Halbe nach oben: floor(x + 1/2) in reiner Ganzzahlrechnung."""
    return (2 * zaehler + nenner) // (2 * nenner)


def normalform(a: int, m: int) -> Basis:
    """Gegebene Basis des Gitters y = a x (mod m): (1, a mod m), (0, m). Das ist zugleich die Hermite-Normalform."""
    return ((1, a % m), (0, m))


def im_gitter(v: Vektor, a: int, m: int) -> bool:
    return (v[1] - a * v[0]) % m == 0


def ist_basis(basis: Basis, a: int, m: int) -> bool:
    """Beide Vektoren liegen im Gitter und die Determinante ist plus oder minus m (dann erzeugen sie das ganze Gitter)."""
    return all(im_gitter(v, a, m) for v in basis) and abs(det(basis)) == m


def ist_reduziert(basis: Basis) -> bool:
    """Reduziert nach Lagrange-Gauß: |2 b1.b2| <= |b1|^2 <= |b2|^2 (das ist |mu| <= 1/2 und |b1| <= |b2|)."""
    b1, b2 = basis
    return abs(2 * dot(b1, b2)) <= dot(b1, b1) <= dot(b2, b2)


@dataclass(frozen=True)
class Reduktion:
    basis: Basis                      # reduzierte Basis (b1 kürzester Vektor, b2 zweites Minimum)
    quotienten: tuple[int, ...]       # die Quotienten q != 0 der Schritte b2 <- b2 - q b1, in der Reihenfolge der Schritte
    zustaende: tuple[Basis, ...]      # Basis vor dem ersten Schritt und nach jedem Schritt (mit anschließendem Tausch), für die Anzeige

    @property
    def schritte(self) -> int:
        """Zähleinheit: eine Subtraktion q * b1 mit q != 0."""
        return len(self.quotienten)


def gauss_reduce(b1: Vektor, b2: Vektor) -> Reduktion:
    """Lagrange-Gauß: kürzeren Vektor nach vorn, b2 um das nächste ganzzahlige Vielfache von b1 verkürzen, bis das Vielfache 0 ist."""
    qs: list[int] = []
    zustaende: list[Basis] = [(b1, b2)]
    while True:
        if dot(b1, b1) > dot(b2, b2):
            b1, b2 = b2, b1
        q = runde_div(dot(b1, b2), dot(b1, b1))
        if q == 0:
            if zustaende[-1] != (b1, b2):
                zustaende.append((b1, b2))
            return Reduktion((b1, b2), tuple(qs), tuple(zustaende))
        b2 = (b2[0] - q * b1[0], b2[1] - q * b1[1])
        qs.append(q)
        zustaende.append((b1, b2))


def gram(basis: Basis) -> tuple[int, int, int]:
    b1, b2 = basis
    return dot(b1, b1), dot(b1, b2), dot(b2, b2)


def guete(g11: int, m: int) -> float:
    """Güte S2 = lambda_1^2 / ((2/sqrt3) m) in (0, 1]; 1 = hexagonales Gitter. g11 = Länge^2 des kürzesten Vektors, m = Determinante."""
    return (g11 / m) / HERMITE_2


def hermite_schranke_gilt(g11: int, m: int) -> bool:
    """3 lambda_1^4 <= 4 det^2 (die Hermite-Schranke lambda_1^2 <= (2/sqrt3) det, ohne Wurzel in Ganzzahlen)."""
    return 3 * g11 * g11 <= 4 * m * m


def linienabstand(g11: int, m: int) -> float:
    """Die Gitterpunkte liegen auf parallelen Geraden im Abstand m / lambda_1 (lambda_1 = Länge des kürzesten Vektors)."""
    return m / math.sqrt(g11)


def linien_normale(red: Basis) -> Vektor:
    """Normalenvektor w der Linienschar, die b1 enthält: w = (b1_y, -b1_x) (b1 um 90 Grad gedreht); die Linien sind w.p = m k."""
    b1 = red[0]
    return (b1[1], -b1[0])


def punkte(a: int, m: int) -> list[Vektor]:
    """Alle Gitterpunkte im Quadrat [0, m)^2: (x, a x mod m) für x = 0 bis m - 1 (m Punkte, darunter der Nullpunkt)."""
    return [(x, a * x % m) for x in range(m)]


def linien_ids(red: Basis, m: int, pts: list[Vektor]) -> list[int]:
    """Die Nummern k der Linien w.p = m k, auf denen die Punkte pts liegen (aufsteigend, ohne Wiederholung)."""
    w = linien_normale(red)
    ks = {(w[0] * x + w[1] * y) // m for x, y in pts}
    assert all((w[0] * x + w[1] * y) % m == 0 for x, y in pts)
    return sorted(ks)


def hermite_normalform(basis: Basis) -> Basis:
    """Hermite-Normalform (Zeilenstil, obere Dreiecksform, positive Diagonale, Eintrag über der Diagonale in [0, Diagonale)): eindeutig je Gitter.
    Euklid auf der ersten Spalte, danach Vorzeichen und Rest."""
    r1, r2 = list(basis[0]), list(basis[1])
    while r2[0] != 0:
        q = r1[0] // r2[0]
        r1 = [r1[0] - q * r2[0], r1[1] - q * r2[1]]
        r1, r2 = r2, r1
    if r1[0] < 0:
        r1 = [-r1[0], -r1[1]]
    if r2[1] < 0:
        r2 = [-r2[0], -r2[1]]
    r1[1] %= r2[1]
    return ((r1[0], r1[1]), (r2[0], r2[1]))


def wechselmatrix(alt: Basis, neu: Basis) -> tuple[tuple[int, int], tuple[int, int]]:
    """Ganzzahlige Matrix U mit neu = U * alt (Zeilen): U_i = Koordinaten von neu_i in der Basis alt. Determinante von U ist plus oder minus 1."""
    d = det(alt)
    (p, q), (r, s) = alt
    zeilen = []
    for v in neu:
        z1, z2 = v[0] * s - v[1] * r, p * v[1] - q * v[0]
        assert z1 % d == 0 and z2 % d == 0
        zeilen.append((z1 // d, z2 // d))
    return (zeilen[0], zeilen[1])


def zufaellige_basis(basis: Basis, schritte: int, rng: SplitMix64) -> Basis:
    """Andere Basis desselben Gitters: `schritte` elementare Operationen (Tausch, Vorzeichen, b_i + q b_j mit q in -3..3, q != 0), gezogen aus rng.
    Jede Operation hat Determinante plus oder minus 1, das Gitter bleibt dasselbe."""
    b1, b2 = basis
    for _ in range(schritte):
        art = rng.below(4)
        if art == 0:
            b1, b2 = b2, b1
        elif art == 1:
            if rng.below(2):
                b1 = (-b1[0], -b1[1])
            else:
                b2 = (-b2[0], -b2[1])
        else:
            q = rng.below(6) - 3
            q = q + 1 if q >= 0 else q            # -3, -2, -1, 1, 2, 3
            if art == 2:
                b1 = (b1[0] + q * b2[0], b1[1] + q * b2[1])
            else:
                b2 = (b2[0] + q * b1[0], b2[1] + q * b1[1])
    return (b1, b2)


# ---------------------------------------------------------------------------------------------------------------------
# Generator: Vollperiode (Primzahl m und Primitivwurzel a)
# ---------------------------------------------------------------------------------------------------------------------
_MR_BASEN = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)  # deterministisch für n < 3,3 * 10^24, darüber ein sehr guter Wahrscheinlichkeitstest


def ist_primzahl(n: int) -> bool:
    if n < 2:
        return False
    for p in _MR_BASEN:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in _MR_BASEN:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def primfaktoren(n: int, grenze: int = 300_000) -> tuple[list[int], bool]:
    """(Primfaktoren ohne Vielfachheit, vollständig?) durch Probedivision bis `grenze`; ein Rest > 1 ist nur dann vollständig, wenn er prim ist."""
    faktoren: list[int] = []
    p = 2
    while p <= grenze and p * p <= n:
        if n % p == 0:
            faktoren.append(p)
            while n % p == 0:
                n //= p
        p += 1 if p == 2 else 2
    if n == 1:
        return faktoren, True
    if p * p > n or ist_primzahl(n):
        faktoren.append(n)
        return faktoren, True
    return faktoren, False


def generator_status(a: int, m: int) -> str:
    """'voll' (m prim, a Primitivwurzel: die Folge x -> a x mod m hat Periode m - 1 und durchläuft alle Punkte des Gitters außer dem Nullpunkt),
    'teil' (sicher keine Vollperiode: m nicht prim oder a keine Primitivwurzel), 'offen' (m - 1 nicht in Primfaktoren zerlegt, nicht entschieden)."""
    if not ist_primzahl(m):
        return "teil"
    a %= m
    if a == 0:
        return "teil"
    faktoren, vollstaendig = primfaktoren(m - 1)
    if not vollstaendig:
        # ein Primfaktor, bei dem a^((m-1)/p) = 1 ist, reicht für 'teil'; sonst bleibt es offen
        if any(pow(a, (m - 1) // p, m) == 1 for p in faktoren):
            return "teil"
        return "offen"
    return "voll" if all(pow(a, (m - 1) // p, m) != 1 for p in faktoren) else "teil"
