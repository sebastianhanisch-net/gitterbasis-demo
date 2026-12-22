"""Das Handbeispiel der Planung als Test: jede Zahl, die man von Hand nachrechnen kann, gegen den Kern (gtb_*) und gegen die unabhängige Referenz (orakel_hilfe).

A: x -> 11 x mod 31 (Primitivwurzel, Periode 30); B: x -> 8 x mod 53 (fast hexagonal); C: die Beispielgitter der Schnellstart-Knöpfe, RANDU und 16807 in 2D; D: Fibonacci; E: Eindeutigkeit."""

import math
from fractions import Fraction

import pytest

import orakel_hilfe as O
import gtb_gitter as G
import gtb_runden as R


def test_a_folge_und_gitterpunkte(beispiel_a):
    a, m = beispiel_a
    folge = [1]
    for _ in range(30):
        folge.append(folge[-1] * a % m)
    assert folge[:5] == [1, 11, 28, 29, 9]
    assert folge[30] == 1 and sorted(folge[:30]) == list(range(1, 31))   # Periode 30, jeder Rest 1 bis 30
    paare = {(folge[i], folge[(i + 1) % 30]) for i in range(30)}
    assert set(G.punkte(a, m)) == paare | {(0, 0)}                       # 31 Gitterpunkte im Quadrat [0, 31)^2
    assert len(G.punkte(a, m)) == 31
    assert G.generator_status(a, m) == "voll"


def test_a_reduktion_von_hand(beispiel_a):
    a, m = beispiel_a
    r = G.gauss_reduce(*G.normalform(a, m))
    assert r.quotienten == (3, -2) and r.schritte == 2                   # q = rund(341 / 122 = 2,80) = 3; q = rund(-25 / 13 = -1,92) = -2
    assert r.basis == ((-3, -2), (-5, 7))
    assert G.gram(r.basis) == (13, 1, 74) and abs(G.det(r.basis)) == 31
    assert G.gram(G.normalform(a, m)) == (122, 341, 961)
    assert O.gauss((1, 11), (0, 31)) == (r.basis[0], r.basis[1], [3, -2])
    # zweiter Weg: Aufzählung
    assert O.zweites_minimum_aufzaehlung(a, m, 14) == (13, 74)
    assert 3 * 13 ** 2 <= 4 * 31 ** 2 and G.hermite_schranke_gilt(13, 31)
    assert round(G.guete(13, 31), 4) == 0.3632


def test_a_wechselmatrix_und_normalform(beispiel_a):
    a, m = beispiel_a
    gegeben = G.normalform(a, m)
    red = G.gauss_reduce(*gegeben).basis
    assert G.wechselmatrix(gegeben, red) == ((-3, 1), (-5, 2))           # U = [[-3,1],[-5,2]], det U = -1
    U = G.wechselmatrix(gegeben, red)
    assert U[0][0] * U[1][1] - U[0][1] * U[1][0] == -1
    dritte = ((-8, 5), (-13, 12))                                         # b1 + b2, b1 + 2 b2
    assert G.ist_basis(dritte, a, m)
    assert G.hermite_normalform(red) == gegeben == G.hermite_normalform(dritte) == G.hermite_normalform(gegeben)
    assert [tuple(v) for v in O.hnf([red[0], red[1]])] == [(1, 11), (0, 31)]


