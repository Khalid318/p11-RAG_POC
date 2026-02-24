"""
clean_events.py — Nettoyage et préparation des événements pour le RAG.

Lit les données brutes (evenements_versailles.json), applique 3 filtres :
1. Exclut les événements sans titre
2. Exclut les événements sans description
3. Exclut les événements de plus d'un an

Construit un champ 'text' combinant titre, description, lieu et période
pour la vectorisation. Sauvegarde dans evenements_nettoyes.json.
"""

import json
from datetime import datetime, timedelta


with open('evenements_versailles.json', 'r', encoding='utf-8') as fichier:
    evenements = json.load(fichier)

resultat = []


for event in evenements:
    # Extraction des champs principaux (FR)
    nom = event.get("title", {}).get("fr", "").strip()
    description = event.get("description", {}).get("fr", "").strip()

    # Filtre 1 : titre
    if not nom or nom.lower() in {"pas de nom", "sans titre"}:
        continue

    # Filtre 2 : description 
    if (not description) or (description.lower() in {"pas de description", "aucune description"}):
        continue
        
    # Filtre 3 : exclure si événement de plus d'un an
    last_end = (event.get("lastTiming") or {}).get("end", "")
    if last_end:
        try:
            dt = datetime.fromisoformat(last_end.replace("+01:00", "").replace("+02:00", ""))
            if dt < datetime.now() - timedelta(days=365):
                continue
        except:
            pass

    # Extraction ISO
    first_timing_begin = (event.get("firstTiming") or {}).get("begin", "Pas de date début")
    last_timing_end = (event.get("lastTiming") or {}).get("end", "Pas de date fin")


    lieu = event.get("location", {}).get("name", "Pas de lieu")
    adresse = event.get("location", {}).get("address", "Pas d'adresse")
    ville = event.get("location", {}).get("city", "Pas de ville")
    periode = event.get("dateRange", {}).get("fr", "Pas de période")


    # Champ text 
    mots_cles = event.get("keywords", {}).get("fr", None)
    has_keywords = bool(mots_cles) and mots_cles != "Pas de mots-clés"
    
    text = (
        f"{nom}. "
        f"{description} "
        f"Ça se déroule à {lieu}, {adresse}, {ville}. "
        f"Période : {periode}. "
    )
    if has_keywords:
        text += f" Mots-clés : {mots_cles}."

    evenement_propre = {
        "nom": nom,
        "description": description,
        "période": periode,
        "lieu": lieu,
        "adresse": adresse,
        "ville": ville,
        "mots-clés": mots_cles,
        "firstTiming.begin": first_timing_begin,
        "lastTiming.end": last_timing_end,
        "text": text
    }

    resultat.append(evenement_propre)

with open('evenements_nettoyes.json', 'w', encoding='utf-8') as fichier_sortie:
    json.dump(resultat, fichier_sortie, indent=2, ensure_ascii=False)

print("C'est terminé ! Le fichier 'evenements_nettoyes.json' est prêt.")
print(f"Événements conservés : {len(resultat)}")


