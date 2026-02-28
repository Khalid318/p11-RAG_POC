"""
explore_api.py — Exploration de l'API Open Agenda.

Recherche les agendas culturels actifs, compare le volume d'événements
sur une fenêtre d'un an glissant, et affiche le top 15 par nombre
d'événements. Résultat : agenda Versailles (uid 60871835) sélectionné.
"""

import os
import requests
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()


def rechercher_agendas(api_key, search="culture", limit=40):
    """Recherche les agendas culturels actifs sur Open Agenda.
    
    Args:
        api_key (str): Clé API Open Agenda.
        search (str): Mot-clé de recherche.
        limit (int): Nombre max d'agendas à récupérer.
    
    Returns:
        list: Liste d'agendas (uid, title).
    """
    url = "https://api.openagenda.com/v2/agendas?updatedAt[gte]=2025-01-01T00:00:00.000Z"
    response = requests.get(url, headers={"key": api_key}, params={"search": search, "limit": limit})
    response.raise_for_status()
    return response.json().get("agendas", [])


def compter_evenements(api_key, uid, date_gte, date_lte):
    """Compte les événements d'un agenda sur une fenêtre temporelle.
    
    Args:
        api_key (str): Clé API Open Agenda.
        uid (int): Identifiant de l'agenda.
        date_gte (str): Date minimum (ISO).
        date_lte (str): Date maximum (ISO).
    
    Returns:
        tuple: (total_all, total_1y) nombre total et sur 1 an.
    """
    header = {"key": api_key}
    base_url = f"https://api.openagenda.com/v2/agendas/{uid}/events"

    r_all = requests.get(base_url, headers=header, params={"size": 1}, timeout=30)
    r_all.raise_for_status()
    total_all = r_all.json().get("total", 0)

    r_1y = requests.get(base_url, headers=header, params={
        "size": 1, "timings[gte]": date_gte, "timings[lte]": date_lte
    }, timeout=30)
    r_1y.raise_for_status()
    total_1y = r_1y.json().get("total", 0)

    return total_all, total_1y


if __name__ == "__main__":
    api_key = os.getenv("OPENAGENDA_API_KEY")

    now_utc = datetime.now(timezone.utc)
    date_gte = (now_utc - timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    date_lte = (now_utc + timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%S.000Z")

    agendas = rechercher_agendas(api_key)
    results = []

    for agenda in agendas:
        uid = agenda.get("uid")
        title = agenda.get("title", "Sans titre")
        total_all, total_1y = compter_evenements(api_key, uid, date_gte, date_lte)
        results.append((uid, title, total_all, total_1y))

    results.sort(key=lambda x: x[3], reverse=True)

    for uid, title, total_all, total_1y in results[:15]:
        print(f"{uid} - {title} | total_all={total_all} | total_1y={total_1y}")
