import os
from dotenv import load_dotenv
import requests

load_dotenv()

api_key = os.getenv('OPENAGENDA_API_KEY')

url = "https://api.openagenda.com/v2/agendas"

header = {"key": api_key}

response = requests.get(url, headers=header)

if response.status_code == 200:
    data = response.json()
    print(data)
else:
    print(f"Erreur : {response.status_code} - {response.text}")

