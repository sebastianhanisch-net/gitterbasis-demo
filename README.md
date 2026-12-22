# Gleiche Punkte, andere Basis – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-gitterbasis-demo.streamlit.app/)**

Stück 1 von 7 der Linie **„Gitterreduktion erklärt“** (Bereich Kombinatorik) in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“.
Das Vehikel ist ein Zufallszahlengenerator x → a·x mod m: Seine Zahlenpaare (x, a·x mod m) bilden in der Ebene ein Gitter. Dieses Stück zeigt, dass **dieselben Punkte** durch ganz verschiedene Basen
beschrieben werden können, was die Lagrange-Gauß-Reduktion daran ändert und was das für das Runden zum nächsten Gitterpunkt bedeutet. Die folgenden Stücke der Linie (kürzester Vektor, LLL-Reduktion,
nächster Gitterpunkt) bauen darauf auf; die Linie hat noch keine Spezifikation, die Einbindung in die Website steht aus.

## Warum dieses Problem

Eine Basis ist nur eine Beschreibung des Gitters, nicht das Gitter selbst. Wer die Basis (1, a), (0, m) der Normalform benutzt, sieht dem Gitter die dünnen Linien nicht an, und wer mit ihr rundet,
liegt bei m ab etwa 1.000 in den Gittern der Tabelle in mindestens 90 % der Fälle beim nächsten Gitterpunkt daneben (bei kleinem m nur im Mittel). Die Kernfrage der Demo: **Welche Basis rundet richtig, und was bringt die Reduktion?**

Drei Sätze zum Mitnehmen (Zahlen in der Tabelle unten, jede mit ihrem Test):
1. Bei m um 1.000 rundet die gegebene Basis im Mittel in 97 von 100 Fällen falsch, bei m um eine Million in 999 von 1000.
2. Die reduzierte Basis rundet im Mittel in 7 bis 8 von 100 Fällen falsch und in keinem der geprüften Gitter in mehr als 1/6 der Fälle (die Formel ist an 1.626 Gittern und 335 Gram-Matrizen gegen den Polygonschnitt geprüft, der Beweis ist nur skizziert).
3. Der Anteil hängt an der Schiefe der Basis (k und l, Experiment 3). Die Güte des Gitters legt ihn allein nicht fest; im Mittel steigt er mit der Güte (6,4 % bei Güte 0,1 bis 0,3, 9,1 % ab 0,6).

## Modell

Das Gitter ist L = {(x, y) ∈ ℤ² : y ≡ a·x (mod m)} mit Determinante m. Die gegebene Basis (1, a), (0, m) ist zugleich die Hermite-Normalform. Die Lagrange-Gauß-Reduktion zieht von b₂ das gerundete
Vielfache q·b₁ ab (q = Rundung von b₁·b₂ ÷ |b₁|²), vertauscht bei Bedarf und endet bei q = 0; **ein Schritt ist eine Subtraktion mit q ≠ 0**. Die **Güte** S₂ = λ₁² ÷ ((2/√3)·m) liegt zwischen 0 und 1
(1 heißt hexagonal), die Punkte liegen auf Linien im Abstand m ÷ λ₁. **Runden** bildet ein Ziel t auf die Koordinaten c = t·B⁻¹ ab und rundet sie ganzzahlig; es ist **falsch**, wenn ein anderer Gitterpunkt strikt
näher am Ziel liegt. Der **Fehleranteil** ist der Anteil der Ziele (gleichverteilt modulo Gitter), bei denen Runden falsch ist; er wird exakt als Fläche eines Polygonschnitts in Brüchen berechnet
(Rechenweg im 📐-Expander der App). Für eine reduzierte Basis gilt die geschlossene Formel f = (k + l − 2kl) ÷ (4(1 − kl)) ≤ 1/6 mit k = |g₁₂| ÷ g₁₁ und l = |g₁₂| ÷ g₂₂.

