import os
from dotenv import load_dotenv
import requests
load_dotenv()
api_key = os.getenv('OPENAGENDA_API_KEY')
url = "https://api.openagenda.com/v2/agendas?&updatedAt[gte]=2025-01-01T13:49:58.000Z"
header = {"key": api_key}
response = requests.get(url, headers=header, params={"search": "paris", "limit": 40})

if response.status_code == 200:
    data = response.json()
    print(data)
    for agenda in data["agendas"]:
    # Appel rapide pour voir le total d'événements
        r = requests.get(f"https://api.openagenda.com/v2/agendas/{agenda['uid']}/events",
                     headers=header, params={"size": 1})
        total = r.json().get("total", 0)
        print(f"{agenda['uid']} - {agenda['title']} - {total} événements")
else:
    print(f"Erreur : {response.status_code} - {response.text}")
