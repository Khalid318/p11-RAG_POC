
import os
from dotenv import load_dotenv
import requests
import json

load_dotenv()

api_key = os.getenv('OPENAGENDA_API_KEY')

url = "https://api.openagenda.com/v2/agendas/61665301/events"


header = {"key": api_key}

response = requests.get(url, headers=header, params={"size": 3})


if response.status_code == 200:
    data = response.json()
    print(json.dumps(data, indent=2, ensure_ascii=False))

else:
    print(f"Erreur : {response.status_code} - {response.text}")


