import json


with open('evenements_ficep.json', 'r', encoding='utf-8') as fichier:
    evenements = json.load(fichier)


resultat = []


for event in evenements:
    

    # L'astuce ".get('clé', {})" évite que le script plante s'il manque une info.
    evenement_propre = {
        "nom": event.get("title", {}).get("fr", "Pas de nom"),
        "description": event.get("description", {}).get("fr", "Pas de description"),
        "période": event.get("dateRange", {}).get("fr", "Pas de période"),
        "lieu": event.get("location", {}).get("name", "Pas de lieu"),
        "adresse": event.get("location", {}).get("address", "Pas d'adresse"),
        "ville": event.get("location", {}).get("city", "Pas de ville"),
        "mots-clés": event.get("keywords", {}).get("fr", "Pas de mots-clés")
    }
    

    resultat.append(evenement_propre)


with open('evenements_nettoyes.json', 'w', encoding='utf-8') as fichier_sortie:
    json.dump(resultat, fichier_sortie, indent=2, ensure_ascii=False)

print("C'est terminé ! Le fichier 'evenements_nettoyes.json' est prêt.")