Die vier Experimente der App:
1. **Dieselben Punkte, andere Basis:** Punkte, Linien und die drei Basen (gegeben, reduziert, zufällig umgeformt); die Reduktion Schritt für Schritt am Beispiel A; Güte, Linienzahl, Probe (Determinante ±m, Hermite-Normalform gleich).
2. **Runden: welche Basis?** Exakter Fehleranteil beider Basen für ein Gitter oder im Mittel über 200 zufällige Gitter zum selben m; Stichprobe mit höchstens 10.000 Zielen und 80-%-Bereich nach Wilson; ein Beispielziel.
3. **Formel mit Reglern:** k und l ÷ k einstellen, f ablesen; die Beispielgitter als Marken in der Höhenlinienkarte.
4. **Falle: ein guter 2D-Wert ist kein guter Generator:** bekannte Multiplikatoren (RANDU und weitere) in zwei Dimensionen und das Histogramm der Güte über 3.000 zufällige Multiplikatoren zu m = 2³¹ − 1.

m und a sind **Textfelder** (bis 39 Stellen): Ein Zahlenfeld rechnet in JavaScript-Zahlen und rundet ab 2⁵³; Reduktion, Runden und exakter Fehleranteil rechnen in Python-Ganzzahlen und Brüchen; Güte, Linienabstand und Wilson-Bereich sind Gleitkommawerte.

## Methodik

- **Reduktion:** Lagrange-Gauß mit ganzzahliger Division (`gtb_gitter.py`), Zähleinheit Schritte = Subtraktionen mit q ≠ 0.
- **Nächster Gitterpunkt:** in der reduzierten Basis genügen die neun Nachbarn des Rundungspunkts (`gtb_runden.py`).
- **Exakter Fehleranteil:** Polygonschnitt der Voronoi-Halbebenen mit dem Rundungsquadrat in Brüchen; für die reduzierte Basis zusätzlich die geschlossene Formel (beide sind in den Tests gleich).
- **Stichprobe:** Ziele mit der SplitMix64-Zufallsquelle (`gtb_rng.py`), Ziele ganzzahlig skaliert (Faktor 2³²), Wilson-Bereich 80 % (z = 1,2816). Maßgeblich ist der exakte Anteil; die Stichprobe zeigt nur, wie weit ein gezähltes Ergebnis streut.
- **Eingefrorene Messungen:** Die Tabelle „Fehleranteil nach m“ und die Güte-Verteilung stehen in `gtb_eingefroren.py` und werden von `python gtb_eingefroren.py --check` (und `tests/test_eingefroren.py`) neu gerechnet und verglichen.

## Befunde (gemessen, keine Behauptungen)

**Fehleranteil nach m** (Mittel über alle a bei m ≤ 101, sonst über 300 zufällige a je m; Zufalls-Seed der Messung ab 10.100.000, `gtb_eingefroren.py`):

| m | Gitter | gegeben: Mittel | gegeben: kleinster Wert | reduziert: Mittel | reduziert: größter Wert |
|---|---|---|---|---|---|
| 31 | 28 | 81,4 % | 70,1 % | 6,8 % | 10,4 % |
| 101 | 98 | 89,9 % | 80,1 % | 7,8 % | 14,7 % |
| 1.021 | 300 | 96,8 % | 90,3 % | 7,6 % | 15,9 % |
| 10.007 | 300 | 99,0 % | 97,0 % | 7,3 % | 16,3 % |
| 100.003 | 300 | 99,7 % | 98,7 % | 7,6 % | 16,2 % |
| 1.048.573 | 300 | 99,9 % | 99,8 % | 8,0 % | 15,8 % |
| 2.147.483.647 | 300 | 99,998 % | 99,993 % | 7,5 % | 15,7 % |

