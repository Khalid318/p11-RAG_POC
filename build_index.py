"""
build_index.py — Création des embeddings et de l'index Faiss.

Charge les événements nettoyés, transforme chaque champ 'text' en vecteur via l'API Mistral (mistral-embed), 
et stocke le toutdans un index Faiss (IndexFlatL2). L'index est sauvegardé dans faiss_index/.
"""


import json
import os
from dotenv import load_dotenv
from langchain_mistralai import MistralAIEmbeddings
from langchain_community.vectorstores import FAISS


load_dotenv()
api_key = os.getenv("MISTRAL_API_KEY")  

with open('evenements_nettoyes.json', 'r', encoding='utf-8') as f:  
    evenements = json.load(f)

print(f"Événements chargés : {len(evenements)}")

textes = [e["text"] for e in evenements]  

embeddings = MistralAIEmbeddings(
    model="mistral-embed",
    api_key=api_key
)

vectorstore = FAISS.from_texts(textes, embeddings)

vectorstore.save_local("faiss_index")

print("Index Faiss créé et sauvegardé !")
