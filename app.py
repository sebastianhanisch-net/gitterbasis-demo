"""Gleiche Punkte, andere Basis - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Erste Demo der Reihe „Gitterreduktion erklärt“. Ein Gitter hat unendlich viele Basen; welche man rechnet, entscheidet, ob einfaches Runden den
nächsten Gitterpunkt findet. Vehikel: die Zahlenpaare eines Kongruenzgenerators, Werkzeug: die Lagrange-Gauß-Reduktion in zwei Dimensionen.

Lauffähig mit: streamlit run app.py
"""
# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import gtb_constants as C
import gtb_eingefroren as FZ
import gtb_evaluation as E
import gtb_texte as T
from gtb_gitter import gauss_reduce, normalform, punkte
from gtb_layout import dunkles_design, kopf_css
from gtb_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_a,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from gtb_runden import beide_anteile
from gtb_visualization import build_fehler, build_formel, build_gitter, build_guete

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Gleiche Punkte, andere Basis – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _basis(m, a, wechsel, seed):
    return E.analyse_basis(m, a, wechsel, seed)


@st.cache_data(show_spinner=False)
def _runden(m, a, viele, seed):
    return E.analyse_runden(m, a, viele, seed)


@st.cache_data(show_spinner=False)
def _verteilung(seed):
    return E.guete_verteilung(seed)


@st.cache_data(show_spinner=False)
def _punkte(a, m):
    return punkte(a, m)


