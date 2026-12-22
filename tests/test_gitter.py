"""Eigenschaften und Randfälle des Gitterkerns (gtb_gitter): Gauß terminiert und erhält die Determinante, Schranken, Randfälle a = 0, 1, m - 1, m = 2, 3,
Gleichstand a^2 = -1, a >= m, ggT(a, m) > 1; Zufallsziehung für große Moduln; Basiswechsel."""

import math

import pytest

import orakel_hilfe as O
import gtb_gitter as G
import gtb_runden as R
from gtb_rng import SplitMix64


def test_gauss_erhaelt_determinante_und_gitter_und_haelt_die_schranken_bei_allen_a():
    for m in (2, 3, 4, 5, 6, 12, 31, 53, 97, 101, 128):
        for a in range(0, m + 3):                              # auch a >= m: das Gitter hängt nur an a mod m
            gegeben = G.normalform(a, m)
            r = G.gauss_reduce(*gegeben)
            g11, g12, g22 = G.gram(r.basis)
            assert abs(G.det(r.basis)) == m and G.ist_basis(r.basis, a, m) and G.ist_reduziert(r.basis)
            assert 3 * g11 * g11 <= 4 * m * m                  # lambda_1^4 <= (4/3) det^2 (Hermite)
            assert 3 * g11 * g22 <= 4 * m * m                  # |b1||b2| <= (2/sqrt3) det, quadriert
            assert 0 < G.guete(g11, m) <= 1 + 1e-12
            assert r.schritte == len(r.quotienten) and all(q != 0 for q in r.quotienten)


def test_ohne_schritt_ist_die_basis_schon_reduziert():
    r = G.gauss_reduce(*G.normalform(0, 17))                   # Rechteckgitter (1, 0), (0, 17)
    assert r.basis == ((1, 0), (0, 17)) and r.schritte == 0 and r.zustaende == (((1, 0), (0, 17)),)


@pytest.mark.parametrize("a,m,basis,schritte", [
    (1, 10, ((1, 1), (-5, 5)), None),     # a = 1: Gitter y = x; Länge² 2 und 50, ein Quotient
    (9, 10, ((1, -1), (5, 5)), None),     # a = m - 1: Spiegelbild
])
def test_randfaelle_a_gleich_1_und_m_minus_1(a, m, basis, schritte):
    r = G.gauss_reduce(*G.normalform(a, m))
    assert G.gram(r.basis)[0] == 2 and G.ist_basis(r.basis, a, m)
    assert O.nu2_aufzaehlung(a, m) == 2


def test_rechteckgitter_a_gleich_0_runden_ist_exakt():
    gegeben = G.normalform(0, 50)
    fg, fr = R.beide_anteile(0, 50)
    assert (fg, fr) == (0, 0) and gegeben == ((1, 0), (0, 50))


def test_kleinste_moduln():
    assert G.gauss_reduce(*G.normalform(1, 2)).basis == ((1, 1), (-1, 1)) and G.gram(G.gauss_reduce(*G.normalform(1, 2)).basis) == (2, 0, 2)
    for m in (2, 3):
        for a in range(m):
            assert G.ist_basis(G.gauss_reduce(*G.normalform(a, m)).basis, a, m)
    assert G.generator_status(1, 2) == "voll"                 # m = 2: a = 1 hat die Periode 1 = m - 1
    assert G.generator_status(2, 3) == "voll" and G.generator_status(1, 3) == "teil"


def test_gleichstand_a_quadrat_gleich_minus_1_gibt_ein_quadratgitter():
    for m, a in ((5, 2), (13, 5), (17, 4), (101, 10)):
        assert (a * a + 1) % m == 0
        r = G.gauss_reduce(*G.normalform(a, m))
        g11, g12, g22 = G.gram(r.basis)
        assert g12 == 0 and g11 == g22 == m
        assert R.beide_anteile(a, m)[1] == 0                                              # reduziert: Runden irrt nie
        assert R.fehleranteil_formel(g11, g12, g22) == 0


