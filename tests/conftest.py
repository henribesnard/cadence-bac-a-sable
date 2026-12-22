"""Configuration commune des tests : isolation du carnet réel."""

import pytest


@pytest.fixture(autouse=True)
def carnet_isole(tmp_path, monkeypatch):
    """Dirige le carnet vers un répertoire temporaire pour chaque test.

    `CARNET_FICHIER`, `HOME` et `XDG_DATA_HOME` pointent sous `tmp_path`, de sorte
    qu'aucun test, ni aucun sous-processus qu'il lance, ne touche au carnet réel.
    """
    fichier = tmp_path / "carnet.txt"
    monkeypatch.setenv("CARNET_FICHIER", str(fichier))
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg-data"))
    return fichier