| Frage | Befund | Zahl → Test (Band oder exakt) |
|---|---|---|
| Beispiel A (m = 31, a = 11): wie oft irrt Runden? | gegeben 49/62 = 79,0 %, reduziert 85/3844 = 2,2 % (exakt) | `test_a_exakte_fehleranteile` (exakt, zweiter Weg: Probepunkte, Band 0,03) |
| Dieselben Punkte, andere Basis: ändert sich der Anteil? | Beispiel A: 79,0 % (Normalform), 90,5 % (124/137), 91,3 % (136/149), 95,0 % (248/261) für drei andere Basen desselben Gitters | `test_a_andere_basen_desselben_gitters` (exakt) |
| Wie oft irrt die gegebene Basis? | bei m = 1.021 im Mittel 96,8 %, bei m = 1.048.573 im Mittel 99,9 %; die Mittel wachsen mit m | `test_gegebene_basis_irrt_ab_m_1021_im_mittel_bei_97_bis_99_999_prozent` (Band) |
| Wie oft irrt die reduzierte Basis? | im Mittel 6,8 % bis 8,0 %; größter Einzelfall 16,3 % (m = 10.007), in keinem geprüften Gitter über 1/6 | `test_reduzierte_basis_irrt_im_mittel_bei_6_8_bis_8_0_prozent_und_nie_ueber_ein_sechstel` (Band), `test_formel_gleich_polygonschnitt_je_gitter_der_tabelle` (alle 1.626 Gitter der Tabelle, exakt) |
| Gibt es Gitter, in denen die gegebene Basis nicht fast immer irrt? | ja bei kleinem m: 24 von 28 Gittern zu m = 31 und 20 von 98 zu m = 101 liegen unter 87 %; ab m = 1.021 kein Gitter der Tabelle (kleinster Wert 90,3 %); Gegenfall a = 0 (Rechteckgitter): 0 % | `test_gegeben_unter_087_nur_bei_kleinem_m_und_der_allsatz_hat_einen_gegenfall` (exakt) |
| Hängt der Anteil an der Güte? | im Mittel steigt er mit der Güte, aber die Güte allein legt ihn nicht fest: Mittel der reduzierten Basis nach Güteklasse (3.000 a zu m = 2³¹ − 1): Güte 0,1 bis 0,3 6,4 %, 0,3 bis 0,6 7,1 %, 0,6 bis 1 9,1 % (die 10,3 % der Gitter mit Güte unter 0,1 sind in dieser Aufzählung nicht enthalten); ein sehr dünnes Gitter (Güte unter 0,1; m = 101, a = 2) liegt bei 10,0 %: bessere Güte heißt im Mittel eher mehr Fehler | `test_guete_verteilung_bei_m_2_hoch_31_minus_1` (exakt, eingefroren), `test_bekannte_generatoren_in_zwei_dimensionen` |
| Wie ist die Güte verteilt? | Median 0,451, größter Wert 0,981; unter 0,25: 27,1 %, unter 0,1: 10,3 %, unter 0,05: 5,1 %, unter 0,01: 1,2 % (ein Zufalls-Seed, 3.000 Multiplikatoren; Streuung bei 27,1 % etwa ±1 Prozentpunkt) | `test_guete_verteilung_bei_m_2_hoch_31_minus_1` (exakt, eingefroren) |
| Wie viele Schritte braucht die Reduktion? | Mittel 7,19, größter Wert 12 (3.000 a, m = 2³¹ − 1); bei m = 1.021 höchstens 5 (alle a); Mittel 13,20 bei m = 2⁶¹ − 1 und 26,63 bei m = 2¹²⁷ − 1 (je 1.000 a), etwa 0,2 Schritte je Bit | `test_guete_verteilung_bei_m_2_hoch_31_minus_1`, `test_schritte_alle_a_bei_m_1021_hoechstens_5`, `test_schritte_wachsen_mit_der_stellenzahl_von_m` (Band 0,0006) |
| Fällt RANDU in zwei Dimensionen auf? | nein: Güte 0,866 (λ₁² = 2.147.221.514); ebenso 65537 (0,866), MINSTD neu (0,803), 1664525 (0,996); dünn (unter 0,2) unter den sieben Generatoren nur MINSTD alt (0,114) | `test_bekannte_generatoren_in_zwei_dimensionen` (exakt) |
| Fibonacci-Gitter | m = 6.765, a = 4.181: 6 Schritte, Güte 0,77; mit m = F₉₀ (62 Bit) 23 Schritte | `test_fibonacci_gitter_6_und_23_schritte` (exakt) |
| Wie schnell ist die Stichprobe? | 10.000 Ziele (200 Gitter mal 50) weichen mit ihrem Gesamtanteil um weniger als 0,0043 vom Mittel der exakten Anteile ab (m = 1.021, Zufalls-Seed 10.100.030, ein Lauf) | `test_stichprobe_gleich_exakt_bei_200_gittern_zu_m_1021` (Band 0,0043) |
| Eindeutigkeit der reduzierten Basis | bei m = 101 haben 96 Gitter genau 4 reduzierte Basen (nur Vorzeichen), 4 Gitter haben 8 (Gleichstand) | `test_e_eindeutigkeit_der_reduzierten_basis_bei_m_101` (exakt) |
| Hilfetexte der Beispielgitter | Güte 0,36 und 0,04, Fehleranteile 10,0 % und 15,6 %, 16,7 %, 6 Schritte, Güte 0,77, Ordnung 4 | `test_preset_hilfetexte_nennen_nur_gemessene_zahlen` (exakt) |

