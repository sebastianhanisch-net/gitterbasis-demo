"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier.

Ein Verdikt ist eine reine Funktion (Art, Text) über Zahlen, nie über Seeds. Geprüft werden alle Zweige: besser, schlechter, gleich, kein Effekt, Ränder."""

import dataclasses
from fractions import Fraction

import pytest

import gtb_constants as C
import gtb_eingefroren as FZ
import gtb_evaluation as E


# --- Formatierung -----------------------------------------------------------------------------------------------------------------
def test_formatierung_mit_dezimalkomma_und_tausenderpunkt():
    assert E.de(0.3632, 2) == "0,36" and E.de(8.598, 1) == "8,6" and E.prozent(0.0221, 1) == "2,2 %" and E.prozent(1 / 6) == "16,7 %"
    assert E.ganz(2147483647) == "2.147.483.647" and E.ganz(31) == "31" and E.ganz(10201) == "10.201"
    assert E.vek((-3, -2)) == "(−3, −2)" and E.laenge(8.598) == "8,6" and E.laenge(123456.0) == "1,23e+05"
    assert E.bruch(Fraction(85, 3844)) == "85/3844" and E.bruch(Fraction(0)) == "0" and E.bruch(Fraction(1, 6)) == "1/6"
    assert E.bruch(Fraction(12345678901, 98765432109)).startswith("≈ ")             # zu langer Bruch: nur der Prozentwert


def test_eingabe_unlesbares_faellt_auf_die_voreinstellung_zurueck_mit_hinweis():
    assert E.gitter_aus_text("31", "11") == (31, 11, [])
    m, a, h = E.gitter_aus_text("abc", "11")
    assert (m, a) == (31, 11) and len(h) == 1 and "abc" in h[0]
    m, a, h = E.gitter_aus_text("31", "-4")
    assert (m, a) == (31, 11) and len(h) == 1
    m, a, h = E.gitter_aus_text("31", "42")
    assert (m, a) == (31, 11) and "mod m" in h[0]                                        # 42 mod 31 = 11
    m, a, h = E.gitter_aus_text("1", "0")
    assert m == 31 and len(h) == 1                                                       # m = 1 ist kein Modul
    m, a, h = E.gitter_aus_text("5", "abc")
    assert (m, a) == (5, 1) and len(h) == 1                                              # Rückfall-a muss kleiner als m sein
    assert E.gitter_aus_text(str(10**38), "7")[0] == 10**38 and E.gitter_aus_text(str(10**38 + 1), "7")[0] == 31


# --- Experiment 1 -----------------------------------------------------------------------------------------------------------------
def test_verdikt_basis_beispiel_a_nennt_linien_abstand_guete_und_beide_laengen():
    art, text = E.verdict_basis(E.analyse_basis(31, 11, 3, 7))
    assert art == "info"
    assert text == ("Die 31 Gitterpunkte im Quadrat liegen auf 4 Linien im Abstand 8,6 (Güte 0,36). "
                    "Die gegebene Basis zeigt das nicht (Längen² 122 und 961), die reduzierte schon (13 und 74).")


def test_verdikt_basis_schwellen_der_guete_sind_0_1_und_0_6():
    i = E.analyse_basis(31, 11, 0, 7)
    assert E.verdict_basis(dataclasses.replace(i, guete=0.0999))[0] == "warning"
    assert E.verdict_basis(dataclasses.replace(i, guete=0.1))[0] == "info"                 # genau 0,1: nicht mehr dünn
    assert E.verdict_basis(dataclasses.replace(i, guete=0.6))[0] == "info"                 # genau 0,6: noch mittel
    assert E.verdict_basis(dataclasses.replace(i, guete=0.6001))[0] == "success"


def test_verdikt_basis_duenn_quadrat_schon_reduziert_und_grosse_zahlen():
    art, text = E.verdict_basis(E.analyse_basis(101, 2, 0, 7))
    assert art == "warning" and "auf 2 Linien im Abstand 45,2 (Güte 0,04)" in text and "dünn" in text and "5 und 2.041" in text and "5 und 10.201" in text
    art, text = E.verdict_basis(E.analyse_basis(101, 10, 0, 7))
    assert art == "success" and "Quadratgitter" in text and "Länge² 101" in text and "101 und 10.201" in text
    art, text = E.verdict_basis(E.analyse_basis(17, 0, 0, 7))                              # a = 0: Rechteckgitter, gegebene Basis schon reduziert
    assert art == "info" and "auf 1 Linie im Abstand 17,0" in text and "schon reduziert" in text and "Längen² 1 und 289" in text
    art, text = E.verdict_basis(E.analyse_basis(2**31 - 1, 16807, 0, 7))                   # m > 2000: keine Linienzahl
    assert art == "info" and "auf parallelen Linien" in text and "Güte 0,11" in text and "Linien im Abstand 1,28e+05" in text
    art, text = E.verdict_basis(E.analyse_basis(53, 8, 0, 7))
    assert art == "success" and "auf 9 Linien" in text and "Güte 0,95" in text and "gleichmäßig" in text


def test_analyse_basis_zahlen_der_beispiele():
    i = E.analyse_basis(31, 11, 3, 7)
    assert (i.red.schritte, i.linien, round(i.guete, 4), i.probe, i.status) == (2, 4, 0.3632, True, "voll")
    assert i.hnf_gegeben == i.hnf_red == i.hnf_andere == ((1, 11), (0, 31)) and i.wechselmatrix == ((-3, 1), (-5, 2))
    assert E.analyse_basis(31, 11, 0, 7).andere is None
    assert E.analyse_basis(101, 10, 0, 7).status == "teil" and E.analyse_basis(6765, 4181, 0, 7).status == "teil" and E.analyse_basis(6765, 4181, 0, 7).linien is None


def test_schritt_text_am_beispiel_a():
    red = E.analyse_basis(31, 11, 0, 7).red
    assert E.schritt_text(red, 0) == "Ausgang: b₁ = (1, 11), b₂ = (0, 31) (Längen² 122 und 961)."
    assert E.schritt_text(red, 1) == "Schritt 1: b₁·b₂ ÷ |b₁|² = 341 ÷ 122 = 2,80, gerundet q = 3; b₂ ← b₂ − (3)·b₁ = (−3, −2)."
    assert E.schritt_text(red, 2) == ("Zuerst Tausch: b₁ = (−3, −2) ist kürzer. Schritt 2: b₁·b₂ ÷ |b₁|² = −25 ÷ 13 = −1,92, gerundet q = −2; "
                                      "b₂ ← b₂ − (−2)·b₁ = (−5, 7). Danach ist die Rundung 0: fertig.")
    assert "schon 0" in E.schritt_text(E.analyse_basis(17, 0, 0, 7).red, 0)
    # ein Fall mit abschließendem Tausch: der Text nennt ihn und das Ende
    for a in range(2, 60):
        r = E.analyse_basis(61, a, 0, 1).red
        if len(r.zustaende) > len(r.quotienten) + 1:
            assert E.schritt_text(r, len(r.zustaende) - 1).startswith("Tausch:") and "fertig" in E.schritt_text(r, len(r.zustaende) - 1)
            break


# --- Experiment 2 -----------------------------------------------------------------------------------------------------------------
def _runden(**kw):
    basis = dict(m=1021, a=7, viele=False, gitter=1, exakt_gegeben=0.5, exakt_red=0.05, bruch_gegeben=None, bruch_red=None, min_gegeben=0.5, max_red=0.05,
                 fehler_gegeben=5000, fehler_red=500, ziele=10000, wilson_gegeben=(0.49, 0.51), wilson_red=(0.04, 0.06), beispiel=None)
    basis.update(kw)
    return E.RundenInfo(**basis)


def test_verdikt_runden_reduziert_besser_nennt_beide_prozente_den_faktor_und_den_bruch():
    art, text = E.verdict_runden(_runden(bruch_gegeben=Fraction(49, 62), bruch_red=Fraction(85, 3844), exakt_gegeben=49 / 62, exakt_red=85 / 3844, m=31, a=11))
    assert art == "success"
    assert "beim Gitter m = 31, a = 11" in text and "bei 79,0 % der Ziele" in text and "bei 2,2 %" in text and "(49/62 gegen 85/3844, exakt)" in text
    assert "35,7-mal seltener, aber nicht nie" in text


def test_verdikt_runden_viele_gitter_nennt_die_zahl_der_gitter_und_kein_bruch():
    art, text = E.verdict_runden(_runden(viele=True, gitter=200, m=2**31 - 1))
    assert art == "success" and "im Mittel über 200 zufällige Gitter zu m = 2.147.483.647" in text and "(" not in text.split("Ziele")[1].split(".")[0] and "10,0-mal seltener" in text


def test_verdikt_runden_reduziert_irrt_nie_gleich_beide_null_gleich_und_schlechter():
    art, text = E.verdict_runden(_runden(exakt_gegeben=0.9, exakt_red=0.0))
    assert art == "success" and "irrt Runden hier nie" in text and "seltener" not in text
    art, text = E.verdict_runden(_runden(exakt_gegeben=0.0, exakt_red=0.0))
    assert art == "info" and "Anteil 0" in text and "Rechteckgitter" in text
    art, text = E.verdict_runden(_runden(exakt_gegeben=0.1, exakt_red=0.1))
    assert art == "info" and "Kein Unterschied" in text
    art, text = E.verdict_runden(_runden(exakt_gegeben=0.05, exakt_red=0.1))
    assert art == "warning" and "gegebene Basis besser" in text


# --- Experiment 3 -----------------------------------------------------------------------------------------------------------------
BINS = (0.0639324, 0.0710077, 0.0907589)
DUENN = Fraction(1021, 10201)


def test_formel_aus_reglern_rundet_k_auf_hundertstel_und_l_auf_zwanzigstel_von_k():
    assert E.formel_aus_reglern(0.30, 0.5) == (Fraction(3, 10), Fraction(3, 20), Fraction(18, 191))
    assert E.formel_aus_reglern(0.0, 0.5) == (0, 0, 0)
    assert E.formel_aus_reglern(0.5, 1.0) == (Fraction(1, 2), Fraction(1, 2), Fraction(1, 6))
    assert E.formel_aus_reglern(0.5, 0.0)[2] == Fraction(1, 8)                                      # l = 0: f = k/4
    assert E.formel_aus_reglern(0.29, 0.35)[0] == Fraction(29, 100)                                  # Gleitkomma 0,29 * 100 = 28,999...: gerundet


def test_verdikt_formel_allgemein_rechter_winkel_und_hexagon():
    art, text = E.verdict_formel(Fraction(3, 10), Fraction(3, 20), Fraction(18, 191), BINS, DUENN)
    assert art == "info" and "Bei k = 3/10 und l = 3/20 ist f = 18/191 = 9,4 %" in text and "Höchstens 1/6 (16,7 %)" in text
    assert "Gitter mit Güte 0,1 bis 0,3 bei 6,4 %" in text and "mit Güte 0,3 bis 0,6 bei 7,1 %" in text and "mit Güte 0,6 bis 1 bei 9,1 %" in text
    assert "die Güte allein legt den Anteil nicht fest" in text and "sehr dünnes Gitter (Güte unter 0,1)" in text
    assert "3.000 zufällige a (m = 2³¹ − 1)" in text and "m = 101, a = 2: 1021/10201 = 10,0 %" in text
    art, text = E.verdict_formel(Fraction(0), Fraction(0), Fraction(0), BINS, DUENN)
    assert art == "success" and text.startswith("Rechter Winkel (k = 0): f = 0,")
    art, text = E.verdict_formel(Fraction(1, 2), Fraction(1, 2), Fraction(1, 6), BINS, DUENN)
    assert art == "warning" and text.startswith("Hexagonales Gitter (k = l = 1/2): f = 1/6 = 16,7 %")
    art, text = E.verdict_formel(Fraction(1, 2), Fraction(1, 4), E.formel_kl(Fraction(1, 2), Fraction(1, 4)), BINS, DUENN)
    assert art == "info"                                                                           # k = 1/2, aber l < 1/2: nicht das Hexagon


def test_preset_punkte_stimmen_mit_den_beispielgittern():
    punkte = {p["name"].split(" (")[0]: p for p in E.preset_punkte()}
    assert punkte["Quadrat"]["f"] == 0 and (punkte["Quadrat"]["k"], punkte["Quadrat"]["l"]) == (0, 0)
    assert punkte["Beispiel A"]["k"] == pytest.approx(1 / 13) and punkte["Beispiel A"]["l"] == pytest.approx(1 / 74) and punkte["Beispiel A"]["f"] == pytest.approx(85 / 3844)
    assert punkte["Dünne Linien"]["f"] == pytest.approx(1021 / 10201) and punkte["Fast hexagonal"]["f"] == pytest.approx(1755 / 11236)
    assert all(0 <= p["l"] <= p["k"] <= 0.5 and p["f"] <= 1 / 6 for p in punkte.values())


# --- Experiment 4 -----------------------------------------------------------------------------------------------------------------
def test_verdikt_falle_nennt_unauffaellige_und_duenne_generatoren_mit_dem_wert():
    zeilen = E.generator_zeilen((31, 11))
    art, text = E.verdict_falle(zeilen)
    assert art == "warning"
    assert "RANDU (0,866)" in text and "65537 (0,866)" in text and "MINSTD neu (0,803)" in text and "1664525 (0,996)" in text and "Dünn: MINSTD alt (0,114)" in text
    assert "69621" not in text and "1103515245" not in text and "Ihr Gitter" not in text           # 0,614 und 0,710 liegen unter 0,8 und über 0,2; das eigene Gitter zählt nicht mit
    assert "sagt nichts über die dritte" in text


def test_verdikt_falle_schwellen_und_leerer_fall():
    zeilen = [{"name": n, "guete": g} for (n, _, _), g in zip(C.GENERATOREN, (0.8, 0.7999, 0.2, 0.1999, 0.5, 0.5, 0.5))]
    art, text = E.verdict_falle(zeilen)
    # Grenzen: 0,8 zählt als unauffällig (ab), 0,7999 nicht; 0,2 zählt nicht als dünn (unter), 0,1999 schon
    assert art == "warning" and "unauffällig (Güte ab 0,8): RANDU (0,800). Dünn: MINSTD neu (0,200)." in text
    assert "65537" not in text and "MINSTD alt" not in text
    zeilen = [{"name": n, "guete": 0.5} for n, _, _ in C.GENERATOREN]
    art, text = E.verdict_falle(zeilen)
    assert art == "info" and text.startswith("Keiner der bekannten Generatoren fällt in zwei Dimensionen auf.")


def test_verdikt_verteilung_zaehlt_unter_0_1_und_nennt_median_und_maximum():
    werte = [0.05, 0.09, 0.1, 0.3, 0.9]
    art, text = E.verdict_verteilung(werte)
    assert art == "info" and "Bei 5 zufälligen Multiplikatoren" in text and "im Median bei 0,100" in text and "2 von 5 (40,0 %) liegen unter 0,1" in text and "größte Wert ist 0,900" in text


def test_verdikt_tabelle_aus_den_eingefrorenen_zeilen():
    art, text = E.verdict_tabelle(FZ.TABELLE_BEFUND3)
    assert art == "info"
    assert "ab m = 1.021 im Mittel bei 96,8 %" in text and "m = 2.147.483.647 bei 99,998 %" in text and "6,8 % bis 8,0 %" in text and "größten Einzelfall bei 16,3 %" in text
    assert "m = 31, 101" in text and "24 von 28, 20 von 98" in text and "ab m = 1.021 ist das in dieser Messung nie der Fall" in text
    zeilen = [dict(z, gegeben_unter_087=0) for z in FZ.TABELLE_BEFUND3]
    assert "Einzelne Gitter" not in E.verdict_tabelle(zeilen)[1]


def test_generator_zeilen_haengen_das_eigene_gitter_in_der_reihenfolge_a_m_an():
    """Fund des Baus: die App rief `generator_zeilen((m, a))` mit vertauschten Werten auf; bei a = 0 gab das eine Division durch 0."""
    z = E.generator_zeilen((11, 31))[-1]
    assert z["name"].startswith("Ihr Gitter") and (z["a"], z["m"]) == (11, 31) and round(z["guete"], 4) == 0.3632 and z["schritte"] == 2
    assert E.generator_zeilen((0, 31))[-1]["g11"] == 1 and len(E.generator_zeilen()) == len(C.GENERATOREN)
