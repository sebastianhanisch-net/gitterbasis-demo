"""Unabhängige Referenzrechnung für die Orakel-Tests (teilt keinen Code mit den gtb_*-Modulen): Brüche, Vollaufzählung, Probepunkte.

Herkunft: das Handbeispiel-Skript der Planung (von Hand nachrechenbare Zahlen), hier als Hilfsmodul. Jede Funktion rechnet auf einem anderen Weg als der Kern:
Lagrange-Gauß mit Fraction statt mit Ganzzahldivision, kürzester Vektor durch Aufzählen statt durch Reduktion, Fehleranteil durch Polygonschnitt von Hand
und durch Zählen an Probepunkten, Hermite-Normalform durch eigene Zeilenumformung."""

import math
from fractions import Fraction


def rnd(fr):
    """Nächste ganze Zahl zu einem Bruch, Halbe nach oben."""
    return math.floor(fr + Fraction(1, 2))


def dot(u, v):
    return u[0] * v[0] + u[1] * v[1]


def gauss(b1, b2):
    """Lagrange-Gauß mit Brüchen; Rückgabe (b1, b2, Liste der Quotienten ungleich 0)."""
    qs = []
    while True:
        if dot(b1, b1) > dot(b2, b2):
            b1, b2 = b2, b1
        q = rnd(Fraction(dot(b1, b2), dot(b1, b1)))
        if q == 0:
            return b1, b2, qs
        b2 = (b2[0] - q * b1[0], b2[1] - q * b1[1])
        qs.append(q)


def lattice_vectors(a, m, R):
    """Alle Vektoren (x, y) mit y = a x mod m (zu y gehören alle y + k m) und |x|, |y| <= R."""
    out = []
    for x in range(-R, R + 1):
        y0 = a * x % m                       # kleinster nichtnegativer Vertreter
        y = y0 - ((y0 + R) // m) * m         # kleinster Vertreter >= -R
        while y <= R:
            out.append((x, y))
            y += m
    return out


def nu2_aufzaehlung(a, m):
    """Längenquadrat des kürzesten Vektors des Gitters y = a x mod m durch Aufzählen aller x bis floor(sqrt(2 m / sqrt 3)) + 2 (Hermite-Schranke)."""
    schranke = math.isqrt(int(2 / math.sqrt(3) * m) + 1) + 2
    best = None
    for x in range(1, min(schranke, m) + 1):
        y = a * x % m
        y = min(y, m - y)
        d = x * x + y * y
        if best is None or d < best:
            best = d
    # der Vektor (0, m) hat Länge^2 m^2: nur zählen, wenn nichts Kürzeres gefunden wurde (a = 0)
    return best if best is not None and best <= m * m else m * m


def zweites_minimum_aufzaehlung(a, m, R):
    """Längenquadrat des kürzesten Vektors, der nicht parallel zu einem kürzesten ist (Aufzählung im Fenster |x|, |y| <= R)."""
    vs = [v for v in lattice_vectors(a, m, R) if v != (0, 0)]
    l1 = min(dot(v, v) for v in vs)
    v1 = next(v for v in vs if dot(v, v) == l1)
    return l1, min(dot(v, v) for v in vs if v[0] * v1[1] - v[1] * v1[0] != 0)


def clip(poly, a, b, d):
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


def area(poly):
    if len(poly) < 3:
        return Fraction(0)
    s = Fraction(0)
    for i in range(len(poly)):
        s += poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
    return abs(s) / 2


def wrong_fraction(G, ks):
    """Exakter Anteil des Rundungsquadrats [-1/2,1/2]^2 (Koordinaten c), dessen nächster Gitterpunkt nicht der Nullpunkt ist.
    G = Gram-Matrix (g11, g12, g22), ks = Koordinaten der Voronoi-relevanten Vektoren in dieser Basis."""
    g11, g12, g22 = (Fraction(x) for x in G)
    poly = [(Fraction(-1, 2), Fraction(-1, 2)), (Fraction(1, 2), Fraction(-1, 2)), (Fraction(1, 2), Fraction(1, 2)), (Fraction(-1, 2), Fraction(1, 2))]
    for k1, k2 in ks:
        poly = clip(poly, 2 * (k1 * g11 + k2 * g12), 2 * (k1 * g12 + k2 * g22), k1 * k1 * g11 + 2 * k1 * k2 * g12 + k2 * k2 * g22)
    return 1 - area(poly)


def coords_in(basis, v):
    """Koordinaten von v in der Basis (Brüche, Cramer)."""
    (p, q), (r, s) = basis
    det = p * s - q * r
    return (Fraction(v[0] * s - v[1] * r, det), Fraction(p * v[1] - q * v[0], det))


def voronoi_ks_from(basis, r1, r2):
    out = []
    for s1 in (-1, 0, 1):
        for s2 in (-1, 0, 1):
            if (s1, s2) != (0, 0):
                v = (s1 * r1[0] + s2 * r2[0], s1 * r1[1] + s2 * r2[1])
                c = coords_in(basis, v)
                assert c[0].denominator == 1 and c[1].denominator == 1
                out.append((int(c[0]), int(c[1])))
    return out


def hnf(rows):
    """Hermite-Normalform (Zeilenstil, obere Dreiecksform, positive Diagonale, Eintrag über der Diagonale in [0, Diagonale)) einer 2x2-Basis."""
    r1, r2 = list(rows[0]), list(rows[1])
    while r2[0] != 0:
        q = r1[0] // r2[0]
        r1 = [r1[0] - q * r2[0], r1[1] - q * r2[1]]
        r1, r2 = r2, r1
    if r1[0] < 0:
        r1 = [-r1[0], -r1[1]]
    if r2[1] < 0:
        r2 = [-r2[0], -r2[1]]
    r1[1] %= r2[1]
    return [tuple(r1), tuple(r2)]


def grid_fraction(basis, latt, N, win=4):
    """Probepunktzählung: Mittelpunkte eines N x N Netzes im Rundungsquadrat der Basis; falsch, wenn ein Gitterpunkt (ganzzahlige Kombination der
    Vektoren von `latt` bis Betrag `win`) näher liegt als der Nullpunkt. Ganzzahlig gerechnet: Ziele mit 2N skaliert."""
    (p, q), (r, s) = basis
    pts = [(i * latt[0][0] + j * latt[1][0], i * latt[0][1] + j * latt[1][1]) for i in range(-win, win + 1) for j in range(-win, win + 1)]
    wrong = 0
    for i in range(N):
        for j in range(N):
            c1, c2 = 2 * i + 1 - N, 2 * j + 1 - N          # Koordinaten c mal 2N
            tx, ty = c1 * p + c2 * r, c1 * q + c2 * s       # Ziel mal 2N
            d0 = tx * tx + ty * ty
            if any((tx - 2 * N * x) ** 2 + (ty - 2 * N * y) ** 2 < d0 for x, y in pts):
                wrong += 1
    return Fraction(wrong, N * N)


def f_formel(g11, g12, g22):
    k, l = Fraction(abs(g12), g11), Fraction(abs(g12), g22)
    return (k + l - 2 * k * l) / (4 * (1 - k * l))


def ist_primitivwurzel_brute(a, p):
    """Ordnung von a mod p durch Potenzieren; für kleine Primzahlen p."""
    x, n = a % p, 1
    while x != 1:
        x = x * a % p
        n += 1
        if n > p:
            return False
    return n == p - 1


def ist_prim_brute(n):
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))