def test_a_linien(beispiel_a):
    a, m = beispiel_a
    red = G.gauss_reduce(*G.normalform(a, m)).basis
    pts = G.punkte(a, m)
    w = G.linien_normale(red)
    assert sorted({(w[0] * x + w[1] * y) // m for x, y in pts}) == [-1, 0, 1, 2]                 # 4 Linien (hier w = (-2, 3), also k mit umgekehrtem Vorzeichen)
    assert sorted({(2 * x - 3 * y) // 31 for x, y in pts}) == [-2, -1, 0, 1]                      # 2x - 3y = 31 k
    assert all((2 * x - 3 * y) % 31 == 0 for x, y in pts)
    assert sorted({(7 * x + 5 * y) // 31 for x, y in pts}) == list(range(0, 12))                  # zweite Schar 7x + 5y = 31 k: 12 Linien
    assert round(G.linienabstand(13, 31), 3) == 8.598


def test_a_ziel_beide_basen(beispiel_a):
    a, m = beispiel_a
    gegeben = G.normalform(a, m)
    red = G.gauss_reduce(*gegeben).basis
    D = 10                                                                # Ziel t = (10,4; 3,7) = T / 10 mit T = (104, 37)
    T = (104, 37)
    z1, z2, n = R.koordinaten(gegeben, T, D)
    assert (Fraction(z1, n), Fraction(z2, n)) == (Fraction(52, 5), Fraction(-1107, 310))
    ug = R.runden_in(gegeben, T, D)
    assert ug == (10, -4) and R.punkt(gegeben, ug) == (10, -14)
    assert Fraction(R.abstand2(T, (10, -14), D), D * D) == Fraction(6269, 20)                       # 313,45
    z1, z2, n = R.koordinaten(red, T, D)
    assert (Fraction(z1, n), Fraction(z2, n)) == (Fraction(-913, 310), Fraction(-97, 310))
    ur = R.runden_in(red, T, D)
    assert ur == (-3, 0) and R.punkt(red, ur) == (9, 6)
    assert Fraction(R.abstand2(T, (9, 6), D), D * D) == Fraction(29, 4)                             # 7,25
    assert R.naechster_punkt(red, T, D) == (9, 6)
    assert R.ist_fehler(gegeben, red, T, D) and not R.ist_fehler(red, red, T, D)
    # zweiter Weg: Aufzählung im Fenster 80 x 80
    t = (Fraction(52, 5), Fraction(37, 10))
    cand = sorted(((t[0] - x) ** 2 + (t[1] - y) ** 2, (x, y)) for x, y in O.lattice_vectors(a, m, 40))
    assert cand[0] == (Fraction(29, 4), (9, 6)) and cand[1][0] > cand[0][0]


def test_a_exakte_fehleranteile(beispiel_a):
    a, m = beispiel_a
    fg, fr = R.beide_anteile(a, m)
    assert (fg, fr) == (Fraction(49, 62), Fraction(85, 3844))                                       # 79,0 % und 2,2 %
    assert R.fehleranteil_formel(13, 1, 74) == Fraction(85, 3844)
    # zweiter Weg: Zählung an Probepunktnetzen
    gegeben = G.normalform(a, m)
    red = G.gauss_reduce(*gegeben).basis
    assert abs(float(O.grid_fraction(red, red, 40, 3)) - float(fr)) < 0.01
    assert abs(float(O.grid_fraction(gegeben, red, 40)) - float(fg)) < 0.03


@pytest.mark.parametrize("basis,erwartet", [
    (((1, 11), (0, 31)), Fraction(49, 62)),            # Normalform
    (((1, 11), (3, 64)), Fraction(124, 137)),          # 0,905: schlechter als die Normalform
    (((1, 73), (0, 31)), Fraction(136, 149)),          # 0,913
    (((-3, -2), (-65, -33)), Fraction(248, 261)),      # 0,950: kürzester Vektor, aber b2 um 20 b1 verschoben
    (((-3, -2), (-5, 7)), Fraction(85, 3844)),         # reduziert
])
def test_a_andere_basen_desselben_gitters(basis, erwartet):
    red = G.gauss_reduce((1, 11), (0, 31)).basis
    assert G.ist_basis(basis, 11, 31)
    assert R.fehleranteil_exakt(basis, red) == erwartet


def test_b_fast_hexagonal():
    a, m = 8, 53
    assert O.ist_primitivwurzel_brute(a, m) and G.generator_status(a, m) == "voll"
    r = G.gauss_reduce(*G.normalform(a, m))
    assert r.quotienten == (7, -1) and r.basis == ((-7, -3), (-6, 5))
    assert G.gram(r.basis) == (58, 27, 61)
    assert round(G.guete(58, m), 4) == 0.9477
    assert O.zweites_minimum_aufzaehlung(a, m, 12) == (58, 61)
    fg, fr = R.beide_anteile(a, m)
    assert fr == Fraction(1755, 11236) and fg == Fraction(359, 424)                                 # 15,6 % und 84,7 %; das Hexagon hat 1/6 = 16,7 %
    assert R.fehleranteil_formel(58, 27, 61) == fr
    # Ziel c = (0,4; 0,3) in der reduzierten Basis: t = (-23/5, 3/10); Runden liefert den Nullpunkt, der nächste ist b1
    T = (-46, 3)
    D = 10
    assert R.runden_in(r.basis, T, D) == (0, 0)
    assert R.naechster_punkt(r.basis, T, D) == (-7, -3)
    assert Fraction(R.abstand2(T, (0, 0), D), D * D) == Fraction(85, 4)
    assert Fraction(R.abstand2(T, (-7, -3), D), D * D) == Fraction(333, 20)
    # an den Probepunkten (i/10, j/10), |i|, |j| <= 4 irrt Runden in der reduzierten Basis bei genau 6 von 81 Zielen
    b1, b2 = r.basis
    falsch = []
    for i in range(-4, 5):
        for j in range(-4, 5):
            T = (i * b1[0] + j * b2[0], i * b1[1] + j * b2[1])             # = 10 t mit t = (i/10) b1 + (j/10) b2
            falsch.append((i, j)) if R.ist_fehler(r.basis, r.basis, T, 10) else None
    assert sorted(falsch) == [(-4, -4), (-4, -3), (-3, -4), (3, 4), (4, 3), (4, 4)]


def test_c_beispielgitter_der_knoepfe():
    # dünne Linien m = 101, a = 2
    r = G.gauss_reduce(*G.normalform(2, 101))
    assert r.basis == ((1, 2), (-40, 21)) and G.gram(r.basis) == (5, 2, 2041)
    assert round(G.guete(5, 101), 4) == 0.0429
    fg, fr = R.beide_anteile(2, 101)
    assert (fg, fr) == (Fraction(197, 202), Fraction(1021, 10201)) and round(float(fr), 4) == 0.1001
    # Quadrat m = 101, a = 10 (10^2 = -1 mod 101)
    q = G.gauss_reduce(*G.normalform(10, 101))
    assert q.basis == ((1, 10), (-10, 1)) and G.gram(q.basis) == (101, 0, 101) and 10 * 10 % 101 == 100
    assert R.beide_anteile(10, 101) == (Fraction(9, 10), Fraction(0))
    assert G.generator_status(10, 101) == "teil" and not O.ist_primitivwurzel_brute(10, 101)
    # Hexagon aus der Formel
    assert O.f_formel(2, 1, 2) == Fraction(1, 6)


@pytest.mark.parametrize("a,m,nu2,guete", [
    (65539, 2**31, 2147221514, 0.8659),                 # RANDU: in 2D unauffällig
    (16807, 2**31 - 1, 1 + 16807 ** 2, 0.1139),         # der Vektor (1, a) ist schon der kürzeste
])
def test_c_bekannte_generatoren_in_2d(a, m, nu2, guete):
    r = G.gauss_reduce(*G.normalform(a, m))
    assert G.gram(r.basis)[0] == nu2 == O.nu2_aufzaehlung(a, m)
    assert round(G.guete(nu2, m), 4) == guete


def test_d_fibonacci():
    fib = [0, 1]
    for _ in range(100):
        fib.append(fib[-1] + fib[-2])
    assert (fib[20], fib[19]) == (6765, 4181)
    r = G.gauss_reduce(*G.normalform(4181, 6765))
    assert r.schritte == 6 and round(G.guete(G.gram(r.basis)[0], 6765), 4) == 0.7745
    assert G.gram(r.basis)[0] == O.nu2_aufzaehlung(4181, 6765)
    grosse = G.gauss_reduce(*G.normalform(fib[89], fib[90]))
    assert fib[90] == 2880067194370816120 and fib[90].bit_length() == 62 and grosse.schritte == 23
    for k in (11, 13, 17, 23):                                         # Primzahl m = F_k mit k ungerade: a = F_(k-1) hat a^2 = -1, das Gitter ist quadratisch
        assert O.ist_prim_brute(fib[k]) and (fib[k - 1] ** 2 + 1) % fib[k] == 0


def test_e_eindeutigkeit_der_reduzierten_basis_bei_m_101():
    """Zählung aller reduzierten Basen (b1, b2) in der Aufzählung: 96 Gitter haben genau 4 (Vorzeichen), 4 Gitter haben 8 (Gleichstand)."""
    verteilung = {}
    for a in range(1, 101):
        vs = [v for v in O.lattice_vectors(a, 101, 101) if v != (0, 0)]
        l1 = min(O.dot(v, v) for v in vs)
        n_red = sum(
            1
            for v1 in vs if O.dot(v1, v1) == l1
            for v2 in vs
            if abs(v1[0] * v2[1] - v1[1] * v2[0]) == 101 and O.dot(v2, v2) >= l1 and abs(2 * O.dot(v1, v2)) <= l1
        )
        verteilung[n_red] = verteilung.get(n_red, 0) + 1
    assert verteilung == {4: 96, 8: 4}
