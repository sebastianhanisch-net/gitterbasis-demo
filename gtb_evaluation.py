"""Kennzahlen, Verdikt-Logik und Auswertungen der vier Experimente.

Jedes Verdikt ist eine reine Funktion `verdict_*(...) -> (Art, Text)` über Zahlen (nie über Seeds): die App ruft `getattr(st, Art)(Text)`,
`tests/test_verdicts.py` prüft jede Schwelle und jede Zahl im Text an handgesetzten Werten."""

import math
from dataclasses import dataclass
from fractions import Fraction
from statistics import median

import gtb_constants as C
from gtb_gitter import (
    Basis,
    Reduktion,
    gauss_reduce,
    generator_status,
    gram,
    guete,
    hermite_normalform,
    ist_basis,
    ist_reduziert,
    linienabstand,
    linien_normale,
    normalform,
    punkte,
    wechselmatrix,
    zufaellige_basis,
)
from gtb_rng import SplitMix64
from gtb_runden import (
    SKALA,
    abstand2,
    beide_anteile,
    formel_kl,
    naechster_punkt,
    punkt,
    runden_in,
    stichprobe_fehler,
    viele_gitter,
    wilson,
    zufallsziele,
)


# ---------------------------------------------------------------------------------------------------------------------
# Formatierung (deutsche Dezimalkommas, Tausenderpunkte)
# ---------------------------------------------------------------------------------------------------------------------
def de(x: float, stellen: int = 2) -> str:
    return f"{x:.{stellen}f}".replace(".", ",")


def prozent(x: float, stellen: int = 1) -> str:
    return de(100 * x, stellen) + " %"


def ganz(n: int) -> str:
    """Ganzzahl mit Tausenderpunkten: 2147483647 -> 2.147.483.647."""
    return f"{n:,}".replace(",", ".")


def laenge(x: float) -> str:
    """Abstand für die Anzeige: eine Nachkommastelle bis 1000, darüber drei gültige Stellen (große Moduln)."""
    return de(x, 1) if x < 1000 else f"{x:.3g}".replace(".", ",")


def vek(v) -> str:
    return f"({v[0]}, {v[1]})".replace("-", "−")


def bruch(f: Fraction) -> str:
    """Bruch als p/q; ab 15 Stellen im Nenner nur als Prozentwert (der exakte Bruch steht dann nicht lesbar da)."""
    if f.denominator == 1:
        return str(f.numerator)
    s = f"{f.numerator}/{f.denominator}"
    return s if len(s) <= 15 else "≈ " + prozent(float(f))


# ---------------------------------------------------------------------------------------------------------------------
# Eingabe
# ---------------------------------------------------------------------------------------------------------------------
def gitter_aus_text(m_text: str, a_text: str) -> tuple[int, int, list[str]]:
    """(m, a, Hinweise): unlesbare Eingaben fallen auf die Voreinstellung zurück (mit Hinweis), a wird modulo m genommen (das Gitter hängt nur an a mod m)."""
    hinweise: list[str] = []
    m_roh, a_roh = str(m_text).strip(), str(a_text).strip()
    if not m_roh.isdigit() or not (C.M_MIN <= int(m_roh) <= C.M_MAX):
        hinweise.append(f"m = „{m_roh}“ ist keine ganze Zahl von {C.M_MIN} bis 10³⁸; es gilt m = {C.DEFAULT_M}.")
        m_roh = C.DEFAULT_M
    m = int(m_roh)
    if not a_roh.isdigit():
        hinweise.append(f"a = „{a_roh}“ ist keine ganze Zahl ≥ 0; es gilt a = {C.DEFAULT_A if m > int(C.DEFAULT_A) else 1}.")
        a_roh = C.DEFAULT_A if m > int(C.DEFAULT_A) else "1"
    a = int(a_roh)
    if a >= m:
        hinweise.append(f"a = {a} ist nicht kleiner als m: das Gitter hängt nur an a mod m, es gilt a = {a % m}.")
        a %= m
    return m, a, hinweise