In der Tabelle liegt (1 − Fehleranteil der gegebenen Basis) · √m im Mittel zwischen 0,98 und 1,03 (`test_richtig_mal_wurzel_m_liegt_zwischen_0_97_und_1_04`, Band): Der Anteil der Ziele, bei denen die
gegebene Basis richtig rundet, schrumpft also etwa wie 1 ÷ √m. Das ist eine Beobachtung dieser Messung, keine bewiesene Gesetzmäßigkeit.

## Ehrliche Grenzen

**Annahmen**
- Das Gitter ist das Kongruenzgitter L = {(x, y) : y ≡ a·x (mod m)} mit Determinante m. Die gegebene Basis (1, a), (0, m) ist zugleich die Hermite-Normalform.
- Ein Fehler des Rundens heißt: Der Rundungspunkt liegt strikt weiter vom Ziel als der nächste Gitterpunkt. Die Ziele liegen gleichverteilt modulo Gitter.
- Die Zufallsquelle ist SplitMix64 (feste Seeds geben auf jeder Plattform dieselben Zahlen). Die Hermite-Konstante γ₂ = 2/√3 der Güte stammt aus der Literatur.

**Grenzen**
- Nur zwei Dimensionen. Die Punkte und Linien zeichnet die App bis m = 2.000, darüber nur Zahlen.
- Die Stichprobe in Experiment 2 hat höchstens 10.000 Ziele; maßgeblich ist der exakte Anteil.
- Die Formel für die reduzierte Basis ist hier nicht in jedem Schritt ausgeschrieben, sondern an Polygonschnitten in Brüchen geprüft (siehe 📐 und README).

**Bekannte Probleme und Unsicherheiten**
- Die Literaturangaben (Lagrange, Gauß, Marsaglia, Knuth, Hermite-Konstante) wurden nicht am Original gelesen; vor einer Veröffentlichung zu prüfen.
- Die Rechenzeit auf Streamlit Cloud wurde nicht gemessen; Experiment 2 mit 200 Gittern ist der aufwendigste Lauf.
- Die Tabelle „Fehleranteil nach m“ zeigt Mittel über 300 zufällige Multiplikatoren je Modul (bei m ≤ 101 über alle); einzelne Gitter weichen davon stark ab (Experiment 3).

