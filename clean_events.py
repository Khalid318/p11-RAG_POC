"""
clean_events.py — Nettoyage et préparation des événements pour le RAG.

Lit les données brutes (evenements_versailles.json), applique des filtres
de qualité, et construit un champ 'text' combiné pour la vectorisation.
Sauvegarde dans evenements_nettoyes.json.
"""

import json
from datetime import datetime, timedelta


def charger_evenements(chemin):
    """Charge les événements bruts depuis un fichier JSON.
    
    Args:
        chemin (str): Chemin du fichier JSON brut.
    
    Returns:
        list: Liste de dictionnaires d'événements.
    """
    with open(chemin, 'r', encoding='utf-8') as f:
        return json.load(f)


def est_valide(event):
    """Vérifie qu'un événement a un titre et une description valides,
    et qu'il date de moins d'un an.
    
    Args:
        event (dict): Événement brut de l'API Open Agenda.
    
    Returns:
        bool: True si l'événement passe les 3 filtres.
    """
    nom = event.get("title", {}).get("fr", "").strip()
    description = event.get("description", {}).get("fr", "").strip()

    # Filtre 1 : titre non vide
    if not nom or nom.lower() in {"pas de nom", "sans titre"}:
        return False

    # Filtre 2 : description non vide
    if not description or description.lower() in {"pas de description", "aucune description"}:
        return False

    # Filtre 3 : événement de moins d'un an
    last_end = (event.get("lastTiming") or {}).get("end", "")
    if last_end:
        try:
            dt = datetime.fromisoformat(last_end.replace("+01:00", "").replace("+02:00", ""))
            if dt < datetime.now() - timedelta(days=365):
                return False
        except:
            pass

    return True


def construire_texte(event):
    """Construit le champ 'text' combiné pour la vectorisation.
    
    Concatène titre, description, lieu, période et mots-clés
    pour que chaque embedding capture le maximum de contexte.
    
    Args:
        event (dict): Événement brut de l'API Open Agenda.
    
    Returns:
        str: Texte combiné prêt pour l'embedding.
    """
    nom = event.get("title", {}).get("fr", "").strip()
    description = event.get("description", {}).get("fr", "").strip()
    lieu = event.get("location", {}).get("name", "Pas de lieu")
    adresse = event.get("location", {}).get("address", "Pas d'adresse")
    ville = event.get("location", {}).get("city", "Pas de ville")
    periode = event.get("dateRange", {}).get("fr", "Pas de période")
    mots_cles = event.get("keywords", {}).get("fr", None)

    text = (
        f"{nom}. "
        f"{description} "
        f"Ça se déroule à {lieu}, {adresse}, {ville}. "
        f"Période : {periode}. "
    )
    if mots_cles and mots_cles != "Pas de mots-clés":
        text += f" Mots-clés : {mots_cles}."

    return text


def extraire_champs(event):
    """Extrait les champs utiles d'un événement brut et construit
    le dictionnaire nettoyé avec le champ 'text'.
    
    Args:
        event (dict): Événement brut de l'API Open Agenda.
    
    Returns:
        dict: Événement nettoyé avec les champs extraits.
    """
    return {
        "nom": event.get("title", {}).get("fr", "").strip(),
        "description": event.get("description", {}).get("fr", "").strip(),
        "période": event.get("dateRange", {}).get("fr", "Pas de période"),
        "lieu": event.get("location", {}).get("name", "Pas de lieu"),
        "adresse": event.get("location", {}).get("address", "Pas d'adresse"),
        "ville": event.get("location", {}).get("city", "Pas de ville"),
        "mots-clés": event.get("keywords", {}).get("fr", None),
        "firstTiming.begin": (event.get("firstTiming") or {}).get("begin", "Pas de date début"),
        "lastTiming.end": (event.get("lastTiming") or {}).get("end", "Pas de date fin"),
        "text": construire_texte(event)
    }


def sauvegarder(evenements, chemin):
    """Sauvegarde les événements nettoyés dans un fichier JSON.
    
    Args:
        evenements (list): Liste d'événements nettoyés.
        chemin (str): Chemin du fichier de sortie.
    """
    with open(chemin, 'w', encoding='utf-8') as f:
        json.dump(evenements, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    evenements_bruts = charger_evenements("evenements_versailles.json")

    resultat = []
    for event in evenements_bruts:
        if est_valide(event):
            resultat.append(extraire_champs(event))

    sauvegarder(resultat, "evenements_nettoyes.json")

    print("C'est terminé ! Le fichier 'evenements_nettoyes.json' est prêt.")
    print(f"Événements conservés : {len(resultat)}")
