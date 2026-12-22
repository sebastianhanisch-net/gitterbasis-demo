"""Kopien: `gtb_rng.py` ist die byte-gleiche Kopie der Vorlage `tools/templates/rng_splitmix64_exact.py` des Website-Repos, `modul_frisch.py` und sein Test
stammen byte-gleich aus den Demos der Reihe mit demselben Stand. Lokal wird gegen die Quelle verglichen (falls vorhanden), überall gegen einen festen Hash; beides über den Text mit LF als Zeilenende (Windows und Linux checken die Zeilenenden verschieden aus)."""

import hashlib
from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parent.parent
ABLAGE = WURZEL.parent
SHA256 = {
    "gtb_rng.py": "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f",
    "modul_frisch.py": "68af7784ee3c1774c48837c5764a4981691c04bd89dad833c2528fae61f68b2f",
    "tests/test_modul_frisch.py": "ca16cfa0936e6f53251e1d8435b23341278d0bdfeb7485ef7284f3577c8f9a8b",
}
QUELLEN = {
    "gtb_rng.py": ABLAGE / "sebastianhanisch-website" / "tools" / "templates" / "rng_splitmix64_exact.py",
    "modul_frisch.py": ABLAGE / "zielnetz-demo" / "modul_frisch.py",
    "tests/test_modul_frisch.py": ABLAGE / "zielnetz-demo" / "tests" / "test_modul_frisch.py",
}


@pytest.mark.parametrize("datei", list(SHA256))
def test_kopie_hat_den_festen_hash(datei):
    assert hashlib.sha256((WURZEL / datei).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == SHA256[datei]


@pytest.mark.parametrize("datei", list(QUELLEN))
def test_kopie_gleich_der_quelle_falls_vorhanden(datei):
    if not QUELLEN[datei].is_file():
        pytest.skip("Quelle liegt nicht neben der Demo (CI)")
    assert (WURZEL / datei).read_bytes().replace(b"\r\n", b"\n") == QUELLEN[datei].read_bytes().replace(b"\r\n", b"\n")
