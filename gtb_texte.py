"""Lange Texte der App (Grenzen, Annahmen, Formeln). Der Annahmen-Block steht wortgleich in der README; `tests/test_claims.py` vergleicht beide."""

GRENZEN_TABELLE = """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **(m, a) ist ein Vollperiodengenerator** (m prim, a Primitivwurzel) | Sonst durchläuft die Folge nur einen Teil des Gitters (bei m = 2ᵏ, bei zusammengesetztem m und bei kleiner Ordnung von a, etwa a² ≡ −1). Die Güte und alle Anteile gelten für das volle Gitter, nicht für die Folge. Die App sagt zu jedem (m, a), welcher Fall vorliegt. | – |
| **Zwei Dimensionen genügen** | Ein guter Wert in zwei Dimensionen sagt nichts über die dritte (Experiment 4). Wie sich die dritte Dimension zeigt, ist nicht Teil dieser Demo. | die folgenden Demos der Reihe (LLL-Reduktion, kürzester Vektor) |
| **Ziele liegen gleichverteilt modulo Gitter** | Liegen die Ziele nahe an Gitterpunkten (Gitterpunkt plus kleines Rauschen), gilt der Fehleranteil nicht; dafür gibt es hier keine Messung. | die Demo „Nächsten Vektor finden“ der Reihe |
| **Die Multiplikatoren a sind gleichverteilt in 2 bis m − 2** | Die Tabelle mittelt über zufällige a (bei m ≤ 101 über alle), nicht nur über Primitivwurzeln; ob nur Primitivwurzeln andere Mittelwerte geben, ist nicht gemessen. | – |
| **Gleichstand zählt als richtig** | Ziele mit zwei gleich nahen Gitterpunkten bilden eine Menge vom Maß 0; die Anteile ändern sich dadurch nicht. | – |
"""

ANNAHMEN_MARKDOWN = """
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
"""

MATHE_LESEHILFE = """
**Lesehilfe.** *Gegeben:* zwei ganze Zahlen m ≥ 2 und a. *Gesucht:* eine Basis des Gitters aus kurzen Vektoren (reduzierte Basis), die Güte des Gitters und der Anteil der Ziele,
bei denen Runden der Koordinaten in einer Basis nicht den nächsten Gitterpunkt liefert.

| Symbol | Bedeutung |
|---|---|
| m, a | Modul und Multiplikator des Generators x → a·x mod m |
| L | Gitter aller ganzzahligen Punkte (x, y) mit y ≡ a·x (mod m); Determinante m |
| b₁, b₂ | Basisvektoren (Zeilen der Basismatrix B) |
| g₁₁, g₁₂, g₂₂ | Skalarprodukte b₁·b₁, b₁·b₂, b₂·b₂ (Gram-Matrix) |
| μ | b₁·b₂ ÷ \\|b₁\\|², die Schiefe der Basis |
| λ₁², λ₂² | Längenquadrate des kürzesten Vektors und des zweiten Minimums |
| S₂ | Güte λ₁² ÷ (γ₂·m), höchstens 1 |
| t, c | Ziel und seine Koordinaten c = t·B⁻¹ in der Basis |
| f | Fehleranteil des Rundens |
| k, l | \\|g₁₂\\| ÷ g₁₁ und \\|g₁₂\\| ÷ g₂₂ der reduzierten Basis |
"""

MATHE_FORMELN = r"""
**Gitter und Basiswechsel.** $L=\{(x,y)\in\mathbb Z^2: y\equiv a\,x \pmod m\}$, $\det L=m$. Jede Basis $B'=UB$ mit $U\in\mathbb Z^{2\times 2}$, $\det U=\pm 1$ erzeugt dasselbe Gitter.
Die gegebene Basis $b_1=(1,a),\ b_2=(0,m)$ ist die Hermite-Normalform (eindeutig je Gitter).

**Reduktion (Lagrange-Gauß).** Mit $g_{ij}=b_i\cdot b_j$ und $\mu=g_{12}/g_{11}$ heißt die Basis reduziert, wenn $|\mu|\le\tfrac12$ und $g_{11}\le g_{22}$. Ein Schritt ist $b_2\leftarrow b_2-\lfloor\mu\rceil\,b_1$
(nach Tausch, falls $g_{22}<g_{11}$); er endet bei $\lfloor\mu\rceil=0$. Dann ist $b_1$ ein kürzester Vektor, $\lambda_1^2=g_{11}$, und $\lambda_2^2=g_{22}$ das zweite Minimum; $|b_1||b_2|\le\tfrac{2}{\sqrt3}\,m$.

**Güte.** $S_2=\lambda_1^2/(\gamma_2\,m)\le 1$ mit $\gamma_2=2/\sqrt3$ (Hermite-Konstante der Dimension 2). Die Punkte liegen auf parallelen Linien im Abstand $m/\lambda_1$.

**Runden und Fehleranteil.** Zum Ziel $t$ ist $c=tB^{-1}$ und der Rundungspunkt $r=\lfloor c\rceil B$. Fehler: $|t-r|>\min_{v\in L}|t-v|$. In den Koordinaten $c$ ist das Rundungsgebiet das Quadrat $Q=[-\tfrac12,\tfrac12]^2$,
und der Nullpunkt ist der nächste Gitterpunkt genau in der Voronoi-Zelle $V$ (Schnitt der Halbebenen $2\,u\,G\,c^{\top}\le u\,G\,u^{\top}$ für die Gitterkoordinaten $u$ der relevanten Vektoren, $G$ die Gram-Matrix). Der exakte Fehleranteil ist $f=1-\operatorname{Fläche}(Q\cap V)$.

**Geschlossene Formel für die reduzierte Basis.** Mit $k=|g_{12}|/g_{11}$ und $l=|g_{12}|/g_{22}$ ($0\le l\le k\le\tfrac12$):
$$f=\frac{k+l-2kl}{4\,(1-kl)}\ \le\ \frac16 .$$
*Skizze:* An der Ecke $(\tfrac12,\tfrac12)$ von $Q$ schneiden die Halbebenen zu $b_1$ und $b_2$ zwei Dreiecke mit den Flächen $k/8$ und $l/8$ ab, die sich in einem Viereck der Fläche $\tfrac{kl(2-k-l)}{8(1-kl)}$ überlappen; die gegenüberliegende Ecke liefert dasselbe.
Der Zähler der Ableitung nach $l$ ist $(1-k)^2>0$ und $f$ ist symmetrisch in $k$ und $l$; $f$ wächst also in beiden und ist bei $k=l=\tfrac12$ am größten. Die Skizze und die Formel sind nicht für alle Fälle ausgeschrieben bewiesen, sondern am Polygonschnitt geprüft (siehe README).

**Literatur** (Lesestufen G und K, nicht am Original geprüft): J.-L. Lagrange, Recherches d'arithmétique (1773) und C. F. Gauß, Disquisitiones Arithmeticae (1801) zur Reduktion; G. Marsaglia, Random numbers fall mainly in the planes (PNAS, 1968);
D. E. Knuth, The Art of Computer Programming, Bd. 2, Abschnitt 3.3.4 (Spektraltest).
"""
