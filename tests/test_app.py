"""Tests de fumée de l'application Streamlit : chaque page s'exécute sans erreur."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from churn import data

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")
PAGES = [None, "views/predire.py", "views/portefeuille.py", "views/pilotage.py", "views/modele.py"]


@pytest.mark.parametrize("page", PAGES, ids=["accueil", "client", "portefeuille", "pilotage", "modele"])
def test_page_sans_erreur(page):
    if page in ("views/portefeuille.py", "views/pilotage.py") and not data.raw_data_available():
        pytest.skip("jeu de démonstration absent")
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    if page:
        at.switch_page(page)
        at.run()
    assert not at.exception, [e.value for e in at.exception]


def test_profil_type_change_le_score():
    """Charger le profil « Client fidèle » doit faire baisser l'indice affiché."""
    at = AppTest.from_file(APP, default_timeout=120)
    at.run()
    at.switch_page("views/predire.py")
    at.run()
    risky = next(b for b in at.button if b.label == "Client à risque")
    risky.click().run()
    gauge_risky = next(m.value for m in at.markdown if "Indice de risque" in m.value and "sur 100" in m.value)
    loyal = next(b for b in at.button if b.label == "Client fidèle")
    loyal.click().run()
    gauge_loyal = next(m.value for m in at.markdown if "Indice de risque" in m.value and "sur 100" in m.value)
    assert "Risque critique" in gauge_risky or "Risque élevé" in gauge_risky
    assert "Risque faible" in gauge_loyal
