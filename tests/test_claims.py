"""Jede Zahl der README und der App (Hinweistexte, Presets) als Test: exakt, wo sie exakt ist, sonst als Band (README-Spalte „Zahl → Test“).

Die Tabellen werden aus `gtb_eingefroren.py` gelesen (dort eingefroren und per `--check` bzw. `tests/test_eingefroren.py` neu gerechnet); die Messungen der README
(Schritte bei großem m, Generatoren) rechnet dieser Test selbst nach."""

import re
from fractions import Fraction
from pathlib import Path

import pytest

import gtb_constants as C
import gtb_eingefroren as FZ
import gtb_evaluation as E
import gtb_gitter as G
import gtb_runden as R
import gtb_texte as T
from gtb_rng import SplitMix64

WURZEL = Path(__file__).resolve().parent.parent
README = (WURZEL / "README.md").read_text(encoding="utf-8")
ZEILE = {z["m"]: z for z in FZ.TABELLE_BEFUND3}
G_ = FZ.MESSUNG_GUETE


# --- Befund 3: Fehleranteil nach m ------------------------------------------------------------------------------------------------
def test_gegebene_basis_irrt_ab_m_1021_im_mittel_bei_97_bis_99_999_prozent():
    assert 0.967 <= ZEILE[1021]["gegeben_mittel"] <= 0.969                       # „97 von 100“ bei m = 1.021
    assert ZEILE[1048573]["gegeben_mittel"] > 0.9989                              # „999 von 1000“ bei m = 1.048.573
    assert ZEILE[2147483647]["gegeben_mittel"] > 0.99997
    mitt = [ZEILE[m]["gegeben_mittel"] for m in FZ.MODULN]
    assert mitt == sorted(mitt)                                                    # wächst mit m
    assert 0.81 <= ZEILE[31]["gegeben_mittel"] <= 0.82 and 0.89 <= ZEILE[101]["gegeben_mittel"] <= 0.90


def test_reduzierte_basis_irrt_im_mittel_bei_6_8_bis_8_0_prozent_und_nie_ueber_ein_sechstel():
    mitt = [ZEILE[m]["reduziert_mittel"] for m in FZ.MODULN]
    assert 0.067 <= min(mitt) and max(mitt) <= 0.080
    assert all(ZEILE[m]["reduziert_max"] <= 1 / 6 for m in FZ.MODULN)
    assert max(ZEILE[m]["reduziert_max"] for m in FZ.MODULN) == pytest.approx(0.162725, abs=1e-6)       # größter Einzelfall in der Tabelle (m = 10.007)
    assert round(ZEILE[1021]["reduziert_max"], 3) == 0.159


def test_gegeben_unter_087_nur_bei_kleinem_m_und_der_allsatz_hat_einen_gegenfall():
    """„Bei m ab 1.021 liegt in der Tabelle kein Gitter unter 0,87“ gilt nur dort; m = 31 und 101 sind die Gegenfälle der Allaussage „gegeben irrt fast immer“."""
    assert [ZEILE[m]["gegeben_unter_087"] for m in FZ.MODULN] == [24, 20, 0, 0, 0, 0, 0]
    assert ZEILE[31]["gitter"] == 28 and ZEILE[101]["gitter"] == 98
    assert all(ZEILE[m]["gegeben_min"] >= 0.9 for m in FZ.MODULN[2:])
    assert ZEILE[31]["gegeben_min"] < 0.71
    assert G.gram(G.gauss_reduce(*G.normalform(0, 50)).basis)[0] == 1 and R.beide_anteile(0, 50)[0] == 0      # Gegenfall zu „fast immer falsch“: a = 0


def test_richtig_mal_wurzel_m_liegt_zwischen_0_97_und_1_04():
    w = [ZEILE[m]["richtig_mal_wurzel_m_mittel"] for m in FZ.MODULN]
    assert 0.975 <= min(w) and max(w) <= 1.035


# --- Befund 2/4/6: Güte, Schritte, Güteklassen --------------------------------------------------------------------------------------
def test_guete_verteilung_bei_m_2_hoch_31_minus_1():
    assert G_["anzahl"] == 3000 and 0.45 <= G_["guete_median"] <= 0.452 and 0.98 <= G_["guete_max"] < 1
    assert [round(G_[k] * 100, 1) for k in ("anteil_unter_025", "anteil_unter_01", "anteil_unter_005", "anteil_unter_001")] == [27.1, 10.3, 5.1, 1.2]
    assert G_["bin0_gitter"] + G_["bin1_gitter"] + G_["bin2_gitter"] <= 3000
    assert [round(G_[f"bin{i}_f_mittel"] * 100, 1) for i in range(3)] == [6.4, 7.1, 9.1]
    assert round(G_["schritte_mittel"], 2) == 7.19 and G_["schritte_max"] == 12


