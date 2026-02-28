"""
collect_events.py — Collecte des événements culturels via l'API Open Agenda.

Récupère tous les événements de l'agenda Versailles (uid 60871835) sur une
fenêtre d'un an glissant, via pagination par curseur.
Sauvegarde le résultat dans evenements_versailles.json.
"""

import os
import json
import requests
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()


def get_fenetre_temporelle(jours=365):
    """Calcule la fenêtre temporelle pour la collecte.
    
    Args:
        jours (int): Nombre de jours passé et futur (défaut : 365).
    
    Returns:
        tuple: (date_gte, date_lte) au format ISO.
    """
    now_utc = datetime.now(timezone.utc)
    date_gte = (now_utc - timedelta(days=jours)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    date_lte = (now_utc + timedelta(days=jours)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return date_gte, date_lte


def collecter_evenements(api_key, agenda_uid, date_gte, date_lte):
    """Collecte tous les événements d'un agenda via pagination par curseur.
    
    Args:
        api_key (str): Clé API Open Agenda.
        agenda_uid (str): Identifiant de l'agenda.
        date_gte (str): Date minimum (ISO).
        date_lte (str): Date maximum (ISO).
    
    Returns:
        list: Liste de tous les événements collectés.
    """
    url = f"https://api.openagenda.com/v2/agendas/{agenda_uid}/events"
    header = {"key": api_key}
    all_events = []
    after = None

    while True:
        params = {
            "size": 100,
            "timings[gte]": date_gte,
            "timings[lte]": date_lte,
            "detailed": 1,
        }
        if after is not None:
            params["after"] = after

        response = requests.get(url, headers=header, params=params)
        response.raise_for_status()
        data = response.json()

        print(f"Collectés: {len(all_events)} events (fenêtre 1 an)")

        all_events.extend(data.get("events", []))
        after = data.get("after")

        if after is None:
            break

    return all_events


def sauvegarder(evenements, chemin):
    """Sauvegarde les événements dans un fichier JSON.
    
    Args:
        evenements (list): Liste d'événements.
        chemin (str): Chemin du fichier de sortie.
    """
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(evenements, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    api_key = os.getenv("OPENAGENDA_API_KEY")
    date_gte, date_lte = get_fenetre_temporelle(365)

    all_events = collecter_evenements(api_key, "60871835", date_gte, date_lte)
    sauvegarder(all_events, "evenements_versailles.json")

    print(f"Collecte terminée : {len(all_events)} événements sauvegardés.")