Weitere Grenzen, die kein Teil der App-Texte sind:
- Ob nur Primitivwurzeln andere Mittelwerte geben als beliebige a, ist nicht gemessen; die Tabelle mischt beide Fälle (die App nennt zu jedem (m, a), ob es ein Vollperiodengenerator ist).
- Die Aussage „Vollperiodengenerator“ braucht die Primfaktoren von m − 1; die App teilt durch alle Zahlen bis 300.000. Bleibt ein großer Rest (Beispiel m = 200.008.720.056.407 mit m − 1 = 2·10.000.079·10.000.357), sagt sie „offen“, nicht „ja“ oder „nein“ (`test_generator_status_offen_wenn_m_minus_1_nicht_zerlegt_ist`).
- Die Laufzeitgrenze m ≤ 10³⁸ ist eine Anzeigegrenze (39 Stellen), keine Rechengrenze des Kerns.

## Befunde und Korrekturen gegenüber dem Plan

Abweichungen vom Plan `PLAN-01-basis.md` und was beim Bau aufgefallen ist:

| Stelle | Plan | Bau | Grund |
|---|---|---|---|
| m und a | Zahlenfelder | Textfelder | Zahlenfelder rechnen in JavaScript-Zahlen und runden ab 2⁵³; m geht bis 10³⁸ |
| Experiment 3, Regler | l von 0 bis k | Regler „l ÷ k“ von 0 bis 1, bei k = 0 gesperrt | Der zulässige Bereich von l hängt sonst von k ab; ein Regler mit wechselnden Grenzen setzt sich bei jeder Änderung von k zurück |
| Module | vier | zusätzlich `gtb_texte.py` (lange Texte), `gtb_eingefroren.py` (eingefrorene Messungen) | Die Annahmen stehen wortgleich in App und README und werden verglichen; die Tabellen werden nicht bei jedem Testlauf neu gemessen |
| `modul_frisch.py` | nicht erwähnt | aufgenommen (byte-gleich aus den Schwesterdemos) mit zwei Aufrufen in `app.py` | DEMO-PLAYBOOK §2: Modul-Neuladen für lange Sitzungen |
| Orakel „alle a bis m = 5.000“ | ein Lauf | alle a für m = 31, 101, 1.021, 4.093, dazu alle m bis 60 und 40 zufällige a bei m = 2³¹ − 1 | Laufzeit der Suite; die Vollaufzählung ist der teuerste Teil |
| Zufallsziehung bei großem m | `rng.below(m − 3)` | `zufall_unter` (mehrere 64-Bit-Wörter) | `below` liefert nur 64 Bit; bei m = 2¹²⁷ − 1 waren nur a unter 2⁶⁴ möglich, die Schrittzahlen fielen viel zu klein aus (`test_zufall_unter_deckt_den_ganzen_bereich_und_bleibt_darunter`). Für m bis 2⁶³ unverändert, die Tabellen blieben gleich |
| Aufruf in `app.py` | – | `generator_zeilen((a, m))` | Beim Bau gefunden: die Werte waren vertauscht; bei a = 0 gab das eine Division durch 0. Neuer Test `test_generator_zeilen_haengen_das_eigene_gitter_in_der_reihenfolge_a_m_an` und AppTest `test_ihr_gitter_steht_mit_richtigen_werten_in_der_tabelle_von_experiment_4` |
| Wilson-Bereich bei k = 0 oder k = n | – | Rand genau 0 beziehungsweise 1 | Gleitkomma lieferte bei k = n eine Obergrenze von 0,9999999999999999, kleiner als der gezählte Anteil 1; gefunden vom Test `test_wilson_bereich_erfuellt_die_definition` |
| Verdikt Experiment 1 bei einer Linie | – | „auf 1 Linie“ statt „auf 1 Linien“ | Fund des Verdikt-Tests (a = 0) |
| Probedivision für m − 1 | bis 10⁶ | bis 300.000 | Laufzeit des Tests bei m ≈ 2·10¹⁴; der Wert „offen“ kann dadurch bei größeren Resten früher auftreten |