@dataclass(frozen=True)
class Settings:
    m: int = int(C.DEFAULT_M)
    a: int = int(C.DEFAULT_A)
    wechsel: int = C.DEFAULT_WECHSEL
    viele: bool = C.DEFAULT_VIELE
    seed: int = C.DEFAULT_SEED


# ---------------------------------------------------------------------------------------------------------------------
# Experiment 1: dieselben Punkte, andere Basis
# ---------------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class BasisInfo:
    m: int
    a: int
    gegeben: Basis
    andere: Basis | None
    red: Reduktion
    g_red: tuple[int, int, int]
    g_gegeben: tuple[int, int, int]
    guete: float
    abstand: float                  # Abstand der Linien m / lambda_1
    linien: int | None              # Zahl der Linien mit Gitterpunkten im Quadrat [0, m)^2 (nur bis PUNKTE_MAX)
    hnf_gegeben: Basis
    hnf_red: Basis
    hnf_andere: Basis | None
    reduziert_aus_anderer: Basis | None   # Reduktion, gestartet in der anderen Basis (gleiches Ergebnis bis auf Vorzeichen und Tausch)
    probe: bool                     # alle gezeigten Basen: Vektoren im Gitter, Determinante plus/minus m
    wechselmatrix: tuple | None     # U mit reduziert = U * gegeben
    status: str                     # voll / teil / offen (Vollperiodengenerator?)


