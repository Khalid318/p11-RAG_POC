# Puls-Events — Système RAG pour événements culturels

## Présentation

Puls-Events est un Proof of Concept (POC) de chatbot intelligent qui recommande des événements culturels à Versailles. Le système utilise un RAG (Retrieval-Augmented Generation) pour fournir des réponses précises basées sur des données réelles issues de l'API Open Agenda.

**Exemple d'utilisation :**
```
Vous : Y a-t-il des concerts de jazz ?

Assistant : Oui, il y a plusieurs concerts de jazz à Versailles :
1. Concert Y'en A - Jazz — Samedi 29 mars 2025, 20h30, Salle Marcelle Tassencourt
2. Versailles Jazz Festival — Vendredi 13 mars, 20h30, Salle Marcelle Tassencourt
...
```

## Architecture technique

```
Question utilisateur
       │
       ▼
  Embedding Mistral (mistral-embed)
       │
       ▼
  Recherche Faiss (top 5 résultats)
       │
       ▼
  Contexte → Prompt système → Mistral (mistral-small-latest)
       │
       ▼
  Réponse en français
```

| Composant | Technologie |
|---|---|
| Source de données | API Open Agenda |
| Embeddings | Mistral (mistral-embed, 1 024 dimensions) |
| Base vectorielle | Faiss (IndexFlatL2) |
| LLM génératif | Mistral (mistral-small-latest) |
| Orchestration | LangChain |
| Langage | Python 3.13 |

## Installation

### 1. Cloner le projet

```bash
git clone <url-du-repo>
cd Projet_11
```

### 2. Créer l'environnement virtuel

```bash
python -m venv venv
source venv/bin/activate   # Linux/Mac
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer les clés API

Créer un fichier `.env` à la racine du projet :

```
MISTRAL_API_KEY=votre_clé_mistral
OPENAGENDA_API_KEY=votre_clé_openagenda
```

## Utilisation

### Pipeline complet (reconstruction de la base)

```bash
# 1. Explorer les agendas disponibles
python explore_api.py

# 2. Collecter les événements de Versailles
python collect_events.py

# 3. Nettoyer et préparer les données
python clean_events.py

# 4. Créer les embeddings et l'index Faiss
python build_index.py

# 5. Lancer les tests
python tests.py

# 6. Lancer le chatbot
python rag_chain.py
```

### Utilisation rapide (base déjà construite)

```bash
python rag_chain.py
```

## Description des fichiers

| Fichier | Rôle |
|---|---|
| `explore_api.py` | Exploration des agendas Open Agenda, classement par volume d'événements sur 1 an |
| `collect_events.py` | Pagination et collecte des événements de l'agenda Versailles (uid 60871835) |
| `clean_events.py` | Nettoyage : filtrage (titre, description, fraîcheur < 1 an), extraction des champs, construction du champ `text` pour vectorisation |
| `build_index.py` | Génération des embeddings Mistral et création de l'index Faiss |
| `test_search.py` | Test de la recherche de similarité Faiss |
| `rag_chain.py` | Chatbot RAG complet : recherche Faiss + génération Mistral |
| `tests.py` | Tests unitaires (9 tests : qualité des données, région, fraîcheur, index Faiss) |
| `evenements_versailles.json` | Données brutes de l'API Open Agenda |
| `evenements_nettoyes.json` | Données nettoyées et prêtes pour vectorisation (1 369 événements) |
| `faiss_index/` | Index Faiss sauvegardé (vecteurs des 1 369 événements) |
| `requirements.txt` | Dépendances Python |

## Données

- **Source** : API Open Agenda — Agenda de Versailles (uid 60871835)
- **Périmètre** : Événements culturels à Versailles et environs
- **Fenêtre temporelle** : 1 an glissant (passé 365 jours → futur 365 jours)
- **Volume** : 1 369 événements après nettoyage
- **Champs extraits** : nom, description, période, lieu, adresse, ville, mots-clés, dates ISO

## Tests

```bash
python tests.py
```

9 tests couvrant :
- Présence des champs obligatoires (titre, description, text)
- Région correcte (≥ 95% à Versailles)
- Fraîcheur des données (< 1 an)
- Existence de l'index Faiss
- Fonctionnement de la recherche de similarité


