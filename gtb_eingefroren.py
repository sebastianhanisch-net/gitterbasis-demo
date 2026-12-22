"""Eingefrorene Messungen (Befund 3, 4 und 6 der README): exakte Fehleranteile und Schrittzahlen über zufällige Multiplikatoren.

Alles ist reine Ganzzahl- und Bruchrechnung mit SplitMix64 und deshalb auf jeder Plattform bitgleich. Die Tabellen unten stammen aus
`messe_alles()`; `python gtb_eingefroren.py --check` rechnet sie neu und vergleicht (Ausgabe `GESAMT: <n> Prüfungen, <m> Fehler`; mit `--klein` nur die Zeilen bis m = 1.021 und die Güte-Messung),
`python gtb_eingefroren.py --messen` druckt die Tabellen zum Einfügen.

Mess-Seeds (Stück 1 der Linie): ab 10 100 000. Zufalls-Seed der Zeile i der Tabelle Befund 3: SEED_BASIS + i; Güte-Messung: SEED_BASIS + 10.
Je Modul m <= 101: alle a = 2 ... m - 2; sonst 300 zufällige a, gleichverteilt in 2 ... m - 2 (nicht nur Primitivwurzeln)."""

import math
import sys
from statistics import median

from gtb_gitter import gauss_reduce, gram, guete, normalform
from gtb_rng import SplitMix64
from gtb_runden import fehleranteil_exakt, fehleranteil_formel, viele_gitter

SEED_BASIS = 10_100_000
MODULN = (31, 101, 1021, 10007, 100003, 1048573, 2147483647)
M31 = 2**31 - 1
ANZAHL_GUETE = 3000
GUETE_SEED = SEED_BASIS + 10
GUETE_BINS = ((0.1, 0.3), (0.3, 0.6), (0.6, 1.0001))   # Güte-Bereiche für die Mittel des Fehleranteils (Befund 4); Obergrenze 1,0001 schließt 1,0 ein


def _sig(x: float) -> float:
    """Auf sechs gültige Stellen gerundet: die Tabelle vergleicht gerundete Werte, nicht Binärstellen."""
    return float(f"{x:.6g}")


def messe_zeile(index: int, m: int) -> dict:
    """Eine Zeile der Tabelle Befund 3: exakte Fehleranteile beider Basen über die a des Moduls m."""
    if m <= 101:
        avals = list(range(2, m - 1))
    else:
        avals = viele_gitter(m, 300, SplitMix64(SEED_BASIS + index))
    gegeben, reduziert = [], []
    for a in avals:
        g = normalform(a, m)
        red = gauss_reduce(*g).basis
        gegeben.append(fehleranteil_exakt(g, red))
        reduziert.append(fehleranteil_formel(*gram(red)))
    n = len(avals)
    return {
        "m": m,
        "gitter": n,
        "gegeben_mittel": _sig(float(sum(gegeben) / n)),
        "gegeben_min": _sig(float(min(gegeben))),
        "reduziert_mittel": _sig(float(sum(reduziert) / n)),
        "reduziert_max": _sig(float(max(reduziert))),
        "gegeben_unter_087": sum(1 for g in gegeben if g < 0.87),
        "richtig_mal_wurzel_m_mittel": _sig(float(sum(1 - g for g in gegeben) / n) * math.sqrt(m)),
    }


def messe_guete() -> dict:
    """Befund 2, 4 und 6: Güte, Schrittzahl und Fehleranteil der reduzierten Basis über 3.000 zufällige Multiplikatoren zu m = 2^31 - 1."""
    rng = SplitMix64(GUETE_SEED)
    guetewerte, schritte, f_red = [], [], []
    for a in viele_gitter(M31, ANZAHL_GUETE, rng):
        r = gauss_reduce(*normalform(a, M31))
        g11, g12, g22 = gram(r.basis)
        guetewerte.append(guete(g11, M31))
        schritte.append(r.schritte)
        f_red.append(float(fehleranteil_formel(g11, g12, g22)))
    n = len(guetewerte)
    out = {
        "anzahl": n,
        "guete_median": _sig(median(guetewerte)),
        "guete_max": _sig(max(guetewerte)),
        "anteil_unter_025": _sig(sum(g < 0.25 for g in guetewerte) / n),
        "anteil_unter_01": _sig(sum(g < 0.1 for g in guetewerte) / n),
        "anteil_unter_005": _sig(sum(g < 0.05 for g in guetewerte) / n),
        "anteil_unter_001": _sig(sum(g < 0.01 for g in guetewerte) / n),
        "schritte_mittel": _sig(sum(schritte) / n),
        "schritte_max": max(schritte),
    }
    for i, (lo, hi) in enumerate(GUETE_BINS):
        werte = [f for g, f in zip(guetewerte, f_red) if lo <= g < hi]
        out[f"bin{i}_gitter"] = len(werte)
        out[f"bin{i}_f_mittel"] = _sig(sum(werte) / len(werte))
    return out


