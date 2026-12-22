"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben.

Die Hervorhebung ist zustandslos (`aktives_preset` vergleicht jeden Regler aus SETTING_SPECS mit dem Preset). Der Test unten stellt
sicher, dass wirklich JEDER Regler der Seitenleiste dort steht: sonst bliebe das Preset trotz Änderung markiert.

Alle Tests teilen EINE laufende App (der erste Start kostet Sekunden, jeder weitere Lauf rund 1,5 s); jeder Test beginnt mit dem Anklicken des Standard-Presets."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import gtb_constants as C
import gtb_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")
STANDARD = next(iter(C.PRESETS))


@pytest.fixture(scope="module")
def at():
    app = AppTest.from_file(APP, default_timeout=180)
    app.run()
    assert not app.exception, [str(e) for e in app.exception]
    return app


@pytest.fixture
def app(at):
    at.sidebar.button(key=f"preset_{STANDARD}").click().run()
    assert not at.exception
    return at


def _typen(at) -> dict:
    """Button-Typ je Preset-Name (die Preset-Buttons der Seitenleiste)."""
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _anders(state_key, aktuell):
    """Ein vom aktuellen verschiedener, gültiger Wert für den Regler (Text-, Schalter- und Zahlenregler)."""
    spec = P.SETTING_SPECS[state_key]
    if state_key == "m_text":
        return "97" if aktuell != "97" else "89"
    if state_key == "a_text":
        return "5" if aktuell != "5" else "6"
    if isinstance(spec.default, bool):
        return not aktuell
    return spec.hi if aktuell != spec.hi else spec.lo


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} steht nicht in der Seitenleiste")


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich(app):
    assert [b.label for b in app.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)  # die ersten Buttons der Seitenleiste
    assert not [b for b in app.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf(app):
    assert "st-key-kopf" in " ".join(h.proto.body for h in app.get("html"))  # das Stylesheet setzt an der Klasse des Containers an
    assert app.title[0].value


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben(app):
    assert [name for name, typ in _typen(app).items() if typ == "primary"] == [STANDARD]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_bleibt_es_im_naechsten_lauf(app, name):
    app.sidebar.button(key=f"preset_{name}").click().run()
    assert [n for n, typ in _typen(app).items() if typ == "primary"] == [name]
    app.run()
    assert [n for n, typ in _typen(app).items() if typ == "primary"] == [name]


def test_jeder_regler_der_seitenleiste_steht_in_setting_specs(app):
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(app.sidebar, art) if w.key}
    fehlt = schluessel - set(P.SETTING_SPECS)
    assert not fehlt, f"Regler {sorted(fehlt)} fehlen in SETTING_SPECS: ihre Änderung hebt das aktive Preset nicht auf"
    assert set(P.SETTING_SPECS) <= schluessel


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_ein_preset_setzt_jeden_regler_auch_den_ohne_eintrag(app, name):
    """Alle Regler vorher verstellen, dann anklicken: jeder Regler hat danach den Wert des Presets bzw. den Standard, das Preset ist markiert."""
    for state_key in P.SETTING_SPECS:
        regler = _regler(app, state_key)
        regler.set_value(_anders(state_key, regler.value))
    app.run()
    app.sidebar.button(key=f"preset_{name}").click().run()
    assert not app.exception
    preset_key_of = {state_key: key for key, state_key in P.PRESET_KEYS.items()}
    for state_key, spec in P.SETTING_SPECS.items():
        erwartet = C.PRESETS[name].get(preset_key_of.get(state_key), spec.default)
        assert _regler(app, state_key).value == erwartet, (name, state_key)
    assert _typen(app)[name] == "primary"


@pytest.mark.parametrize("state_key", list(P.SETTING_SPECS))
def test_jede_aenderung_eines_reglers_hebt_die_hervorhebung_auf(app, state_key):
    regler = _regler(app, state_key)
    regler.set_value(_anders(state_key, regler.value)).run()
    assert not app.exception
    assert "primary" not in _typen(app).values()
    app.sidebar.button(key=f"preset_{STANDARD}").click().run()      # erneutes Anklicken markiert wieder
    assert _typen(app)[STANDARD] == "primary"