@st.cache_data(show_spinner=False)
def _reduktion_a():
    return gauss_reduce(*normalform(11, 31))


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in gtb_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 Gleiche Punkte, andere Basis")
st.markdown(
    """
Erste Demo der Reihe „Gitterreduktion erklärt“. Ein **Gitter** ist die Menge aller ganzzahligen Kombinationen von **Basisvektoren**, und es hat unendlich viele Basen.
Welche man zum Rechnen nimmt, entscheidet zum Beispiel darüber, ob einfaches **Runden** der Koordinaten den nächsten Gitterpunkt zu einem Ziel findet. Vehikel sind die Zahlenpaare
(x, a·x mod m) eines **Kongruenzgenerators**: sie bilden ein Gitter, und die **Lagrange-Gauß-Reduktion** findet in zwei Dimensionen seine kürzeste Basis.

Weiter unten: vier Experimente (**🔬 Dieselben Punkte, andere Basis**, **🔬 Runden: welche Basis?**, **🔬 Wovon hängt der Fehler ab?**, **🔬 Falle: ein guter 2D-Wert**),
**🚧 Wo die Annahmen enden**, **⚠️ Annahmen, Grenzen und bekannte Probleme** und **📐 Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/gitterbasis-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Ein Gitter ist eine Menge von Punkten in regelmäßigen Reihen. Man beschreibt es mit zwei Schritten (der Basis): Aus ganzzahlig vielen Schritten jeder Art erreicht man jeden Punkt. Dieselben Punkte lassen sich mit sehr verschiedenen Schrittpaaren beschreiben, zum Beispiel mit zwei langen, fast gleich gerichteten oder mit zwei kurzen, fast rechtwinkligen.

Wer zu einem beliebigen Ort den nächsten Punkt sucht und dafür die Schrittzahlen rundet, liegt mit den langen Schritten meist daneben, mit den kurzen selten. Die Reduktion nach Lagrange und Gauß macht aus dem langen Paar das kurze, ohne die Punkte zu ändern. Die Demo zählt, wie oft Runden danebenliegt.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/gitterbasis-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert Lagrange-Gauß", expanded=True):
    st.markdown(
        """
1. **Kürzeren Vektor nach vorn:** ist b₂ kürzer als b₁, werden beide getauscht.
2. **b₂ verkürzen:** q = b₁·b₂ ÷ |b₁|², auf die nächste ganze Zahl gerundet; b₂ ← b₂ − q·b₁. Ist q = 0, ist die Basis reduziert, sonst weiter bei 1.
3. **Warum das funktioniert:** jeder Schritt tauscht oder verschiebt um ein ganzzahliges Vielfaches, das Gitter und die Determinante bleiben also gleich, und |b₂|² sinkt in jedem Schritt; nur wenn b₁·b₂ ÷ |b₁|² gleich ±1/2 ist, bleibt es gleich, und der nächste Schritt hat dann q = 0 (ganzzahlig, daher endet das Verfahren).
   Bei q = 0 ist |b₁·b₂| ≤ |b₁|² ÷ 2: b₁ ist ein kürzester Vektor des Gitters, b₂ der kürzeste Vektor außerhalb seiner Geraden (das zweite Minimum).

Hier am **Beispiel A**: x → 11·x mod 31, gegebene Basis b₁ = (1, 11), b₂ = (0, 31). Schieben Sie den Regler Schritt für Schritt.
        """
    )
    red_a = _reduktion_a()
    schritt = st.slider("Schritt am Beispiel A", 0, len(red_a.zustaende) - 1, 0, key="schritt_slider")
    st.markdown(E.schritt_text(red_a, schritt))
    zustand = red_a.zustaende[schritt]
    st.plotly_chart(build_gitter(31, _punkte(11, 31), [("Basis", zustand, C.COLOR_REDUZIERT)]), width="stretch", key="schritt_chart")

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Gitter** (Experimente 1, 2 und 4)")
    m_text = st.text_input("Modul m", key="m_text", help="Ganze Zahl von 2 bis 10³⁸ (Ziffern). Das Gitter ist y = a·x mod m; ein Kongruenzgenerator hat Periode m − 1, wenn m prim und a eine Primitivwurzel ist.")
    a_text = st.text_input("Multiplikator a", key="a_text", help="Ganze Zahl ab 0; das Gitter hängt nur an a mod m. Zahlen ab 2⁵³ stehen als Text, damit keine Stelle verloren geht.")
    st.button("🎲 Zufälliges a zu diesem m", width="stretch", on_click=randomize_a)
    wechsel = st.slider("Zufällige Basiswechsel", *bounds("wechsel_slider"), key="wechsel_slider",
                        help="Wie viele zufällige elementare Umformungen (Tausch, Vorzeichen, b ± q·b′ mit q von 1 bis 3) die dritte, andere Basis aus der gegebenen macht. 0: keine dritte Basis.")
    st.markdown("**Stichprobe** (Experiment 2)")
    viele = st.toggle("200 zufällige Gitter statt dieses", key="viele_toggle",
                      help="Experiment 2 mittelt über 200 zufällige Multiplikatoren zum eingestellten m (bis 10 000 Ziele insgesamt) statt über das eine eingestellte Gitter.")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1, help="Bestimmt die Basiswechsel, die Ziele der Stichprobe, die zufälligen Gitter und das Histogramm in Experiment 4.")
    st.button("🎲 Neue Zufallsziele würfeln", width="stretch", on_click=randomize_seed)
    st.markdown("**Formel** (Experiment 3)")
    k = st.slider("k = |g₁₂| ÷ g₁₁", *bounds("k_slider"), key="k_slider", step=C.K_STEP,
                  help="Schiefe der reduzierten Basis: Betrag des Skalarprodukts durch das Längenquadrat des kürzeren Vektors, höchstens 1/2.")
    lk = st.slider("l ÷ k", *bounds("lk_slider"), key="lk_slider", step=C.LK_STEP, disabled=(k == 0),
                   help="Verhältnis l ÷ k mit l = |g₁₂| ÷ g₂₂ (0 bis 1; 1 heißt: beide Vektoren gleich lang). Bei k = 0 (rechter Winkel) ohne Wirkung und deshalb gesperrt.")

m, a, hinweise = E.gitter_aus_text(m_text, a_text)
for h in hinweise:
    st.sidebar.warning(h)

sync_query_params({"m_text": m_text, "a_text": a_text, "wechsel_slider": int(wechsel), "viele_toggle": bool(viele), "seed_input": int(seed), "k_slider": float(k), "lk_slider": float(lk)})

# --- Experiment 1 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Dieselben Punkte, andere Basis")
st.caption(f"Das Gitter y = a·x mod m mit m = {E.ganz(m)} und a = {E.ganz(a)}. Die Zähleinheit der Schritte ist eine Subtraktion q·b₁ mit q ≠ 0.")
info = _basis(m, a, int(wechsel), int(seed))
c1, c2, c3, c4 = st.columns(4)
c1.metric("Schritte der Reduktion", info.red.schritte, delta=("Quotienten " + ", ".join(str(q) for q in info.red.quotienten).replace("-", "−")) if info.red.quotienten else "schon reduziert", delta_color="off")
c2.metric("Güte S₂", E.de(info.guete, 3), delta="1 = hexagonal", delta_color="off", help="Güte = λ₁² ÷ ((2/√3)·m), λ₁² = Längenquadrat des kürzesten Vektors; höchstens 1.")
c3.metric("λ₁² und λ₂²", f"{E.ganz(info.g_red[0])} / {E.ganz(info.g_red[2])}", delta="kürzester und zweiter Vektor", delta_color="off")
c4.metric("Linien", "–" if info.linien is None else info.linien, delta=f"Abstand {E.laenge(info.abstand)}", delta_color="off",
          help="Zahl der parallelen Linien, die alle Gitterpunkte im Quadrat [0, m)² enthalten (nur bis m = 2.000 gezählt), und ihr Abstand m ÷ λ₁.")
if m <= C.PUNKTE_MAX:
    basen = [("gegeben", info.gegeben, C.COLOR_GEGEBEN), ("reduziert", info.red.basis, C.COLOR_REDUZIERT)]
    if info.andere:
        basen.append(("andere", info.andere, C.COLOR_ANDERE))
    st.plotly_chart(build_gitter(m, _punkte(a, m), basen, info.red.basis, E.linien_nummern(info.red.basis, m, _punkte(a, m))), width="stretch", key="gitter_chart")
    st.caption("Orange: die gegebene Basis (1, a), (0, m); grün: die reduzierte Basis; violett: eine zufällig umgeformte dritte Basis. Auf den hellen Linien liegen alle Punkte, ihr Abstand ist m ÷ λ₁.")
else:
    st.caption(f"Ab m = {E.ganz(C.PUNKTE_MAX + 1)} zeichnet die Demo keine Punkte (m Punkte wären zu viele); alle Zahlen darunter und darüber werden exakt in Ganzzahlen gerechnet.")
zeilen = [
    {"Basis": "gegeben (Hermite-Normalform)", "b₁": E.vek(info.gegeben[0]), "b₂": E.vek(info.gegeben[1]), "|b₁|²": E.ganz(info.g_gegeben[0]), "|b₂|²": E.ganz(info.g_gegeben[2])},
    {"Basis": "reduziert", "b₁": E.vek(info.red.basis[0]), "b₂": E.vek(info.red.basis[1]), "|b₁|²": E.ganz(info.g_red[0]), "|b₂|²": E.ganz(info.g_red[2])},
]
if info.andere:
    ga = info.andere
    zeilen.insert(1, {"Basis": "andere (zufällig umgeformt)", "b₁": E.vek(ga[0]), "b₂": E.vek(ga[1]), "|b₁|²": E.ganz(ga[0][0] ** 2 + ga[0][1] ** 2), "|b₂|²": E.ganz(ga[1][0] ** 2 + ga[1][1] ** 2)})
st.dataframe(zeilen, hide_index=True, width="stretch")
gleiche_hnf = info.hnf_gegeben == info.hnf_red and (info.hnf_andere is None or info.hnf_andere == info.hnf_gegeben)
st.caption(
    f"Probe: alle gezeigten Vektoren liegen im Gitter und jede Basis hat die Determinante ±m: {'bestanden' if info.probe else 'NICHT bestanden'}. "
    f"Hermite-Normalform jeder gezeigten Basis: {E.vek(info.hnf_gegeben[0])}, {E.vek(info.hnf_gegeben[1])}"
    f"{' (für alle Basen dieselbe)' if gleiche_hnf else ' (nicht für alle dieselbe)'}. "
    + {"voll": "(m, a) ist ein Vollperiodengenerator (m prim, a Primitivwurzel): die Folge durchläuft alle Punkte außer dem Nullpunkt.",
       "teil": "(m, a) ist kein Vollperiodengenerator: die Folge durchläuft nur einen Teil des Gitters, die Güte meint das volle Gitter.",
       "offen": "Ob (m, a) ein Vollperiodengenerator ist, ist nicht entschieden (m − 1 ließ sich nicht vollständig zerlegen)."}[info.status]
)
kind, text = E.verdict_basis(info)
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment 2 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Runden: welche Basis?")
st.markdown(
    "Zu einem **Ziel** t im Gitter-Koordinatensystem bildet **Runden** die Koordinaten c = t·B⁻¹ auf ganze Zahlen ab und liefert den Gitterpunkt dazu. "
    "Es ist **falsch**, wenn ein anderer Gitterpunkt näher am Ziel liegt (Gleichstand zählt als richtig). "
    "Gezählt wird der **Fehleranteil**: der Anteil der Ziele, die gleichverteilt modulo Gitter liegen, bei denen Runden danebenliegt."
)
r = _runden(m, a, bool(viele), int(seed))
c1, c2, c3 = st.columns(3)
c1.metric("Falsch in der gegebenen Basis", E.prozent(r.exakt_gegeben, 2 if r.exakt_gegeben < 0.995 else 3), delta="exakt", delta_color="off",
          help="Exakter Anteil (Polygonschnitt in Brüchen), bei 200 Gittern das Mittel über die Gitter.")
c2.metric("Falsch in der reduzierten Basis", E.prozent(r.exakt_red, 2), delta="exakt", delta_color="off", help="Exakter Anteil nach der Formel aus Experiment 3 (an Polygonschnitten geprüft).")
c3.metric("Ziele der Stichprobe", E.ganz(r.ziele), delta=f"{E.ganz(r.gitter)} Gitter", delta_color="off", help="Zur Gegenprobe: so viele Ziele wurden gezogen, in beiden Basen gerundet und gegen den nächsten Gitterpunkt (Aufzählung der Nachbarn) geprüft.")
st.plotly_chart(build_fehler(r), width="stretch", key="fehler_chart")
st.dataframe(
    [
        {"Basis": "gegeben", "exakt": E.prozent(r.exakt_gegeben, 3), "Stichprobe": f"{E.ganz(r.fehler_gegeben)} von {E.ganz(r.ziele)}", "80-%-Bereich": f"{E.prozent(r.wilson_gegeben[0], 2)} bis {E.prozent(r.wilson_gegeben[1], 2)}"},
        {"Basis": "reduziert", "exakt": E.prozent(r.exakt_red, 3), "Stichprobe": f"{E.ganz(r.fehler_red)} von {E.ganz(r.ziele)}", "80-%-Bereich": f"{E.prozent(r.wilson_red[0], 2)} bis {E.prozent(r.wilson_red[1], 2)}"},
    ],
    hide_index=True, width="stretch",
)
if r.beispiel:
    b = r.beispiel
    st.caption(
        f"Beispielziel (erstes Ziel, bei dem die gegebene Basis danebenliegt, im Gitter a = {E.ganz(b['a'])}{' – dem ersten der 200' if viele else ''}): t = ({E.de(b['ziel'][0])}; {E.de(b['ziel'][1])}). "
        f"Runden in der gegebenen Basis gibt {E.vek(b['gegeben'])} (Abstand {E.laenge(b['abstand_gegeben'])}), in der reduzierten Basis {E.vek(b['reduziert'])} (Abstand {E.laenge(b['abstand_reduziert'])}); "
        f"der nächste Gitterpunkt ist {E.vek(b['naechster'])} (Abstand {E.laenge(b['abstand_naechster'])})."
    )
kind, text = E.verdict_runden(r)
getattr(st, kind)(text)
with st.expander("Tabelle: Fehleranteil nach m (eingefroren, exakt)"):
    st.caption("Je Zeile: alle a von 2 bis m − 2 (m ≤ 101) bzw. 300 zufällige a in dieser Spanne; Mittel der exakten Anteile über die Gitter. Zahlen aus `gtb_eingefroren.py` (`--check` rechnet sie neu).")
    st.dataframe(
        [
            {
                "m": E.ganz(z["m"]), "Gitter": z["gitter"],
                "gegeben: falsch, Mittel": E.prozent(z["gegeben_mittel"], 3), "gegeben: kleinster Wert": E.prozent(z["gegeben_min"], 2),
                "reduziert: falsch, Mittel": E.prozent(z["reduziert_mittel"], 2), "reduziert: größter Wert": E.prozent(z["reduziert_max"], 2),
                "Gitter mit gegeben < 87 %": z["gegeben_unter_087"], "(1 − falsch) · √m, Mittel": E.de(z["richtig_mal_wurzel_m_mittel"], 3),
            }
            for z in FZ.TABELLE_BEFUND3
        ],
        hide_index=True, width="stretch",
    )
    kind, text = E.verdict_tabelle(FZ.TABELLE_BEFUND3)
    getattr(st, kind)(text)

st.markdown("---")

# --- Experiment 3 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Wovon hängt der Fehler der reduzierten Basis ab?")
st.markdown(
    "Mit k = |g₁₂| ÷ g₁₁ und l = |g₁₂| ÷ g₂₂ (g sind die Skalarprodukte der reduzierten Basis, 0 ≤ l ≤ k ≤ 1/2) gilt exakt: **f = (k + l − 2kl) ÷ (4·(1 − kl))**. "
    "Der Fehleranteil hängt also an der Schiefe (k) und am Längenverhältnis (l ÷ k); die Güte allein legt ihn nicht fest (im Mittel steigt er mit der Güte). Stellen Sie k und l ÷ k in der Seitenleiste ein."
)
kk, ll, ff = E.formel_aus_reglern(float(k), float(lk))
m1, m2, m3 = st.columns(3)
m1.metric("k", E.bruch(kk), delta=E.de(float(kk), 2), delta_color="off")
m2.metric("l", E.bruch(ll), delta=E.de(float(ll), 4), delta_color="off")
m3.metric("Fehleranteil f", E.bruch(ff), delta=E.prozent(float(ff), 2), delta_color="off", help="Höchstens 1/6, nur beim hexagonalen Gitter k = l = 1/2.")
st.plotly_chart(build_formel(E.preset_punkte(), (kk, ll)), width="stretch", key="formel_chart")
st.caption("Höhenlinien von f über 0 ≤ l ≤ k ≤ 1/2 (51 × 51 Probepunkte); grün: die reduzierten Basen der Beispielgitter, Raute: das Hexagon, Stern: Ihre Einstellung.")
bins = (FZ.MESSUNG_GUETE["bin0_f_mittel"], FZ.MESSUNG_GUETE["bin1_f_mittel"], FZ.MESSUNG_GUETE["bin2_f_mittel"])
kind, text = E.verdict_formel(kk, ll, ff, bins, beide_anteile(2, 101)[1])
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment 4 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Falle: ein guter 2D-Wert ist kein guter Generator")
st.markdown(
    "Die Güte S₂ misst nur die Gitterstruktur der Paare (x, a·x mod m) in zwei Dimensionen. Sie zeigt, ob ein Generator hier dünne Linien hat; "
    "über Tripel und höhere Dimensionen sagt sie nichts. Bekannte Multiplikatoren, live gerechnet:"
)
zeilen4 = E.generator_zeilen((a, m))
st.dataframe(
    [{"Generator": z["name"], "a": E.ganz(z["a"]), "m": E.ganz(z["m"]), "λ₁²": E.ganz(z["g11"]), "Güte S₂": E.de(z["guete"], 4), "Schritte": z["schritte"]} for z in zeilen4],
    hide_index=True, width="stretch",
)
werte = _verteilung(int(seed))
st.plotly_chart(build_guete(werte, [(z["name"], z["guete"]) for z in zeilen4[:-1]]), width="stretch", key="guete_chart")
st.caption("Balken: Güte von 3.000 zufälligen Multiplikatoren zu m = 2³¹ − 1 (Zufalls-Seed der Seitenleiste); gepunktet: die bekannten Generatoren der Tabelle.")
kind, text = E.verdict_falle(zeilen4)
getattr(st, kind)(text)
kind, text = E.verdict_verteilung(werte)
getattr(st, kind)(text)
st.caption("Die dritte Dimension zeigen die folgenden Demos der Reihe (LLL-Reduktion und der kürzeste Vektor); hier gibt es keine Anleitung, einen Generator zu brechen, nur die Messung der 2D-Güte.")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.GRENZEN_TABELLE)

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(T.ANNAHMEN_MARKDOWN)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/gitterbasis-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind zwei ganze Zahlen m und a. Gesucht sind eine kurze Basis des Gitters aller Punkte (x, y) mit y ≡ a·x (mod m) und der Anteil der Ziele, bei denen Runden nicht den nächsten Gitterpunkt liefert.

| Symbol | Bedeutung |
|---|---|
| $m$, $a$ | Modul und Multiplikator des Generators x → a·x mod m |
| $L$ | Gitter aller ganzzahligen Punkte (x, y) mit y ≡ a·x (mod m) |
| $b_1$, $b_2$ | Basisvektoren (Zeilen der Basismatrix B) |
| $g_{ij}$ | Skalarprodukte b_i·b_j (Gram-Matrix) |
| $\mu$ | g₁₂ ÷ g₁₁, die Schiefe der Basis |
| $S_2$ | Güte des Gitters, höchstens 1 |
| $f$ | Fehleranteil des Rundens |
| $k$, $l$ | |g₁₂| ÷ g₁₁ und |g₁₂| ÷ g₂₂ der reduzierten Basis |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/gitterbasis-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(T.MATHE_LESEHILFE)
    st.markdown(T.MATHE_FORMELN)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Teil der Linie „Gitterreduktion erklärt“. "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
