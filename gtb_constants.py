"""Konstanten: Regler-Grenzen, feste Annahmen, Farben, Presets, bekannte Generatoren."""

# --- Gitter (Experimente 1, 2, 4) -------------------------------------------------------------------------------------------------
M_MIN, M_MAX = 2, 10**38          # Modul m; Python-Ganzzahlen, Grenze so gesetzt, dass die Anzeige lesbar bleibt (39 Stellen)
DEFAULT_M, DEFAULT_A = "31", "11"  # als Text: ein Zahlenfeld rundet große Zahlen (JavaScript-Zahlen haben nur 53 Bit)
PUNKTE_MAX = 2000                  # bis zu diesem m zeichnet Experiment 1 die Punkte und Linien; darüber nur Zahlen (O(m) Punkte, O(1) für alle Zahlen)
WECHSEL_MIN, WECHSEL_MAX, DEFAULT_WECHSEL = 0, 10, 3
SEED_MAX, DEFAULT_SEED = 999999, 7
DEFAULT_VIELE = False              # Experiment 2: dieses Gitter (False) oder 200 zufällige Gitter zum selben m (True)

# --- Experiment 2: Rundungsfehler ---------------------------------------------------------------------------------------------
ZIELE_GESAMT = 10_000              # Stichprobe: höchstens so viele Ziele insgesamt (bei 200 Gittern 50 je Gitter)
VIELE_GITTER = 200
WILSON_Z = 1.2815515655446004      # 80-%-Bereich

# --- Experiment 3: Formel ---------------------------------------------------------------------------------------------------
K_MIN, K_MAX, K_STEP, DEFAULT_K = 0.0, 0.5, 0.01, 0.30
LK_MIN, LK_MAX, LK_STEP, DEFAULT_LK = 0.0, 1.0, 0.05, 0.5     # Verhältnis l ÷ k (l = |g12|/g22 <= k = |g12|/g11)
FORMEL_PROBEPUNKTE = 51            # Probepunkte je Achse der Höhenlinienkarte

# --- Experiment 4: Generatoren (Güte in 2D) --------------------------------------------------------------------------------
GUETE_ANZAHL = 3000                # zufällige Multiplikatoren zu m = 2^31 - 1 im Histogramm
GUETE_M = 2**31 - 1
GENERATOREN = (                    # (Name, a, m)
    ("RANDU", 65539, 2**31),
    ("65537", 65537, 2**31),
    ("MINSTD alt", 16807, 2**31 - 1),
    ("MINSTD neu", 48271, 2**31 - 1),
    ("69621", 69621, 2**31 - 1),
    ("1664525", 1664525, 2**32),
    ("1103515245", 1103515245, 2**31),
)

COLOR_GEGEBEN = "#d98a1c"
COLOR_REDUZIERT = "#2F6B65"
COLOR_ANDERE = "#7a5cb5"
COLOR_PUNKTE = "#4c78a8"
COLOR_LINIEN = "rgba(76,120,168,0.35)"
COLOR_MARKE = "#c0392b"

# --- Presets ----------------------------------------------------------------------------------------------------------------
PRESETS = {
    "Beispiel A (m = 31, a = 11)": {"m": DEFAULT_M, "a": DEFAULT_A},
    "Dünne Linien (m = 101, a = 2)": {"m": "101", "a": "2"},
    "Fast hexagonal (m = 53, a = 8)": {"m": "53", "a": "8"},
    "Quadrat (m = 101, a = 10)": {"m": "101", "a": "10"},
    "Fibonacci-Gitter (m = 6765, a = 4181)": {"m": "6765", "a": "4181"},
}
PRESET_HELP = {
    "Beispiel A (m = 31, a = 11)": "Der Generator x → 11·x mod 31 mit Periode 30: 31 Gitterpunkte, kürzester Vektor (−3, −2), Güte 0,36. Hier laufen die Rechnungen im Text von Hand mit.",
    "Dünne Linien (m = 101, a = 2)": "Alle Punkte liegen auf zwei Linien weit auseinander (Güte 0,04). Zugleich ein Gitter, in dem auch die reduzierte Basis bei 10,0 % der Ziele danebenliegt.",
    "Fast hexagonal (m = 53, a = 8)": "Ein fast gleichseitiges Gitter (Güte 0,95): die reduzierte Basis rundet hier bei 15,6 % der Ziele falsch, das Sechseck-Gitter erreicht mit 16,7 % den größtmöglichen Wert.",
    "Quadrat (m = 101, a = 10)": "Wegen 10² = −1 (mod 101) ein Quadratgitter: die reduzierte Basis ist rechtwinklig und gleich lang, Runden irrt dort nie. Kein Vollperiodengenerator (a hat Ordnung 4).",
    "Fibonacci-Gitter (m = 6765, a = 4181)": "Aufeinanderfolgende Fibonacci-Zahlen (m = F20, a = F19): 6 Schritte der Reduktion bei Güte 0,77. m ist keine Primzahl, also kein Vollperiodengenerator.",
}
