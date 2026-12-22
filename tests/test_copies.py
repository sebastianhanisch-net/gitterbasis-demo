"""Kopien: `gtb_rng.py` ist die byte-gleiche Kopie der Vorlage `tools/templates/rng_splitmix64_exact.py` des Website-Repos, `modul_frisch.py` und sein Test
stammen byte-gleich aus den Demos der Reihe mit demselben Stand. Lokal wird gegen die Quelle verglichen (falls vorhanden), überall gegen einen festen Hash."""

import hashlib
from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parent.parent
ABLAGE = WURZEL.parent
SHA256 = {
    "gtb_rng.py": "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f",
    "modul_frisch.py": "1f65e9666916670cd8e3b3266ea79f27ddb112180ab42a7eecbc795e79ce48e7",
    "tests/test_modul_frisch.py": "4a4ab298e3d1fc99635544d34647c61f614c8c98edf77b5dd9e84ae3bfad2d38",
}
QUELLEN = {
    "gtb_rng.py": ABLAGE / "sebastianhanisch-website" / "tools" / "templates" / "rng_splitmix64_exact.py",
    "modul_frisch.py": ABLAGE / "zielnetz-demo" / "modul_frisch.py",
    "tests/test_modul_frisch.py": ABLAGE / "zielnetz-demo" / "tests" / "test_modul_frisch.py",
}


@pytest.mark.parametrize("datei", list(SHA256))
def test_kopie_hat_den_festen_hash(datei):
    assert hashlib.sha256((WURZEL / datei).read_bytes()).hexdigest() == SHA256[datei]


@pytest.mark.parametrize("datei", list(QUELLEN))
def test_kopie_gleich_der_quelle_falls_vorhanden(datei):
    if not QUELLEN[datei].is_file():
        pytest.skip("Quelle liegt nicht neben der Demo (CI)")
    assert (WURZEL / datei).read_bytes() == QUELLEN[datei].read_bytes()
