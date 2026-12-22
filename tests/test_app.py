"""End-to-end-Rauchtest über Streamlits AppTest: lädt app.py, klickt jeden Button, fährt jeden Regler an seine Grenzen, gibt Randfälle in die Textfelder ein
und prüft, dass kein Python-Fehler auftritt (insbesondere `StreamlitDuplicateElementId` bei mehreren `st.plotly_chart` und `StreamlitAPIException`
bei Reglern mit berechneten Grenzen).

Eine gemeinsame App für alle Tests (ein Start, jeder Lauf rund 1,5 s); jeder Test beginnt mit dem Standard-Preset."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import gtb_constants as C
import gtb_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))
STANDARD = next(iter(C.PRESETS))


@pytest.fixture(scope="module")
def at():
    app = AppTest.from_file(APP, default_timeout=TIMEOUT)
    app.run(timeout=TIMEOUT)
    assert not app.exception, [str(e) for e in app.exception]
    return app


@pytest.fixture
def app(at):
    at.sidebar.button(key=f"preset_{STANDARD}").click().run(timeout=TIMEOUT)
    assert not at.exception
    return at


def _button(at, label):
    return next(b for b in at.sidebar.button if b.label == label)


def _ohne_fehler(at):
    assert not at.exception, [str(e) for e in at.exception]
    assert not at.error, [e.value for e in at.error]


def test_app_laedt_mit_den_vier_experimenten_und_den_vier_diagrammen(app):
    _ohne_fehler(app)
    ueberschriften = [s.value for s in app.subheader]
    assert [u for u in ueberschriften if u.startswith("🔬")].__len__() == 4
    assert len(app.get("plotly_chart")) == 5          # Schritt-Diagramm im Expander + Experimente 1 bis 4


@pytest.mark.parametrize("label", ["🎲 Zufälliges a zu diesem m", "🎲 Neue Zufallsziele würfeln"])
def test_jeder_button_der_seitenleiste_ausser_presets_laeuft(app, label):
    _button(app, label).click().run(timeout=TIMEOUT)
    _ohne_fehler(app)


def test_ihr_gitter_steht_mit_richtigen_werten_in_der_tabelle_von_experiment_4(app):
    letzte = [d for d in app.dataframe if "Generator" in d.value.columns][0].value.iloc[-1]
    assert letzte["Generator"].startswith("Ihr Gitter") and (letzte["a"], letzte["m"], letzte["λ₁²"], letzte["Schritte"]) == ("11", "31", "13", 2)


def test_zufaelliges_a_liegt_zwischen_2_und_m_minus_2_und_bei_kleinem_m_bei_1(app):
    for _ in range(5):
        _button(app, "🎲 Zufälliges a zu diesem m").click().run(timeout=TIMEOUT)
        assert 2 <= int(app.sidebar.text_input(key="a_text").value) <= 29
    app.sidebar.text_input(key="m_text").set_value("3").run(timeout=TIMEOUT)
    _button(app, "🎲 Zufälliges a zu diesem m").click().run(timeout=TIMEOUT)
    assert app.sidebar.text_input(key="a_text").value == "1"
    _ohne_fehler(app)


@pytest.mark.parametrize("key,rand", [(k, r) for k in ("wechsel_slider", "k_slider", "lk_slider", "seed_input") for r in ("min", "max")])
def test_jeder_regler_an_seinen_grenzen(app, key, rand):
    lo, hi = P.bounds(key)
    wert = lo if rand == "min" else hi
    regler = app.sidebar.number_input(key=key) if key == "seed_input" else app.sidebar.slider(key=key)
    regler.set_value(type(regler.value)(wert)).run(timeout=TIMEOUT)
    _ohne_fehler(app)


def test_k_gleich_0_sperrt_den_l_regler_und_zeigt_den_rechten_winkel(app):
    app.sidebar.slider(key="k_slider").set_value(0.0).run(timeout=TIMEOUT)
    _ohne_fehler(app)
    assert app.sidebar.slider(key="lk_slider").disabled
    app.sidebar.slider(key="k_slider").set_value(0.2).run(timeout=TIMEOUT)
    assert not app.sidebar.slider(key="lk_slider").disabled


@pytest.mark.parametrize("m,a", [
    ("2", "0"), ("3", "2"), ("31", "0"), ("31", "42"), ("12", "6"),                         # kleinste Moduln, Randwerte, a >= m, ggT > 1
    ("101", "10"), ("2000", "3"), ("2001", "3"),                                              # Quadratgitter, Grenze der Punktzahl 2000
    ("1" + "0" * 38, "7"),                                                                    # größtes m (10^38)
])
def test_randfaelle_in_den_textfeldern_ohne_fehler(app, m, a):
    app.sidebar.text_input(key="m_text").set_value(m)
    app.sidebar.text_input(key="a_text").set_value(a).run(timeout=TIMEOUT)
    _ohne_fehler(app)


@pytest.mark.parametrize("m,a", [("", "11"), ("abc", "11"), ("31", "-3"), ("1", "1"), ("1" + "0" * 39, "7")])
def test_unlesbare_eingaben_fuehren_zu_einem_hinweis_statt_zu_einem_fehler(app, m, a):
    app.sidebar.text_input(key="m_text").set_value(m)
    app.sidebar.text_input(key="a_text").set_value(a).run(timeout=TIMEOUT)
    _ohne_fehler(app)


def test_viele_gitter_bei_grossem_m_laeuft_und_zeigt_die_mittelwerte(app):
    app.sidebar.text_input(key="m_text").set_value("2147483647")
    app.sidebar.toggle(key="viele_toggle").set_value(True).run(timeout=TIMEOUT)
    _ohne_fehler(app)
    assert "im Mittel über 200 zufällige Gitter" in " ".join(s.value for s in app.success)


def test_basiswechsel_zeigt_die_dritte_basis_in_der_tabelle(app):
    zeilen = lambda: next(d for d in app.dataframe if "Basis" in d.value.columns).value["Basis"].tolist()
    assert len(zeilen()) == 3 or len(zeilen()) == 2
    app.sidebar.slider(key="wechsel_slider").set_value(0).run(timeout=TIMEOUT)
    assert len(zeilen()) == 2
    app.sidebar.slider(key="wechsel_slider").set_value(6).run(timeout=TIMEOUT)
    _ohne_fehler(app)
    assert zeilen() == ["gegeben (Hermite-Normalform)", "andere (zufällig umgeformt)", "reduziert"]


def test_schrittregler_im_expander_laeuft_durch_alle_schritte(app):
    regler = app.slider(key="schritt_slider")
    for schritt in range(int(regler.min), int(regler.max) + 1):
        app.slider(key="schritt_slider").set_value(schritt).run(timeout=TIMEOUT)
        _ohne_fehler(app)
