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
| Chunking | LangChain (RecursiveCharacterTextSplitter, 500 car.) |
| Base vectorielle | Faiss (IndexFlatL2) |
| LLM génératif | Mistral (mistral-small-latest) |
| Orchestration | LangChain |
| Tests | pytest |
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

Copier le fichier `example.env` en `.env` et renseigner vos clés :

```bash
cp example.env .env
```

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

# 4. Créer les chunks, embeddings et l'index Faiss
python build_index.py

# 5. Lancer les tests
python -m pytest -v

# 6. Lancer le chatbot
python rag_chain.py
```

### Utilisation rapide (base déjà construite)

```bash
python rag_chain.py
```

## Structure du projet

```
Projet_11/
├── explore_api.py              # Exploration des agendas Open Agenda
├── collect_events.py           # Collecte des événements (pagination par curseur)
├── clean_events.py             # Nettoyage, filtrage et construction du champ text
├── build_index.py              # Chunking, embeddings Mistral et index Faiss
├── rag_chain.py                # Chatbot RAG complet (Faiss + Mistral)
├── test_search.py              # Test de la recherche Faiss (validation intermédiaire)
├── tests/
│   ├── test_preprocessing.py   # Tests qualité des données (pytest)
│   └── test_faiss_index.py     # Tests index Faiss et recherche (pytest)
├── evenements_versailles.json  # Données brutes API
├── evenements_nettoyes.json    # Données nettoyées (1 369 événements)
├── faiss_index/                # Index vectoriel Faiss
├── requirements.txt            # Dépendances Python
├── example.env                 # Template des variables d'environnement
├── .env                        # Clés API (non versionné)
└── .gitignore                  # Fichiers exclus de Git
├── Rapport_Technique_PulsEvents.docx   # Rapport technique
├── Jeu_Test_QR.pdf                     # Jeu de données test annoté
```

## Description des fichiers

| Fichier | Rôle |
|---|---|
| `explore_api.py` | Exploration des agendas Open Agenda, classement par volume d'événements sur 1 an |
| `collect_events.py` | Pagination par curseur et collecte des événements de l'agenda Versailles (uid 60871835) |
| `clean_events.py` | Nettoyage : filtrage (titre, description, fraîcheur < 1 an), extraction des champs, construction du champ `text` pour vectorisation |
| `build_index.py` | Chunking des textes (RecursiveCharacterTextSplitter, 500 car. + overlap 50), génération des embeddings Mistral et création de l'index Faiss |
| `rag_chain.py` | Chatbot RAG complet : recherche Faiss (top 5) + génération Mistral |
| `test_search.py` | Test intermédiaire de la recherche de similarité Faiss |
| `tests/test_preprocessing.py` | 5 tests pytest : présence titre, description, champ text, région, fraîcheur |
| `tests/test_faiss_index.py` | 3 tests pytest : existence dossier, fichier index, recherche vectorielle |

## Données

- **Source** : API Open Agenda — Agenda de Versailles (uid 60871835)
- **Périmètre** : Événements culturels à Versailles et environs
- **Fenêtre temporelle** : 1 an glissant (passé 365 jours → futur 365 jours)
- **Volume** : 1 369 événements après nettoyage
- **Champs extraits** : nom, description, période, lieu, adresse, ville, mots-clés, dates ISO

## Tests

```bash
python -m pytest -v
```

8 tests couvrant :
- Présence des champs obligatoires (titre, description, text)
- Cohérence géographique (≥ 95% à Versailles)
- Fraîcheur des données (< 1 an)
- Existence de l'index Faiss
- Fonctionnement de la recherche de similarité

## Résultats

Le système a été évalué sur 12 questions couvrant différents types de requêtes (thème, lieu, public, critère croisé, hors périmètre). 10 requêtes retournent des événements pertinents, 1 refus correct (hors périmètre), 0 hallucination. Voir le jeu de données test annoté pour le détail.

**Points forts** : recherche sémantique efficace, réponses structurées avec dates et lieux, bonne couverture thématique.

**Limitations identifiées** : pas de filtrage temporel (le RAG ne sait pas quel jour on est), dépendance aux descriptions pour les critères implicites (gratuit/payant).
