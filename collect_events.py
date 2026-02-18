
import os
from dotenv import load_dotenv
import requests
import json

load_dotenv()

api_key = os.getenv('OPENAGENDA_API_KEY')

url = "https://api.openagenda.com/v2/agendas/61665301/events"

header = {"key": api_key}

all_events = []
after = None

while True:
    params = {"size": 100}
    if after is not None:
        params["after"] = after

    response = requests.get(url, headers=header, params=params)
    data = response.json()



    all_events.extend(data["events"])
    after = data.get("after")
    if after is None :
        break
    print(len(all_events))

with open("evenements_ficep.json", "w", encoding="utf-8") as f:
    json.dump(all_events, f, ensure_ascii=False, indent=2)