def linien_nummern(red: Basis, m: int, pts: list[tuple[int, int]]) -> list[int]:
    """Nummer j der Linie 'zweite reduzierte Koordinate = j' jedes Gitterpunkts: die Punkte liegen auf Geraden parallel zu b1 im Abstand m / |b1|."""
    d = red[0][0] * red[1][1] - red[0][1] * red[1][0]
    nummern = set()
    for x, y in pts:
        z = red[0][0] * y - red[0][1] * x
        assert z % d == 0
        nummern.add(z // d)
    return sorted(nummern)


def analyse_basis(m: int, a: int, wechsel: int, seed: int) -> BasisInfo:
    gegeben = normalform(a, m)
    red = gauss_reduce(*gegeben)
    andere = zufaellige_basis(gegeben, wechsel, SplitMix64(seed)) if wechsel > 0 else None
    g_red = gram(red.basis)
    linien = None
    if m <= C.PUNKTE_MAX:
        linien = len(linien_nummern(red.basis, m, punkte(a, m)))
    basen = [gegeben, red.basis] + ([andere] if andere else [])
    return BasisInfo(
        m=m, a=a, gegeben=gegeben, andere=andere, red=red, g_red=g_red, g_gegeben=gram(gegeben),
        guete=guete(g_red[0], m), abstand=linienabstand(g_red[0], m), linien=linien,
        hnf_gegeben=hermite_normalform(gegeben), hnf_red=hermite_normalform(red.basis),
        hnf_andere=hermite_normalform(andere) if andere else None,
        reduziert_aus_anderer=gauss_reduce(*andere).basis if andere else None,
        probe=all(ist_basis(b, a, m) for b in basen),
        wechselmatrix=wechselmatrix(gegeben, red.basis), status=generator_status(a, m),
    )


def verdict_basis(i: BasisInfo) -> tuple[str, str]:
    """Verdikt Experiment 1 (Fälle: Quadrat, schon reduziert, dünn unter Güte 0,1, mittel, gut über 0,6)."""
    g11, g12, g22 = i.g_red
    gg11, _, gg22 = i.g_gegeben
    wo = ("auf 1 Linie" if i.linien == 1 else f"auf {i.linien} Linien") if i.linien is not None else "auf parallelen Linien"
    kopf = f"Die {ganz(i.m)} Gitterpunkte im Quadrat liegen {wo} im Abstand {laenge(i.abstand)} (Güte {de(i.guete)}). "
    if i.red.schritte == 0:
        return "info", (kopf + f"Die gegebene Basis ist schon reduziert (Längen² {ganz(g11)} und {ganz(g22)}): hier ändert die Reduktion nichts.")
    zeigt = f"die gegebene Basis zeigt das nicht (Längen² {ganz(gg11)} und {ganz(gg22)}), die reduzierte schon ({ganz(g11)} und {ganz(g22)})."
    if g12 == 0 and g11 == g22:
        return "success", f"Die {ganz(i.m)} Gitterpunkte bilden ein Quadratgitter: beide reduzierten Vektoren sind gleich lang (Länge² {ganz(g11)}) und stehen senkrecht. " \
                          f"Die gegebene Basis zeigt das nicht (Längen² {ganz(gg11)} und {ganz(gg22)}); die Güte ist {de(i.guete)}."
    if i.guete < 0.1:
        return "warning", kopf + "Das Gitter ist dünn: alle Punkte liegen auf wenigen Linien, zwischen ihnen bleibt ein leerer Streifen. " + zeigt[0].upper() + zeigt[1:]
    if i.guete <= 0.6:
        return "info", kopf + zeigt[0].upper() + zeigt[1:]
    return "success", kopf + "Die Punkte verteilen sich gleichmäßig; " + zeigt


def schritt_text(red: Reduktion, i: int) -> str:
    """Text zu Schritt i der Reduktion (i = 0: Ausgangsbasis; letzter Wert: fertig). Zeigt die Rechnung mit den Zahlen der Basis."""
    n = len(red.quotienten)
    b1, b2 = red.zustaende[i]
    if i == 0:
        text = f"Ausgang: b₁ = {vek(b1)}, b₂ = {vek(b2)} (Längen² {ganz(b1[0] ** 2 + b1[1] ** 2)} und {ganz(b2[0] ** 2 + b2[1] ** 2)})."
        return text + (" Die Rundung ist schon 0: die Basis ist reduziert." if n == 0 else "")
    if i > n:
        return f"Tausch: der kürzere Vektor kommt nach vorn, b₁ = {vek(b1)}, b₂ = {vek(b2)}. Die Rundung ist 0: fertig."
    v1, v2 = red.zustaende[i - 1]
    tausch = (v1[0] ** 2 + v1[1] ** 2) > (v2[0] ** 2 + v2[1] ** 2)
    if tausch:
        v1, v2 = v2, v1
    q = red.quotienten[i - 1]
    n1 = v1[0] ** 2 + v1[1] ** 2
    skal = v1[0] * v2[0] + v1[1] * v2[1]
    text = ("Zuerst Tausch: b₁ = " + vek(v1) + " ist kürzer. " if tausch else "")
    text += f"Schritt {i}: b₁·b₂ ÷ |b₁|² = {ganz(skal)} ÷ {ganz(n1)} = {de(skal / n1)}, gerundet q = {q}; b₂ ← b₂ − ({q})·b₁ = {vek(b2)}."
    if i == n:
        text += " Danach ist die Rundung 0: fertig."
    return text.replace("-", "−")


# ---------------------------------------------------------------------------------------------------------------------
# Experiment 2: Runden, welche Basis?
# ---------------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class RundenInfo:
    m: int
    a: int
    viele: bool
    gitter: int                     # Zahl der Gitter (1 oder VIELE_GITTER)
    exakt_gegeben: float            # exakter Fehleranteil, Mittel über die Gitter
    exakt_red: float
    bruch_gegeben: Fraction | None  # nur bei einem Gitter
    bruch_red: Fraction | None
    min_gegeben: float
    max_red: float
    fehler_gegeben: int             # Stichprobe
    fehler_red: int
    ziele: int
    wilson_gegeben: tuple[float, float]
    wilson_red: tuple[float, float]
    beispiel: dict | None


def beispielziel(a: int, m: int, rng: SplitMix64, versuche: int = 400) -> dict:
    """Ein Ziel, bei dem Runden in der gegebenen Basis danebenliegt (sonst das erste Ziel), mit den Punkten beider Rundungen und dem nächsten."""
    gegeben = normalform(a, m)
    red = gauss_reduce(*gegeben).basis
    ziele = zufallsziele(gegeben, versuche, rng)
    wahl = ziele[0]
    for t in ziele:
        pg = punkt(gegeben, runden_in(gegeben, t, SKALA))
        if abstand2(t, pg, SKALA) > abstand2(t, naechster_punkt(red, t, SKALA), SKALA):
            wahl = t
            break
    pg = punkt(gegeben, runden_in(gegeben, wahl, SKALA))
    pr = punkt(red, runden_in(red, wahl, SKALA))
    pn = naechster_punkt(red, wahl, SKALA)
    return {
        "a": a, "m": m,
        "ziel": (wahl[0] / SKALA, wahl[1] / SKALA),
        "gegeben": pg, "reduziert": pr, "naechster": pn,
        "abstand_gegeben": math.sqrt(abstand2(wahl, pg, SKALA)) / SKALA,
        "abstand_reduziert": math.sqrt(abstand2(wahl, pr, SKALA)) / SKALA,
        "abstand_naechster": math.sqrt(abstand2(wahl, pn, SKALA)) / SKALA,
    }


def analyse_runden(m: int, a: int, viele: bool, seed: int) -> RundenInfo:
    rng = SplitMix64(seed)
    if viele:
        multis = viele_gitter(m, C.VIELE_GITTER, rng)
        je = C.ZIELE_GESAMT // len(multis)
    else:
        multis, je = [a], C.ZIELE_GESAMT
    exakt_g, exakt_r, fg, fr, n = [], [], 0, 0, 0
    bg = br = None
    for aa in multis:
        eg, er = beide_anteile(aa, m)
        exakt_g.append(float(eg))
        exakt_r.append(float(er))
        if not viele:
            bg, br = eg, er
        x, y, z = stichprobe_fehler(aa, m, je, rng)
        fg, fr, n = fg + x, fr + y, n + z
    return RundenInfo(
        m=m, a=a, viele=viele, gitter=len(multis), exakt_gegeben=sum(exakt_g) / len(exakt_g), exakt_red=sum(exakt_r) / len(exakt_r),
        bruch_gegeben=bg, bruch_red=br, min_gegeben=min(exakt_g), max_red=max(exakt_r), fehler_gegeben=fg, fehler_red=fr, ziele=n,
        wilson_gegeben=wilson(fg, n, C.WILSON_Z), wilson_red=wilson(fr, n, C.WILSON_Z),
        beispiel=beispielziel(multis[0], m, SplitMix64(seed + 1)),
    )


def verdict_runden(r: RundenInfo) -> tuple[str, str]:
    """Verdikt Experiment 2 aus den exakten Anteilen (die Stichprobe ist die Gegenprobe daneben)."""
    wer = f"im Mittel über {r.gitter} zufällige Gitter zu m = {ganz(r.m)}" if r.viele else f"beim Gitter m = {ganz(r.m)}, a = {r.a}"
    g, rd = r.exakt_gegeben, r.exakt_red
    if g == 0 and rd == 0:
        return "info", f"Beide Basen sind gleich gut ({wer}): Runden irrt in beiden nie (Anteil 0). Das Gitter ist ein Rechteckgitter, die gegebene Basis schon reduziert."
    teile = f"Runden irrt {wer} in der gegebenen Basis bei {prozent(g)} der Ziele, in der reduzierten bei {prozent(rd)}"
    if r.bruch_gegeben is not None and not r.viele:
        teile += f" ({bruch(r.bruch_gegeben)} gegen {bruch(r.bruch_red)}, exakt)"
    teile += "."
    if g > rd:
        art = "success"
        if rd > 0:
            teile += f" Die reduzierte Basis irrt {de(g / rd, 1)}-mal seltener, aber nicht nie."
        else:
            teile += " In der reduzierten Basis irrt Runden hier nie."
    elif g == rd:
        art = "info"
        teile += " Kein Unterschied."
    else:
        art = "warning"
        teile += " Hier ist die gegebene Basis besser."
    return art, teile


def verdict_tabelle(zeilen: list[dict]) -> tuple[str, str]:
    """Verdikt unter der eingefrorenen Tabelle (Fehleranteil nach m): was die Mittel je Modul zeigen, nur aus den Zeilen."""
    groesser = [z for z in zeilen if z["m"] >= 1000]
    unter = [z for z in zeilen if z["gegeben_unter_087"] > 0]
    red_lo, red_hi = min(z["reduziert_mittel"] for z in zeilen), max(z["reduziert_mittel"] for z in zeilen)
    red_max = max(z["reduziert_max"] for z in zeilen)
    teile = [f"In der gegebenen Basis liegt Runden ab m = {ganz(groesser[0]['m'])} im Mittel bei {prozent(groesser[0]['gegeben_mittel'])} der Ziele daneben und bei "
             f"m = {ganz(groesser[-1]['m'])} bei {prozent(groesser[-1]['gegeben_mittel'], 3)}; in der reduzierten Basis bei {prozent(red_lo)} bis {prozent(red_hi)} (Mittel je Modul), "
             f"im größten Einzelfall bei {prozent(red_max)} und in keinem Gitter der Tabelle bei mehr als 1/6 = {prozent(1 / 6)}."]
    if unter:
        teile.append("Einzelne Gitter liegen aber tiefer: bei m = " + ", ".join(ganz(z["m"]) for z in unter) + " gibt es Gitter mit weniger als 87 % Fehlern in der gegebenen Basis "
                     f"({', '.join(str(z['gegeben_unter_087']) + ' von ' + str(z['gitter']) for z in unter)}); ab m = {ganz(groesser[0]['m'])} ist das in dieser Messung nie der Fall.")
    return "info", " ".join(teile)


def verdict_formel(k: Fraction, l: Fraction, f: Fraction, bins: tuple[float, float, float], duenn: Fraction) -> tuple[str, str]:
    """Verdikt Experiment 3. `bins`: eingefrorene Mittel des Fehleranteils (reduziert) bei Güte 0,1 bis 0,3 / 0,3 bis 0,6 / 0,6 bis 1 über 3.000 Multiplikatoren
    zu m = 2^31 - 1; `duenn`: der Anteil des Gitters m = 101, a = 2."""
    mittel = (f" Im Mittel über {ganz(C.GUETE_ANZAHL)} zufällige a (m = 2³¹ − 1) liegen Gitter mit Güte 0,1 bis 0,3 bei {prozent(bins[0])}, "
              f"mit Güte 0,3 bis 0,6 bei {prozent(bins[1])} und mit Güte 0,6 bis 1 bei {prozent(bins[2])}; die Güte allein legt den Anteil nicht fest, "
              f"ein einzelnes sehr dünnes Gitter (Güte unter 0,1) kann höher liegen (m = 101, a = 2: {bruch(duenn)} = {prozent(float(duenn))}).")
    grenze = "Höchstens 1/6 (16,7 %), nur beim hexagonalen Gitter (k = l = 1/2)"
    if k == 0:
        return "success", f"Rechter Winkel (k = 0): f = 0, Runden in der reduzierten Basis irrt nie. {grenze}; der Anteil wächst mit k und mit l." + mittel
    if k == Fraction(1, 2) and l == Fraction(1, 2):
        return "warning", f"Hexagonales Gitter (k = l = 1/2): f = {bruch(f)} = {prozent(float(f))}, der größte Wert, den die reduzierte Basis erreichen kann. Beim rechten Winkel ist f = 0." + mittel
    return "info", f"Bei k = {bruch(k)} und l = {bruch(l)} ist f = {bruch(f)} = {prozent(float(f))}. {grenze}; 0 beim rechten Winkel; der Anteil wächst mit k und mit l." + mittel


def formel_aus_reglern(k_regler: float, lk_regler: float) -> tuple[Fraction, Fraction, Fraction]:
    """(k, l, f) aus den Reglerwerten: k auf Hundertstel, l = k mal (l ÷ k auf Zwanzigstel) gerundet; f nach der Formel in Brüchen."""
    k = Fraction(round(k_regler * 100), 100)
    l = k * Fraction(round(lk_regler * 20), 20)
    return k, l, formel_kl(k, l)


def preset_punkte() -> list[dict]:
    """k und l der reduzierten Basis jedes Presets (für die Karte in Experiment 3)."""
    out = []
    for name, p in C.PRESETS.items():
        m, a = int(p["m"]), int(p["a"])
        g11, g12, g22 = gram(gauss_reduce(*normalform(a, m)).basis)
        k, l = Fraction(abs(g12), g11), Fraction(abs(g12), g22)
        out.append({"name": name, "k": float(k), "l": float(l), "f": float(formel_kl(k, l))})
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Experiment 4: der 2D-Test
# ---------------------------------------------------------------------------------------------------------------------
def generator_zeile(name: str, a: int, m: int) -> dict:
    r = gauss_reduce(*normalform(a, m))
    g11, _, g22 = gram(r.basis)
    return {"name": name, "a": a, "m": m, "g11": g11, "g22": g22, "guete": guete(g11, m), "schritte": r.schritte}


def generator_zeilen(eigenes: tuple[int, int] | None = None) -> list[dict]:
    zeilen = [generator_zeile(n, a, m) for n, a, m in C.GENERATOREN]
    if eigenes is not None:
        zeilen.append(generator_zeile("Ihr Gitter (Seitenleiste)", *eigenes))
    return zeilen


def verdict_falle(zeilen: list[dict]) -> tuple[str, str]:
    """Verdikt Experiment 4: welche bekannten Generatoren in zwei Dimensionen unauffällig (Güte >= 0,8) und welche dünn (< 0,2) sind."""
    bekannte = [z for z in zeilen if z["name"] in {n for n, _, _ in C.GENERATOREN}]
    gut = [z for z in bekannte if z["guete"] >= 0.8]
    duenn = [z for z in bekannte if z["guete"] < 0.2]
    teile = []
    if gut:
        teile.append("In zwei Dimensionen unauffällig (Güte ab 0,8): " + ", ".join(f"{z['name']} ({de(z['guete'], 3)})" for z in gut) + ".")
    if duenn:
        teile.append("Dünn: " + ", ".join(f"{z['name']} ({de(z['guete'], 3)})" for z in duenn) + ".")
    if not teile:
        teile.append("Keiner der bekannten Generatoren fällt in zwei Dimensionen auf.")
    teile.append("Eine gute Güte in zwei Dimensionen sagt nichts über die dritte: Der Test misst nur die Gitterstruktur der Paare (x, a·x mod m).")
    return ("warning" if gut else "info"), " ".join(teile)


def guete_verteilung(seed: int, anzahl: int = C.GUETE_ANZAHL) -> list[float]:
    """Güte von `anzahl` zufälligen Multiplikatoren zu m = 2^31 - 1."""
    rng = SplitMix64(seed)
    return [guete(gram(gauss_reduce(*normalform(a, C.GUETE_M)).basis)[0], C.GUETE_M) for a in viele_gitter(C.GUETE_M, anzahl, rng)]


def verdict_verteilung(werte: list[float]) -> tuple[str, str]:
    n = len(werte)
    unter = sum(1 for g in werte if g < 0.1)
    return "info", (f"Bei {ganz(n)} zufälligen Multiplikatoren zu m = 2³¹ − 1 liegt die Güte im Median bei {de(median(werte), 3)}; "
                    f"{unter} von {ganz(n)} ({prozent(unter / n)}) liegen unter 0,1, der größte Wert ist {de(max(werte), 3)}.")
