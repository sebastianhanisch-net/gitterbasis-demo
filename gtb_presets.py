"""Permalink (Begrenzen), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio).

Besonderheit dieser Demo: m und a sind Texte aus Ziffern (bis 39 Stellen). Ein Zahlenfeld der Seitenleiste zählt in JavaScript-Zahlen und
rundet ab 2^53; als Text bleibt jede Stelle erhalten, und Python rechnet mit Ganzzahlen beliebiger Größe."""

import random
from dataclasses import dataclass

import streamlit as st

import gtb_constants as C


def zahl_text(roh: str, lo: int, hi: int | None = None, rueckfall: str | None = None) -> str:
    """Ziffernfolge auf [lo, hi] begrenzen; Unlesbares (leer, Buchstaben, Minus, zu lang) ergibt `rueckfall` (sonst lo)."""
    roh = str(roh).strip().replace(".", "").replace(" ", "")
    if not roh.isdigit() or len(roh) > 40:
        return rueckfall if rueckfall is not None else str(lo)
    wert = max(lo, int(roh))
    if hi is not None:
        wert = min(hi, wert)
    return str(wert)


def als_bool(roh) -> bool:
    return str(roh).strip().lower() in ("1", "true", "ja", "wahr")


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type | object
    default: object
    lo: float | None = None
    hi: float | None = None


SETTING_SPECS = {
    "m_text": SettingSpec("m", str, C.DEFAULT_M),
    "a_text": SettingSpec("a", str, C.DEFAULT_A),
    "wechsel_slider": SettingSpec("w", int, C.DEFAULT_WECHSEL, C.WECHSEL_MIN, C.WECHSEL_MAX),
    "viele_toggle": SettingSpec("v", als_bool, C.DEFAULT_VIELE),
    "seed_input": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
    "k_slider": SettingSpec("k", float, C.DEFAULT_K, C.K_MIN, C.K_MAX),
    "lk_slider": SettingSpec("lk", float, C.DEFAULT_LK, C.LK_MIN, C.LK_MAX),
}
PRESET_KEYS = {"m": "m_text", "a": "a_text"}   # ein Preset legt das Gitter fest; die übrigen Regler nehmen beim Anklicken ihren Standardwert


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def _begrenzt(state_key: str, wert):
    spec = SETTING_SPECS[state_key]
    if state_key == "m_text":
        return zahl_text(wert, C.M_MIN, C.M_MAX, spec.default)
    if state_key == "a_text":
        return zahl_text(wert, 0, C.M_MAX, spec.default)
    if spec.lo is not None:
        wert = max(spec.lo, wert)
    if spec.hi is not None:
        wert = min(spec.hi, wert)
    return wert


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
            st.session_state[state_key] = _begrenzt(state_key, value)
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(int(value)) if isinstance(value, bool) else str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler: ein Preset ohne Eintrag für einen Regler meint dessen Standardwert (wie `aktives_preset`).
    Sonst bliebe der alte Reglerwert stehen, und Markierung und angezeigter Fall stimmten nicht überein."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for state_key, spec in SETTING_SPECS.items():
        st.session_state[state_key] = C.PRESETS[name].get(preset_key_of.get(state_key), spec.default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None.

    Zustandslos: verglichen wird jeder Regler aus SETTING_SPECS (ein Preset ohne Eintrag für einen Regler meint dessen
    Standardwert) mit dem Session State. Ein später ergänzter Regler braucht nur seinen Eintrag in SETTING_SPECS,
    dann hebt auch seine Änderung die Markierung auf (tests/test_layout.py prüft das für jeden Regler)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielgitter laden (setzt m und a, alle übrigen Regler auf ihren Standardwert):")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    st.session_state["seed_input"] = random.randint(0, C.SEED_MAX)


def randomize_a():
    """Ein zufälliges a zum eingestellten m (UI-Zufall, nicht die Messquelle)."""
    m = int(zahl_text(st.session_state.get("m_text", C.DEFAULT_M), C.M_MIN, C.M_MAX, C.DEFAULT_M))
    st.session_state["a_text"] = str(random.randint(2, m - 2)) if m >= 5 else "1"