def test_schritte_alle_a_bei_m_1021_hoechstens_5():
    haeufigkeit = {}
    for a in range(1, 1021):
        s = G.gauss_reduce(*G.normalform(a, 1021)).schritte
        haeufigkeit[s] = haeufigkeit.get(s, 0) + 1
    assert haeufigkeit == {1: 43, 2: 255, 3: 467, 4: 239, 5: 16}
    assert G.gauss_reduce(*G.normalform(631, 1021)).schritte == 5 and round(G.guete(G.gram(G.gauss_reduce(*G.normalform(631, 1021)).basis)[0], 1021), 4) == 0.7846


@pytest.mark.parametrize("m,seed,mittel,maximum,je_bit", [
    (2**61 - 1, 10_100_020, 13.203, 19, 0.2164),
    (2**127 - 1, 10_100_021, 26.626, 36, 0.2097),
])
def test_schritte_wachsen_mit_der_stellenzahl_von_m(m, seed, mittel, maximum, je_bit):
    """1.000 zufällige a (Zufalls-Seed `seed`): mittlere Schrittzahl wächst mit der Bitzahl von m, etwa 0,2 Schritte je Bit."""
    s = [G.gauss_reduce(*G.normalform(a, m)).schritte for a in R.viele_gitter(m, 1000, SplitMix64(seed))]
    assert sum(s) / len(s) == pytest.approx(mittel, abs=0.0006) and max(s) == maximum
    assert sum(s) / len(s) / m.bit_length() == pytest.approx(je_bit, abs=0.0001)


# --- Befund 4: Generatoren -------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("name,nu2,guete,schritte,status", [
    ("RANDU", 2147221514, 0.8659, 2, "teil"),
    ("65537", 2147483648, 0.8660, 2, "teil"),
    ("MINSTD alt", 282475250, 0.1139, 1, "voll"),
    ("MINSTD neu", 1990735345, 0.8028, 1, "voll"),
    ("69621", 1522719629, 0.6141, 2, "voll"),
    ("1664525", 4938916874, 0.9959, 5, "teil"),
    ("1103515245", 1760809082, 0.7101, 7, "teil"),
])
def test_bekannte_generatoren_in_zwei_dimensionen(name, nu2, guete, schritte, status):
    _, a, m = next(g for g in C.GENERATOREN if g[0] == name)
    r = G.gauss_reduce(*G.normalform(a, m))
    assert G.gram(r.basis)[0] == nu2 and round(G.guete(nu2, m), 4) == guete and r.schritte == schritte
    assert G.generator_status(a, m) == status
    zeile = next(z for z in E.generator_zeilen((31, 11)) if z["name"] == name)
    assert round(zeile["guete"], 4) == guete


def test_fibonacci_gitter_6_und_23_schritte():
    assert G.gauss_reduce(*G.normalform(4181, 6765)).schritte == 6
    assert round(G.guete(G.gram(G.gauss_reduce(*G.normalform(4181, 6765)).basis)[0], 6765), 4) == 0.7745
    f = [0, 1]
    for _ in range(95):
        f.append(f[-1] + f[-2])
    r = G.gauss_reduce(*G.normalform(f[89], f[90]))
    assert r.schritte == 23 and f[90].bit_length() == 62 and round(G.guete(G.gram(r.basis)[0], f[90]), 4) == 0.7746


# --- Preset-Texte der App ---------------------------------------------------------------------------------------------------------
def test_preset_hilfetexte_nennen_nur_gemessene_zahlen():
    h = C.PRESET_HELP
    a, d, f, q, fib = list(h)
    fg, fr = R.beide_anteile(11, 31)
    assert "Güte 0,36" in h[a] and "(−3, −2)" in h[a] and round(G.guete(13, 31), 2) == 0.36
    assert "Güte 0,04" in h[d] and "10,0 %" in h[d] and round(G.guete(5, 101), 2) == 0.04 and round(float(R.beide_anteile(2, 101)[1]) * 100, 1) == 10.0
    assert "Güte 0,95" in h[f] and "15,6 %" in h[f] and "16,7 %" in h[f] and round(float(R.beide_anteile(8, 53)[1]) * 100, 1) == 15.6
    assert "10² = −1 (mod 101)" in h[q] and (10 * 10 + 1) % 101 == 0 and "Ordnung 4" in h[q] and [pow(10, k, 101) for k in (1, 2, 3, 4)] == [10, 100, 91, 1]
    assert "6 Schritte" in h[fib] and "Güte 0,77" in h[fib]


# --- README ↔ App -------------------------------------------------------------------------------------------------------------------
def test_annahmen_der_app_stehen_wortgleich_in_der_readme():
    assert T.ANNAHMEN_MARKDOWN.strip() in README


def test_readme_hat_keine_offenen_platzhalter():
    assert "TODO" not in README.replace("TODO-Einbindung", "") and "ORAKEL-STUB" not in (WURZEL / "tests" / "test_oracle_gitterbasis.py").read_text(encoding="utf-8")
    assert "Gerüst" not in README and "gtb_algorithm" not in README and "gtb_scenario" not in README


def test_readme_nennt_jede_python_datei_und_jeden_test():
    for datei in list(WURZEL.glob("*.py")) + list((WURZEL / "tests").glob("*.py")):
        if datei.name == "conftest.py":
            continue
        assert datei.name in README or datei.stem in README, datei.name
