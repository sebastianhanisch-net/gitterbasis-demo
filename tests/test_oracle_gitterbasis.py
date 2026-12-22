"""Orakel-Tests (DEMO-PLAYBOOK §12, ORACLE-PLAYBOOK §2): jede Kernroutine gegen einen ANDEREN Rechenweg.

* Lagrange-Gauß (`gauss_reduce`, Ganzzahldivision) gegen Brüche und gegen die Vollaufzählung des kürzesten Vektors (x bis zur Hermite-Schranke).
* Reduziertheit nach Definition, Gleichheit der Gitter über Kongruenz und Determinante.
* Nächster Gitterpunkt (`naechster_punkt`, neun Nachbarn in der reduzierten Basis) gegen die Aufzählung aller Gitterpunkte im Fenster.
* Exakter Fehleranteil (Polygonschnitt im Kern) gegen den Polygonschnitt der Referenz, gegen Probepunkte und gegen die geschlossene Formel.
* Vollperiodengenerator gegen die Ordnung durch Potenzieren."""

import math
from fractions import Fraction

import pytest

import orakel_hilfe as O
import gtb_gitter as G
import gtb_runden as R
from gtb_rng import SplitMix64


# --- Reduktion ----------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("m", [31, 101, 1021, 4093])
def test_nu2_aus_der_reduktion_gleich_der_vollaufzaehlung_fuer_alle_a(m):
    for a in range(0, m):
        g11 = G.gram(G.gauss_reduce(*G.normalform(a, m)).basis)[0]
        assert g11 == O.nu2_aufzaehlung(a, m), (m, a)


def test_nu2_bei_kleinen_moduln_auch_zusammengesetzt():
    for m in range(2, 61):
        for a in range(0, m):
            assert G.gram(G.gauss_reduce(*G.normalform(a, m)).basis)[0] == O.nu2_aufzaehlung(a, m), (m, a)


def test_nu2_bei_zwei_hoch_31_minus_1_fuer_zufalls_a():
    rng = SplitMix64(10_100_100)
    m = 2**31 - 1
    for a in R.viele_gitter(m, 40, rng):
        assert G.gram(G.gauss_reduce(*G.normalform(a, m)).basis)[0] == O.nu2_aufzaehlung(a, m), a


@pytest.mark.parametrize("m", [31, 101, 1021])
def test_reduzierte_basis_gleich_der_bruchrechnung_und_nach_definition_reduziert(m):
    for a in range(0, m):
        r = G.gauss_reduce(*G.normalform(a, m))
        b1, b2, qs = O.gauss((1, a), (0, m))
        assert (r.basis, list(r.quotienten)) == ((b1, b2), qs), (m, a)
        assert G.ist_reduziert(r.basis)
        # Definition in Brüchen: |mu| <= 1/2 und |b1| <= |b2|
        assert abs(Fraction(O.dot(b1, b2), O.dot(b1, b1))) <= Fraction(1, 2) and O.dot(b1, b1) <= O.dot(b2, b2)
        # b2 ist das zweite Minimum (kürzester Vektor außerhalb der Geraden von b1)
        if m <= 101:
            l1, l2 = O.zweites_minimum_aufzaehlung(a, m, m)
            assert (O.dot(b1, b1), O.dot(b2, b2)) == (l1, l2), (m, a)


def test_dasselbe_gitter_bei_jeder_umformung():
    """Reduzierte und zufällig umgeformte Basen erzeugen dasselbe Gitter: Vektoren erfüllen die Kongruenz, Determinante plus/minus m (Gitter gleich, auch umgekehrt: Wechselmatrix ganzzahlig)."""
    rng = SplitMix64(10_100_101)
    for m, a in ((31, 11), (101, 2), (1021, 631), (2**31 - 1, 16807)):
        gegeben = G.normalform(a, m)
        red = G.gauss_reduce(*gegeben).basis
        andere = G.zufaellige_basis(gegeben, 10, rng)
        for b in (red, andere):
            assert all((v[1] - a * v[0]) % m == 0 for v in b) and abs(b[0][0] * b[1][1] - b[0][1] * b[1][0]) == m
            U = G.wechselmatrix(gegeben, b)
            assert abs(U[0][0] * U[1][1] - U[0][1] * U[1][0]) == 1
        assert G.hermite_normalform(red) == G.hermite_normalform(andere) == gegeben
        assert G.gauss_reduce(*andere).basis[0] in (red[0], (-red[0][0], -red[0][1])) or G.gram(G.gauss_reduce(*andere).basis)[0] == G.gram(red)[0]


# --- Runden: nächster Gitterpunkt ------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("m,a", [(31, 11), (53, 8), (101, 2), (101, 10), (211, 5), (211, 100)])
def test_naechster_punkt_gleich_der_aufzaehlung(m, a):
    gegeben = G.normalform(a, m)
    red = G.gauss_reduce(*gegeben).basis
    alle = O.lattice_vectors(a, m, 4 * m)
    D = R.SKALA
    for t in R.zufallsziele(gegeben, 25, SplitMix64(10_100_102 + m + a)):
        bester = min(R.abstand2(t, v, D) for v in alle)
        assert R.abstand2(t, R.naechster_punkt(red, t, D), D) == bester, (m, a, t)
        v_g = R.punkt(gegeben, R.runden_in(gegeben, t, D))
        assert (R.abstand2(t, v_g, D) > bester) == R.ist_fehler(gegeben, red, t, D)