def messe_alles() -> dict:
    return {"zeilen": [messe_zeile(i, m) for i, m in enumerate(MODULN)], "guete": messe_guete()}


# --- eingefrorene Ausgabe von messe_alles() (python gtb_eingefroren.py --messen) ---------------------------------------------------
TABELLE_BEFUND3: list = [
    {'m': 31, 'gitter': 28, 'gegeben_mittel': 0.814313, 'gegeben_min': 0.700832, 'reduziert_mittel': 0.067898, 'reduziert_max': 0.104058, 'gegeben_unter_087': 24, 'richtig_mal_wurzel_m_mittel': 1.03386},
    {'m': 101, 'gitter': 98, 'gegeben_mittel': 0.899484, 'gegeben_min': 0.801485, 'reduziert_mittel': 0.0778815, 'reduziert_max': 0.146554, 'gegeben_unter_087': 20, 'richtig_mal_wurzel_m_mittel': 1.01017},
    {'m': 1021, 'gitter': 300, 'gegeben_mittel': 0.967983, 'gegeben_min': 0.903059, 'reduziert_mittel': 0.0756338, 'reduziert_max': 0.158631, 'gegeben_unter_087': 0, 'richtig_mal_wurzel_m_mittel': 1.02304},
    {'m': 10007, 'gitter': 300, 'gegeben_mittel': 0.989964, 'gegeben_min': 0.9697, 'reduziert_mittel': 0.0730387, 'reduziert_max': 0.162725, 'gegeben_unter_087': 0, 'richtig_mal_wurzel_m_mittel': 1.00397},
    {'m': 100003, 'gitter': 300, 'gegeben_mittel': 0.99673, 'gegeben_min': 0.98703, 'reduziert_mittel': 0.0764783, 'reduziert_max': 0.162283, 'gegeben_unter_087': 0, 'richtig_mal_wurzel_m_mittel': 1.03402},
    {'m': 1048573, 'gitter': 300, 'gegeben_mittel': 0.998992, 'gegeben_min': 0.997904, 'reduziert_mittel': 0.079694, 'reduziert_max': 0.158042, 'gegeben_unter_087': 0, 'richtig_mal_wurzel_m_mittel': 1.03263},
    {'m': 2147483647, 'gitter': 300, 'gegeben_mittel': 0.999979, 'gegeben_min': 0.999933, 'reduziert_mittel': 0.0748599, 'reduziert_max': 0.156862, 'gegeben_unter_087': 0, 'richtig_mal_wurzel_m_mittel': 0.975665},
]
MESSUNG_GUETE: dict = {'anzahl': 3000, 'guete_median': 0.451053, 'guete_max': 0.981233, 'anteil_unter_025': 0.271, 'anteil_unter_01': 0.103333, 'anteil_unter_005': 0.0513333, 'anteil_unter_001': 0.0116667, 'schritte_mittel': 7.19067, 'schritte_max': 12, 'bin0_gitter': 681, 'bin0_f_mittel': 0.0639324, 'bin1_gitter': 988, 'bin1_f_mittel': 0.0710077, 'bin2_gitter': 1021, 'bin2_f_mittel': 0.0907589}


def vergleiche(frisch: dict, gefroren: dict, name: str) -> list[str]:
    fehler = []
    for k in sorted(set(frisch) | set(gefroren)):
        if frisch.get(k) != gefroren.get(k):
            fehler.append(f"{name}: {k}: eingefroren {gefroren.get(k)!r}, neu gerechnet {frisch.get(k)!r}")
    return fehler


def pruefe(zeilen_nur_klein: bool = False) -> tuple[int, list[str]]:
    """Rechnet neu und vergleicht Wert für Wert. `zeilen_nur_klein`: nur die Zeilen mit m <= 1021 und die Güte-Messung."""
    fehler: list[str] = []
    n = 0
    for i, m in enumerate(MODULN):
        if zeilen_nur_klein and m > 1021:
            continue
        soll = next(z for z in TABELLE_BEFUND3 if z["m"] == m)
        fehler += vergleiche(messe_zeile(i, m), soll, f"m = {m}")
        n += len(soll)
    fehler += vergleiche(messe_guete(), MESSUNG_GUETE, "Güte-Messung")
    n += len(MESSUNG_GUETE)
    return n, fehler


if __name__ == "__main__":
    if "--messen" in sys.argv:
        alles = messe_alles()
        print("TABELLE_BEFUND3 = [")
        for z in alles["zeilen"]:
            print(f"    {z!r},")
        print("]")
        print(f"MESSUNG_GUETE = {alles['guete']!r}")
    elif "--check" in sys.argv:
        n, fehler = pruefe(zeilen_nur_klein="--klein" in sys.argv)
        for f in fehler:
            print("FEHLER", f)
        print(f"GESAMT: {n} Prüfungen, {len(fehler)} Fehler")
        sys.exit(1 if fehler else 0)
    else:
        print(__doc__)
