"""
collect_events.py — Collecte des événements culturels via l'API Open Agenda.

Récupère tous les événements de l'agenda Versailles (uid 60871835) sur une
fenêtre d'un an glissant, via pagination par curseur.
Sauvegarde le résultat dans evenements_versailles.json.
"""


import os
from dotenv import load_dotenv
import requests
import json
from datetime import datetime, timedelta, timezone


load_dotenv()

api_key = os.getenv('OPENAGENDA_API_KEY')

url = "https://api.openagenda.com/v2/agendas/60871835/events"

header = {"key": api_key}


# Fenêtre 1 an glissant (passé 365j -> futur 365j)
now_utc = datetime.now(timezone.utc)
date_gte = (now_utc - timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
date_lte = (now_utc + timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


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
    
    if after is None :
        break


with open("evenements_versailles.json", "w", encoding="utf-8") as f:
    json.dump(all_events, f, ensure_ascii=False, indent=2)
