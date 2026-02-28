"""
test_preprocessing.py — Tests sur la qualité des données nettoyées.

Vérifie la présence des champs obligatoires, la cohérence géographique,
et la fraîcheur des événements.
"""

import json
import pytest
from datetime import datetime, timedelta


@pytest.fixture
def evenements():
    """Charge les événements nettoyés pour les tests."""
    with open("evenements_nettoyes.json", "r", encoding="utf-8") as f:
        return json.load(f)


def test_tous_ont_un_titre(evenements):
    """Vérifie que chaque événement a un titre non vide."""
    sans_titre = [e for e in evenements if not e.get("nom")]
    assert len(sans_titre) == 0, f"{len(sans_titre)} événements sans titre"


def test_tous_ont_une_description(evenements):
    """Vérifie que chaque événement a une description non vide."""
    sans_desc = [e for e in evenements if not e.get("description")]
    assert len(sans_desc) == 0, f"{len(sans_desc)} événements sans description"


def test_tous_ont_un_champ_text(evenements):
    """Vérifie que chaque événement a un champ text pour la vectorisation."""
    sans_text = [e for e in evenements if not e.get("text")]
    assert len(sans_text) == 0, f"{len(sans_text)} événements sans champ text"


def test_region_versailles(evenements):
    """Vérifie qu'au moins 95% des événements sont à Versailles."""
    total = len(evenements)
    hors_versailles = [e for e in evenements if "versailles" not in e.get("ville", "").lower()]
    pct = (total - len(hors_versailles)) / total * 100
    assert pct >= 95, f"Seulement {pct:.1f}% à Versailles ({total - len(hors_versailles)}/{total})"


def test_fraicheur_donnees(evenements):
    """Vérifie qu'aucun événement ne date de plus d'un an."""
    il_y_a_un_an = datetime.now() - timedelta(days=365)
    trop_vieux = 0

    for e in evenements:
        date_fin = e.get("lastTiming.end", "")
        if date_fin and date_fin != "Pas de date fin":
            try:
                dt = datetime.fromisoformat(date_fin.replace("+01:00", "").replace("+02:00", ""))
                if dt < il_y_a_un_an:
                    trop_vieux += 1
            except:
                pass

    assert trop_vieux == 0, f"{trop_vieux} événements de plus d'un an"
