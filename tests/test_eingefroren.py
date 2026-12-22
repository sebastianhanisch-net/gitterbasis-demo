"""Eingefrorene Messungen (gtb_eingefroren.py): die Tabellen der README gegen eine vollständige Neurechnung, Aufbau, `--check` als Programm."""

import subprocess
import sys
from pathlib import Path

import pytest

import gtb_eingefroren as FZ

WURZEL = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("index", range(len(FZ.MODULN)))
def test_zeile_der_tabelle_befund_3_gleich_der_neurechnung(index):
    m = FZ.MODULN[index]
    soll = next(z for z in FZ.TABELLE_BEFUND3 if z["m"] == m)
    assert FZ.vergleiche(FZ.messe_zeile(index, m), soll, f"m = {m}") == []


def test_messung_der_guete_und_schritte_gleich_der_neurechnung():
    assert FZ.vergleiche(FZ.messe_guete(), FZ.MESSUNG_GUETE, "Güte") == []


def test_aufbau_der_tabellen():
    assert [z["m"] for z in FZ.TABELLE_BEFUND3] == list(FZ.MODULN)
    assert [z["gitter"] for z in FZ.TABELLE_BEFUND3] == [28, 98, 300, 300, 300, 300, 300]
    for z in FZ.TABELLE_BEFUND3:
        assert 0 < z["gegeben_min"] <= z["gegeben_mittel"] < 1 and 0 < z["reduziert_mittel"] <= z["reduziert_max"] <= 1 / 6
    assert FZ.MESSUNG_GUETE["anzahl"] == 3000 and sum(FZ.MESSUNG_GUETE[f"bin{i}_gitter"] for i in range(3)) <= 3000


def test_ein_geaenderter_wert_wird_gefunden():
    kaputt = dict(FZ.MESSUNG_GUETE, guete_median=0.5)
    assert len(FZ.vergleiche(FZ.messe_guete(), kaputt, "Güte")) == 1


def test_check_klein_als_programm_gibt_gesamt_aus_und_endet_mit_0():
    ergebnis = subprocess.run([sys.executable, "-X", "utf8", "-B", "gtb_eingefroren.py", "--check", "--klein"], cwd=WURZEL, capture_output=True, text=True, encoding="utf-8",
                              stdin=subprocess.DEVNULL, timeout=120)
    assert ergebnis.returncode == 0, ergebnis.stdout + ergebnis.stderr
    assert ergebnis.stdout.strip().endswith("0 Fehler") and "GESAMT: " in ergebnis.stdout and "Prüfungen, 0 Fehler" in ergebnis.stdout