# --- Fehleranteil -----------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("m,a", [(31, 11), (53, 8), (101, 2), (101, 10), (211, 5), (1021, 631), (2**31 - 1, 16807)])
def test_exakter_fehleranteil_gleich_dem_polygonschnitt_der_referenz(m, a):
    gegeben = G.normalform(a, m)
    r1, r2, _ = O.gauss((1, a), (0, m))
    ref_g = O.wrong_fraction((O.dot(gegeben[0], gegeben[0]), O.dot(gegeben[0], gegeben[1]), O.dot(gegeben[1], gegeben[1])), O.voronoi_ks_from(gegeben, r1, r2))
    ref_r = O.wrong_fraction((O.dot(r1, r1), O.dot(r1, r2), O.dot(r2, r2)), O.voronoi_ks_from((r1, r2), r1, r2))
    fg, fr = R.beide_anteile(a, m)
    assert fg == ref_g and fr == ref_r
    assert fr == O.f_formel(O.dot(r1, r1), O.dot(r1, r2), O.dot(r2, r2))


@pytest.mark.parametrize("m,a", [(31, 11), (101, 2), (211, 5)])
def test_exakter_fehleranteil_gegen_probepunkte(m, a):
    gegeben = G.normalform(a, m)
    red = G.gauss_reduce(*gegeben).basis
    fg, fr = R.beide_anteile(a, m)
    assert abs(float(O.grid_fraction(red, red, 40, 3)) - float(fr)) < 0.02
    assert abs(float(O.grid_fraction(gegeben, red, 40, 4)) - float(fg)) < 0.04


def test_formel_gleich_polygonschnitt_an_335_gram_matrizen():
    """Alle reduzierten Gram-Matrizen mit g11 <= 12 und g22 <= 14 (|2 g12| <= g11 <= g22): Kernformel gegen den Polygonschnitt der Referenz; höchstens 1/6, genau 1/6 nur beim Hexagon."""
    ks9 = [(s1, s2) for s1 in (-1, 0, 1) for s2 in (-1, 0, 1) if (s1, s2) != (0, 0)]
    n = 0
    for g11 in range(1, 13):
        for g22 in range(g11, 15):
            for g12 in range(0, g11 // 2 + 1):
                exakt = O.wrong_fraction((g11, g12, g22), ks9)
                assert exakt == R.fehleranteil_formel(g11, g12, g22), (g11, g12, g22)
                assert exakt <= Fraction(1, 6)
                assert (exakt == Fraction(1, 6)) == (g11 == g22 and 2 * g12 == g11)
                n += 1
    assert n == 335


def test_formel_hexagon_und_rechter_winkel():
    ks = [(k1, k2) for k1 in range(-2, 3) for k2 in range(-2, 3) if (k1, k2) != (0, 0)]
    assert O.wrong_fraction((2, 1, 2), ks) == Fraction(1, 6) == R.fehleranteil_formel(2, 1, 2)
    assert O.wrong_fraction((1, 0, 1), ks) == O.wrong_fraction((1, 0, 9), ks) == 0
    assert R.formel_kl(Fraction(0), Fraction(0)) == 0 and R.formel_kl(Fraction(1, 2), Fraction(1, 2)) == Fraction(1, 6)


# --- Wilson-Bereich ---------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("k,n", [(0, 10), (1, 10), (5, 10), (10, 10), (30, 100), (8002, 10000)])
def test_wilson_bereich_erfuellt_die_definition(k, n):
    """Die Endpunkte lösen (p_hat - p)^2 = z^2 p (1 - p) / n; bei k = 0 beziehungsweise k = n ist ein Rand 0 beziehungsweise 1."""
    lo, hi = R.wilson(k, n, 1.2815515655446004)
    ph, z = k / n, 1.2815515655446004
    assert 0 <= lo <= ph <= hi <= 1
    for p in (lo, hi):
        if 0 < p < 1:
            assert (ph - p) ** 2 == pytest.approx(z * z * p * (1 - p) / n, rel=1e-9, abs=1e-12)
    if k == 0:
        assert lo == 0.0
    if k == n:
        assert hi == pytest.approx(1.0)


# --- Vollperiodengenerator --------------------------------------------------------------------------------------------------------------
def test_generator_status_gleich_der_ordnung_durch_potenzieren():
    for m in range(2, 80):
        for a in range(0, m):
            erwartet = "voll" if O.ist_prim_brute(m) and a % m and O.ist_primitivwurzel_brute(a, m) else "teil"
            assert G.generator_status(a, m) == erwartet, (a, m)


def test_generator_status_offen_wenn_m_minus_1_nicht_zerlegt_ist():
    m = 200008720056407                       # = 2 * 10000079 * 10000357 + 1, prim; die beiden großen Faktoren liegen über der Probedivisionsgrenze 300.000
    assert G.ist_primzahl(m) and G.primfaktoren(m - 1) == ([2], False)
    assert G.generator_status(5, m) == "offen"
    assert G.generator_status(2, m) == "teil"                                # 2 ist quadratischer Rest: 2^((m-1)/2) = 1 reicht für "teil"
    assert pow(2, (m - 1) // 2, m) == 1
