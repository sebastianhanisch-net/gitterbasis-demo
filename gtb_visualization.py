"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben.

Pfeile sind Annotationen (Daten-Koordinaten), keine Spuren: so haben sie Spitzen und lassen die Achsen unverändert."""

import plotly.graph_objects as go

import gtb_constants as C


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=360):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.2), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def _pfeil(fig, v, farbe, name, dash=None, versatz=(0, 0)):
    fig.add_annotation(
        x=v[0], y=v[1], ax=versatz[0], ay=versatz[1], xref="x", yref="y", axref="x", ayref="y", showarrow=True, arrowhead=2, arrowsize=1.2,
        arrowwidth=2.5, arrowcolor=farbe, text=f"<b>{name}</b>", font=dict(color=farbe, size=13), bgcolor="rgba(255,255,255,0.75)",
        xanchor="left", yanchor="bottom",
    )


def _linie_im_quadrat(p0, richtung, m):
    """Strecke der Geraden p0 + t * richtung im Quadrat [0, m]^2 (Liang-Barsky); None, wenn sie das Quadrat verfehlt."""
    t0, t1 = -1e18, 1e18
    for pos, d in ((p0[0], richtung[0]), (p0[1], richtung[1])):
        if d == 0:
            if pos < 0 or pos > m:
                return None
            continue
        a, b = (0 - pos) / d, (m - pos) / d
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
    if t0 >= t1:
        return None
    return (p0[0] + t0 * richtung[0], p0[1] + t0 * richtung[1]), (p0[0] + t1 * richtung[0], p0[1] + t1 * richtung[1])


def build_gitter(m, pts, basen, linien_basis=None, linien_nummern=None, key_hoehe=420):
    """Gitterpunkte im Quadrat [0, m)^2, optional die Linien parallel zu b1 der Basis `linien_basis` (j = Nummern) und Pfeile je Basis.
    `basen`: Liste (Name, (b1, b2), Farbe). Gleicher Maßstab auf beiden Achsen (scaleanchor mit autorange, nie mit festem Bereich)."""
    fig = go.Figure()
    if linien_basis is not None and linien_nummern:
        b1, b2 = linien_basis
        for j in linien_nummern:
            seg = _linie_im_quadrat((j * b2[0], j * b2[1]), b1, m)
            if seg:
                fig.add_trace(go.Scatter(x=[seg[0][0], seg[1][0]], y=[seg[0][1], seg[1][1]], mode="lines", line=dict(color=C.COLOR_LINIEN, width=1.5),
                                         hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="markers", marker=dict(size=7, color=C.COLOR_PUNKTE),
                             name="Gitterpunkte", hovertemplate="(%{x}, %{y})<extra></extra>"))
    for i, (name, (b1, b2), farbe) in enumerate(basen):
        _pfeil(fig, b1, farbe, f"{name}: b₁", versatz=(0, 0))
        _pfeil(fig, b2, farbe, f"{name}: b₂", versatz=(0, 0))
    # Rand: zwei unsichtbare Marker an den Ecken des Quadrats und der Pfeilspitzen, damit die Pfeile im Bild liegen
    xs = [0, m] + [v[0] for _, bb, _ in basen for v in bb]
    ys = [0, m] + [v[1] for _, bb, _ in basen for v in bb]
    fig.add_trace(go.Scatter(x=[min(xs), max(xs)], y=[min(ys), max(ys)], mode="markers", marker=dict(opacity=0), hoverinfo="skip", showlegend=False))
    fig.update_xaxes(title_text="x")
    fig.update_yaxes(title_text="a·x mod m", scaleanchor="x", scaleratio=1)
    fig.update_layout(showlegend=False)
    return _base(fig, key_hoehe)


def build_fehler(r):
    """Fehleranteile beider Basen: exakt (Balken) und Stichprobe mit 80-%-Wilson-Bereich (Punkte mit Fehlerbalken)."""
    namen = ["gegebene Basis", "reduzierte Basis"]
    exakt = [100 * r.exakt_gegeben, 100 * r.exakt_red]
    stich = [100 * r.fehler_gegeben / r.ziele, 100 * r.fehler_red / r.ziele]
    unten = [stich[0] - 100 * r.wilson_gegeben[0], stich[1] - 100 * r.wilson_red[0]]
    oben = [100 * r.wilson_gegeben[1] - stich[0], 100 * r.wilson_red[1] - stich[1]]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=namen, y=exakt, marker_color=[C.COLOR_GEGEBEN, C.COLOR_REDUZIERT], name="exakt", hovertemplate="%{x}: %{y:.2f} %<extra>exakt</extra>"))
    fig.add_trace(go.Scatter(x=namen, y=stich, mode="markers", marker=dict(color="black", size=9), name="Stichprobe",
                             error_y=dict(type="data", symmetric=False, array=oben, arrayminus=unten, color="black"),
                             hovertemplate="%{x}: %{y:.2f} %<extra>Stichprobe</extra>"))
    fig.update_yaxes(title_text="Runden liegt daneben (% der Ziele)", range=[0, 105])
    return _base(fig, 330)


def build_formel(punkte_presets, aktuell, n=C.FORMEL_PROBEPUNKTE):
    """Höhenlinien von f(k, l) = (k + l - 2kl) / (4 (1 - kl)) über 0 <= l <= k <= 1/2; Marken: Hexagon, Presets, aktuelle Einstellung."""
    ks = [i * 0.5 / (n - 1) for i in range(n)]
    z = [[((k + l - 2 * k * l) / (4 * (1 - k * l))) if l <= k + 1e-12 else None for k in ks] for l in ks]   # Zeile = l, Spalte = k
    fig = go.Figure()
    fig.add_trace(go.Contour(x=ks, y=ks, z=z, contours=dict(start=0, end=1 / 6, size=1 / 60, showlabels=True, labelfont=dict(size=10)),
                             colorscale="Blues", showscale=False, line=dict(width=1), hovertemplate="k = %{x:.2f}, l = %{y:.2f}: f = %{z:.3f}<extra></extra>",
                             name="f"))
    fig.add_trace(go.Scatter(x=[p["k"] for p in punkte_presets], y=[p["l"] for p in punkte_presets], mode="markers+text",
                             text=[p["name"].split(" (")[0] for p in punkte_presets], textposition="top left",
                             marker=dict(size=10, color=C.COLOR_REDUZIERT, line=dict(color="white", width=1)), name="Beispielgitter",
                             hovertemplate="%{text}: k = %{x:.3f}, l = %{y:.3f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[0.5], y=[0.5], mode="markers+text", text=["Hexagon"], textposition="bottom right",
                             marker=dict(size=13, symbol="diamond", color=C.COLOR_MARKE), name="Hexagon", hovertemplate="Hexagon: f = 1/6<extra></extra>"))
    fig.add_trace(go.Scatter(x=[float(aktuell[0])], y=[float(aktuell[1])], mode="markers", marker=dict(size=14, symbol="star", color=C.COLOR_GEGEBEN,
                                                                                                    line=dict(color="black", width=1)),
                             name="Einstellung", hovertemplate="Einstellung: k = %{x:.2f}, l = %{y:.3f}<extra></extra>"))
    fig.update_xaxes(title_text="k = |g₁₂| ÷ g₁₁", range=[-0.02, 0.52])
    fig.update_yaxes(title_text="l = |g₁₂| ÷ g₂₂", range=[-0.02, 0.52])
    fig.update_layout(showlegend=False)
    return _base(fig, 400)


def build_guete(werte, marken):
    """Histogramm der Güte über zufällige Multiplikatoren zu m = 2^31 - 1, darüber die Güte bekannter Generatoren als senkrechte Marken."""
    fig = go.Figure(go.Histogram(x=werte, xbins=dict(start=0, end=1.0001, size=0.05), marker_color=C.COLOR_PUNKTE, name="zufällige a",
                                 hovertemplate="Güte %{x}: %{y} Multiplikatoren<extra></extra>"))
    for i, (name, g) in enumerate(marken):
        fig.add_vline(x=g, line=dict(color=C.COLOR_MARKE, width=1.5, dash="dot"))
        fig.add_annotation(x=g, y=1 - 0.09 * (i % 4), yref="paper", text=name, showarrow=False, xanchor="left", font=dict(size=10, color=C.COLOR_MARKE),
                           bgcolor="rgba(255,255,255,0.7)")
    fig.update_xaxes(title_text="Güte S₂ in zwei Dimensionen", range=[0, 1.02])
    fig.update_yaxes(title_text="Zahl der Multiplikatoren")
    fig.update_layout(bargap=0.05, showlegend=False)
    return _base(fig, 340)
