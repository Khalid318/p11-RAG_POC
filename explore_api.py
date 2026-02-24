"""
explore_api.py — Exploration de l'API Open Agenda.

Recherche les agendas culturels actifs, compare le volume d'événements
sur une fenêtre d'un an glissant, et affiche le top 15 par nombre
d'événements. Utilisé pour choisir l'agenda le plus pertinent.
Résultat : agenda Versailles (uid 60871835) sélectionné.
"""

import os
from dotenv import load_dotenv
import requests
from datetime import datetime, timedelta, timezone

load_dotenv()
api_key = os.getenv("OPENAGENDA_API_KEY")

header = {"key": api_key}


url = "https://api.openagenda.com/v2/agendas?updatedAt[gte]=2025-01-01T00:00:00.000Z"
response = requests.get(url, headers=header, params={"search": "culture", "limit": 40})
response.raise_for_status()
data = response.json()


now_utc = datetime.now(timezone.utc)
date_gte = (now_utc - timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
date_lte = (now_utc + timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%S.000Z")

results = []

for agenda in data.get("agendas", []):
    uid = agenda.get("uid")
    title = agenda.get("title", "Sans titre")


    r_all = requests.get(
        f"https://api.openagenda.com/v2/agendas/{uid}/events",
        headers=header,
        params={"size": 1},
        timeout=30,
    )
    r_all.raise_for_status()
    total_all = r_all.json().get("total", 0)


    r_1y = requests.get(
        f"https://api.openagenda.com/v2/agendas/{uid}/events",
        headers=header,
        params={
            "size": 1,
            "timings[gte]": date_gte,
            "timings[lte]": date_lte,
        },
        timeout=30,
    )
    r_1y.raise_for_status()
    total_1y = r_1y.json().get("total", 0)

    results.append((uid, title, total_all, total_1y))

# Tri par volume d'events sur 1 an 
results.sort(key=lambda x: x[3], reverse=True)


for uid, title, total_all, total_1y in results[:15]:
    print(f"{uid} - {title} | total_all={total_all} | total_1y={total_1y}")