**Neu gemessene Zahlen** (alt im Plan → neu hier, Ausgabe `gtb_eingefroren.py --messen`): Güte-Median 0,449 → 0,451; unter 0,25: 28,2 % → 27,1 %; unter 0,1: 11,2 % → 10,3 %; unter 0,05: 5,5 % → 5,1 %; unter 0,01: 1,3 % → 1,2 %;
größter Gütewert 0,994 → 0,981; Schritte im Mittel 7,23 → 7,19 und höchstens 11 → 12 (3.000 a zu m = 2³¹ − 1); 2¹²⁷ − 1: 26,66 → 26,63 Schritte; 2⁶¹ − 1: 13,3 → 13,20. Vermutlich liegt der Grund in den anderen Zufalls-Seeds dieser
Demo (ab 10.100.000); die Plan-Zahlen stammen aus der Vormessung (nicht nachgeprüft, ob dort dieselbe Zufallsquelle lief). Das Mittel des Fehleranteils der reduzierten Basis liegt je m zwischen 6,8 % und 8,0 % (Plan: 6,8 % bis 7,8 %).

**Nicht geschrieben wird:** „98,9 %“ als Mittel über alle m, „34,7 %“ für die gegebene Basis, „RANDU fällt in 2D durch“ (es fällt erst in drei Dimensionen auf; das ist nicht Teil dieser Demo) und „bessere Güte heißt weniger Fehler“.

## Verifikation

- **Handbeispiel:** `tests/test_handbeispiel.py` rechnet alle Zahlen der von Hand nachgerechneten Beispiele (A, B, Beispielgitter, Fibonacci, Eindeutigkeit) nach, mit Referenzfunktionen aus `tests/orakel_hilfe.py` (Brüche, Vollaufzählung, Probepunkte).
- **Orakel:** `tests/test_oracle_gitterbasis.py`: Reduktion gegen Bruchrechnung und Vollaufzählung des kürzesten Vektors, Reduziertheit nach Definition, nächster Gitterpunkt gegen Aufzählung, Fehleranteil gegen den Polygonschnitt der Referenz und gegen Probepunkte, geschlossene Formel an 335 Gram-Matrizen, Wilson-Bereich gegen die Definition, Vollperiodengenerator gegen die Ordnung durch Potenzieren.
- **Eigenschaften und Randfälle:** `tests/test_gitter.py`, `tests/test_runden.py` (Determinante bleibt, Hermite-Schranken, a = 0, a = 1, a = m − 1, m = 2 und 3, a² ≡ −1, a ≥ m, ggT(a, m) > 1; Formel an den 1.626 Gittern der Tabelle).
- **Verdikte:** `tests/test_verdicts.py` an von Hand gesetzten Werten, jede Schwelle und jeder Zweig.
- **Eingefrorene Messungen und Zahlen der README:** `tests/test_eingefroren.py`, `tests/test_claims.py` (jede Zahl der Tabelle oben, Annahmen-Block wortgleich).
- **Kopien:** `tests/test_copies.py` (Hash-Pins von `gtb_rng.py`, `modul_frisch.py` und `tests/test_modul_frisch.py`, lokal Vergleich mit der Quelle).
- **Oberfläche:** AppTest mit einer gemeinsamen App (`tests/test_app.py`: jeder Button, Regler an den Grenzen, Randfälle in den Textfeldern, 10³⁸, Schrittregler) und Footer-Test; **Layout:** Schnellstart oben, fester Kopf, aktives Preset hervorgehoben, jede Änderung eines Reglers hebt die Markierung auf (`tests/test_layout.py`).
- **Nicht gemacht:** Mutationstests (seit 2026-10-28 nicht mehr vorgesehen), Messung der Laufzeit auf Streamlit Cloud, Prüfung im Browser (nur AppTest).