def test_a_groesser_gleich_m_und_gemeinsamer_teiler():
    assert G.normalform(11 + 31, 31) == G.normalform(11, 31) == ((1, 11), (0, 31))
    r = G.gauss_reduce(*G.normalform(6, 9))                    # ggT(6, 9) = 3: Gitter y = 6 x mod 9, Determinante 9
    assert G.ist_basis(r.basis, 6, 9) and G.gram(r.basis)[0] == O.nu2_aufzaehlung(6, 9)
    assert G.generator_status(6, 9) == "teil" and G.generator_status(0, 7) == "teil"


def test_quotient_rundet_halbe_nach_oben():
    assert [G.runde_div(p, 2) for p in (-3, -1, 1, 3)] == [-1, 0, 1, 2]       # -1,5 -> -1; -0,5 -> 0; 0,5 -> 1; 1,5 -> 2
    assert G.runde_div(341, 122) == 3 and G.runde_div(-25, 13) == -2 and G.runde_div(0, 5) == 0


def test_zufaellige_basis_null_schritte_ist_die_ausgangsbasis_und_bleibt_im_gitter():
    gegeben = G.normalform(11, 31)
    assert G.zufaellige_basis(gegeben, 0, SplitMix64(1)) == gegeben
    for seed in range(40):
        b = G.zufaellige_basis(gegeben, 10, SplitMix64(seed))
        assert G.ist_basis(b, 11, 31)
        assert G.hermite_normalform(b) == gegeben


def test_hermite_normalform_ist_eindeutig_je_gitter():
    gegeben = G.normalform(7, 50)
    for seed in range(30):
        assert G.hermite_normalform(G.zufaellige_basis(gegeben, 8, SplitMix64(seed))) == gegeben
    assert G.hermite_normalform(((6, 4), (4, 6))) == ((2, 8), (0, 10))        # Determinante 20; von Hand: (6,4) - (4,6) = (2,-2) = (2,8) mod (0,10), (4,6) - 2 (2,-2) = (0,10)
    assert G.hermite_normalform(((-3, -2), (-5, 7))) == ((1, 11), (0, 31))


def test_linienzahl_und_linienabstand():
    for m, a in ((31, 11), (101, 2), (53, 8)):
        red = G.gauss_reduce(*G.normalform(a, m)).basis
        w = G.linien_normale(red)
        pts = G.punkte(a, m)
        assert len(pts) == m and (0, 0) in pts
        assert all((w[0] * x + w[1] * y) % m == 0 for x, y in pts)             # alle Punkte liegen auf Linien w.p = m k
        assert G.linienabstand(G.gram(red)[0], m) == pytest.approx(m / math.hypot(*red[0]))


def test_zufall_unter_deckt_den_ganzen_bereich_und_bleibt_darunter():
    rng = SplitMix64(10_100_103)
    for n in (1, 2, 7, 10**6, 2**63 - 1, 2**64, 2**127 - 1, 10**38):
        werte = [R.zufall_unter(rng, n) for _ in range(60)]
        assert all(0 <= w < n for w in werte)
    gross = [R.zufall_unter(rng, 2**127 - 1) for _ in range(100)]
    assert sum(w > 2**64 for w in gross) >= 95                                  # ein einzelner 64-Bit-Zug erreichte nur die kleinsten Werte
    ein_wort = SplitMix64(9)
    assert R.zufall_unter(ein_wort, 1000) == SplitMix64(9).below(1000)          # bis 63 Bit unverändert: die eingefrorenen Tabellen bleiben gültig


def test_viele_gitter_bereich_und_kleine_moduln():
    assert R.viele_gitter(4, 10, SplitMix64(1)) == [1, 2, 3]
    a_werte = R.viele_gitter(31, 200, SplitMix64(2))
    assert len(a_werte) == 200 and all(2 <= a <= 29 for a in a_werte) and {2, 29} <= set(a_werte)
    assert all(2 <= a <= 2**127 - 3 for a in R.viele_gitter(2**127 - 1, 50, SplitMix64(3)))


def test_schritte_zaehlen_nur_subtraktionen_mit_q_ungleich_0():
    r = G.gauss_reduce(*G.normalform(11, 31))
    assert r.schritte == 2 and len(r.zustaende) == 3
    f = [0, 1]
    for _ in range(95):
        f.append(f[-1] + f[-2])
    assert G.gauss_reduce(*G.normalform(f[89], f[90])).schritte == 23
