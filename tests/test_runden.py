"""Rundung, Stichprobe und Fehleranteil (gtb_runden) über die Orakel hinaus: Formel an den 1.626 Gittern der Tabelle, Stichprobe gegen exakt, Eigenschaften."""

import math
from fractions import Fraction

import pytest

import orakel_hilfe as O
import gtb_constants as C
import gtb_eingefroren as FZ
import gtb_evaluation as E
import gtb_gitter as G
import gtb_runden as R
from gtb_rng import SplitMix64


def _multiplikatoren(index, m):
    return list(range(2, m - 1)) if m <= 101 else R.viele_gitter(m, 300, SplitMix64(FZ.SEED_BASIS + index))


def test_die_tabelle_hat_1626_gitter():
    assert sum(len(_multiplikatoren(i, m)) for i, m in enumerate(FZ.MODULN)) == 1626


@pytest.mark.parametrize("index", range(len(FZ.MODULN)))
def test_formel_gleich_polygonschnitt_je_gitter_der_tabelle(index):
    """Für die reduzierte Basis jedes Gitters der Tabelle: geschlossene Formel gleich Polygonschnitt (Kern), insgesamt 1.626 Gitter, nie über 1/6."""
    m = FZ.MODULN[index]
    for a in _multiplikatoren(index, m):
        gegeben = G.normalform(a, m)
        red = G.gauss_reduce(*gegeben).basis
        polygon = R.fehleranteil_exakt(red, red)
        assert polygon == R.fehleranteil_formel(*G.gram(red)), (m, a)
        assert polygon <= Fraction(1, 6)


def test_runden_hat_in_der_gegebenen_basis_den_nullpunkt_als_rundungspunkt():
    gegeben = G.normalform(11, 31)
    for t in R.zufallsziele(gegeben, 200, SplitMix64(10_100_110)):
        assert R.runden_in(gegeben, t, R.SKALA) == (0, 0)                  # die Ziele liegen im Rundungsquadrat der gegebenen Basis


def test_ziele_auf_gitterpunkten_sind_nie_ein_fehler():
    gegeben = G.normalform(11, 31)
    red = G.gauss_reduce(*gegeben).basis
    for v in [(1, 11), (-3, -2), (-5, 7), (9, 6), (0, 31)]:
        t = (v[0] * R.SKALA, v[1] * R.SKALA)
        assert not R.ist_fehler(gegeben, red, t, R.SKALA) and not R.ist_fehler(red, red, t, R.SKALA)
        assert R.naechster_punkt(red, t, R.SKALA) == v


def test_stichprobe_gleich_exakt_bei_200_gittern_zu_m_1021():
    """200 Gitter mal 50 Ziele (10.000 Ziele), Zufalls-Seed 10 100 030: Stichprobenanteil und Mittel der exakten Anteile weichen um weniger als 0,0043 ab (Messung der README)."""
    m = 1021
    rng = SplitMix64(10_100_030)
    exg = exr = 0.0
    fg = fr = n = 0
    for a in R.viele_gitter(m, 200, rng):
        eg, er = R.beide_anteile(a, m)
        exg, exr = exg + float(eg), exr + float(er)
        x, y, z = R.stichprobe_fehler(a, m, 50, rng)
        fg, fr, n = fg + x, fr + y, n + z
    assert n == 10_000
    assert abs(fg / n - exg / 200) < 0.0043 and abs(fr / n - exr / 200) < 0.0043      # gemessen 0,00420 (gegeben) und 0,0032 (reduziert)


def test_stichprobe_ist_bei_gleichem_seed_gleich_und_bei_anderem_seed_anders():
    a = R.stichprobe_fehler(11, 31, 500, SplitMix64(1))
    assert a == R.stichprobe_fehler(11, 31, 500, SplitMix64(1))
    assert a != R.stichprobe_fehler(11, 31, 500, SplitMix64(2))
    assert a[2] == 500 and 0 <= a[0] <= 500 and 0 <= a[1] <= 500


def test_analyse_runden_ein_gitter_und_viele_gitter():
    r1 = E.analyse_runden(31, 11, False, 7)
    assert (r1.gitter, r1.ziele) == (1, C.ZIELE_GESAMT) and (r1.bruch_gegeben, r1.bruch_red) == (Fraction(49, 62), Fraction(85, 3844))
    assert r1.wilson_gegeben[0] <= r1.fehler_gegeben / r1.ziele <= r1.wilson_gegeben[1]
    r2 = E.analyse_runden(101, 11, True, 7)
    assert (r2.gitter, r2.ziele) == (C.VIELE_GITTER, C.ZIELE_GESAMT) and r2.bruch_gegeben is None
    assert r2.min_gegeben <= r2.exakt_gegeben and r2.max_red <= 1 / 6
    assert r2.beispiel["m"] == 101 and 2 <= r2.beispiel["a"] <= 99


def test_beispielziel_nennt_den_nahesten_punkt_und_einen_fehler_der_gegebenen_basis():
    b = E.beispielziel(11, 31, SplitMix64(10_100_111))
    assert b["abstand_naechster"] <= b["abstand_reduziert"] <= b["abstand_gegeben"]
    assert b["abstand_gegeben"] > b["abstand_naechster"]                  # bei Beispiel A irrt die gegebene Basis in 79 % der Ziele: ein Fehlerfall wird gefunden
    for key in ("gegeben", "reduziert", "naechster"):
        assert G.im_gitter(b[key], 11, 31)


def test_zufallsziele_liegen_gleichverteilt_im_rundungsquadrat():
    gegeben = G.normalform(7, 50)
    ziele = R.zufallsziele(gegeben, 4000, SplitMix64(10_100_112))
    cs = [R.koordinaten(gegeben, t, R.SKALA) for t in ziele]
    c1 = [z1 / n for z1, z2, n in cs]
    c2 = [z2 / n for z1, z2, n in cs]
    assert all(-0.5 <= c < 0.5 for c in c1 + c2)
    assert abs(sum(c1) / len(c1)) < 0.02 and abs(sum(c2) / len(c2)) < 0.02                  # Mittel 0 bei Standardabweichung 0,29 / sqrt(4000) = 0,0046 (4 SE)
    assert abs(sum(c * c for c in c1) / len(c1) - 1 / 12) < 0.01                             # Varianz 1/12


def test_koordinaten_runden_ist_der_rundungspunkt_in_der_basis():
    red = G.gauss_reduce(*G.normalform(11, 31)).basis
    t = (104, 37)
    z1, z2, n = R.koordinaten(red, t, 10)
    assert (Fraction(z1, n), Fraction(z2, n)) == tuple(O.coords_in(red, (Fraction(104, 10), Fraction(37, 10))))
    assert R.punkt(red, (1, 0)) == red[0] and R.punkt(red, (0, 2)) == (2 * red[1][0], 2 * red[1][1])