**210 Tests** (`pytest tests --collect-only -q`), Laufzeit der Suite seriell rund eine Minute (zwei Läufe: 79 s und 55 s auf einem wenig belasteten Rechner; `pytest-xdist` stand im Test-Umfeld nicht zur Verfügung; die Laufzeit hängt stark von der Last des Rechners ab).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik, kein Port) |
| `app.py` | Streamlit-App: Kopf, Reduktion Schritt für Schritt, vier Experimente, Grenzen |
| `gtb_constants.py` | Regler-Grenzen, feste Annahmen, Farben, Presets, bekannte Generatoren |
| `gtb_gitter.py` | Kern: Normalform, Lagrange-Gauß, Gram-Matrix, Güte, Hermite-Normalform, Basiswechsel, Primzahltest, Generatorstatus |
| `gtb_runden.py` | Kern: Runden, nächster Gitterpunkt, exakter Fehleranteil (Polygonschnitt) und Formel, Stichprobe, Wilson-Bereich, Zufallsziehung bis 10³⁸ |
| `gtb_evaluation.py` | Formatierer, Kennzahlen je Experiment, Verdikt-Logik (reine Funktionen) |
| `gtb_eingefroren.py` | eingefrorene Messungen (Tabelle „Fehleranteil nach m“, Güte-Verteilung) mit `--messen` und `--check` |
| `gtb_texte.py` | lange Texte: Annahmen und Grenzen (wortgleich in dieser README), Lesehilfe, Formeln, Literatur |
| `gtb_presets.py` | Permalink (Begrenzen), Presets (Schnellstart in der Seitenleiste, aktives Preset hervorgehoben), Zufalls-Seed-Button |
| `gtb_layout.py` | Fester Kopf (Stylesheet) |
| `gtb_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `gtb_rng.py` | SplitMix64-Zufallsquelle (Kopie der Vorlage des Portfolios) |
| `modul_frisch.py` | lädt nach Code-Änderungen die Module neu (Kopie aus den Schwesterdemos) |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/conftest.py` | Pfade und das Beispiel A |
| `tests/orakel_hilfe.py` | unabhängige Referenzrechnung (Brüche, Aufzählung, Probepunkte) |
| `tests/test_handbeispiel.py` | die Handbeispiele der Planung |
| `tests/test_oracle_gitterbasis.py` | Orakel-Tests |
| `tests/test_gitter.py`, `tests/test_runden.py` | Eigenschaften und Randfälle |
| `tests/test_verdicts.py` | Verdikte an von Hand gesetzten Werten |
| `tests/test_eingefroren.py` | eingefrorene Messungen gegen Neurechnung |
| `tests/test_claims.py` | jede Zahl dieser README als Test |
| `tests/test_copies.py` | Hash-Pins der Kopien |
| `tests/test_modul_frisch.py` | Test von `modul_frisch.py` (Kopie) |
| `tests/test_app.py`, `tests/test_layout.py`, `tests/test_footer.py` | AppTest-Rauchtest, Layout, Footer |
| `tests/test_runtime_imports.py` | Laufzeit-Importe der Cloud |

## Bewusst nicht umgesetzt

- **Drei und mehr Dimensionen:** RANDU zeigt seine Ebenen erst in drei Dimensionen; dafür braucht es die LLL-Reduktion (Folgestück der Linie).
- **Kürzester Vektor in beliebiger Dimension und nächster Gitterpunkt bei Zielen nahe am Gitter:** eigene Stücke der Linie.
- **Mutationstests:** nicht vorgesehen (DEMO-PLAYBOOK §12).
- **Messung gleich verteilter Ziele nur für Primitivwurzeln:** nicht gemessen (siehe Grenzen).

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
python gtb_eingefroren.py --check   # rechnet die eingefrorenen Messungen neu und vergleicht (GESAMT: 71 Prüfungen, 0 Fehler)
```

## Literatur (Lesestufen G und K, nicht am Original geprüft)

J.-L. Lagrange, Recherches d'arithmétique (1773) und C. F. Gauß, Disquisitiones Arithmeticae (1801) zur Reduktion; G. Marsaglia, Random numbers fall mainly in the planes (PNAS, 1968);
D. E. Knuth, The Art of Computer Programming, Bd. 2, Abschnitt 3.3.4 (Spektraltest).

Gebaut mit Streamlit und Plotly.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Teil der Linie „Gitterreduktion erklärt“. Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
