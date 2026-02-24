"""
tests.py — Tests unitaires du pipeline RAG Puls-Events.

9 tests vérifiant :
- Présence des champs obligatoires (titre, description, text)
- Cohérence géographique (≥ 95% des événements à Versailles)
- Fraîcheur des données (aucun événement de plus d'un an)
- Existence de l'index Faiss
- Fonctionnement de la recherche Faiss
"""

import json
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()


with open("evenements_nettoyes.json", "r", encoding="utf-8") as f:
    evenements = json.load(f)

total = len(evenements)
passed = 0
failed = 0

def test(nom, condition):
    global passed, failed
    if condition:
        print(f"{nom}")
        passed += 1
    else:
        print(f"{nom}")
        failed += 1

print(f"\nTests sur {total} événements\n")


# TEST 1 : Tous les événements ont un titre non vide

print("-Test 1 : Titres")
sans_titre = [e for e in evenements if not e.get('nom')]  
test("Tous les événements ont un titre", len(sans_titre) == 0)


# TEST 2 : Tous les événements ont une description non vide

print("-Test 2 : Descriptions")
sans_desc = [e for e in evenements if not e.get('description')]  
test("Tous les événements ont une description", len(sans_desc) == 0)


# TEST 3 : Tous les événements ont un champ text

print("-Test 3 : Champ text")
sans_text = [e for e in evenements if not e.get("text")]
test("Tous les événements ont un champ text", len(sans_text) == 0)


# TEST 4 : Région correcte (Versailles)

print("-Test 4 : Région")
hors_versailles = [e for e in evenements if 'versailles' not in e.get("ville", "").lower()] 
pct_versailles = (total - len(hors_versailles)) / total * 100
test(f"Au moins 95% des événements sont à Versailles ({total - len(hors_versailles)}/{total} = {pct_versailles:.1f}%)", 
     pct_versailles >= 95)


# TEST 5 : Événements de moins d'un an

print("-Test 5 : Fraîcheur des données")
maintenant = datetime.now()
il_y_a_un_an = maintenant - timedelta(days=365)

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

test(f"Événements de moins d'un an (trop vieux : {trop_vieux})", trop_vieux == 0)


# TEST 6 : L'index Faiss existe

print("-Test 6 : Index Faiss")
test("Le dossier faiss_index/ existe", os.path.exists("faiss_index"))
test("Le fichier index.faiss existe", os.path.exists("faiss_index/index.faiss"))


# TEST 7 : Recherche Faiss fonctionne

print("-Test 7 : Recherche Faiss")
try:
    from langchain_mistralai import MistralAIEmbeddings
    from langchain_community.vectorstores import FAISS
    
    embeddings = MistralAIEmbeddings(model="mistral-embed", api_key=os.getenv("MISTRAL_API_KEY"))
    vectorstore = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)
    
    resultats = vectorstore.similarity_search("concert", k=3)
    test("Faiss renvoie des résultats", len(resultats) > 0)
    test("Les résultats contiennent du texte", len(resultats[0].page_content) > 0)
except Exception as e:
    test(f"Faiss fonctionne (erreur: {e})", False)


# RÉSUMÉ

print('-----')
print(f"Réussis : {passed}")
print(f"Échoués : {failed}")
print(f"Total : {passed + failed}")

