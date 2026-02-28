"""
build_index.py — Création des embeddings et de l'index Faiss.

Charge les événements nettoyés, découpe les textes en chunks,
transforme chaque chunk en vecteur via Mistral (1 024 dimensions),
et stocke le tout dans un index Faiss (IndexFlatL2).
"""

import json
import os
from dotenv import load_dotenv
from langchain_mistralai import MistralAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()


def charger_textes(chemin):
    """Charge les événements nettoyés et extrait les champs text.
    
    Args:
        chemin (str): Chemin du fichier JSON nettoyé.
    
    Returns:
        list: Liste des textes à vectoriser.
    """
    with open(chemin, 'r', encoding='utf-8') as f:
        evenements = json.load(f)
    print(f"Événements chargés : {len(evenements)}")
    return [e["text"] for e in evenements]


def chunker_textes(textes, chunk_size=500, chunk_overlap=50):
    """Découpe les textes en chunks avec RecursiveCharacterTextSplitter.
    
    Args:
        textes (list): Liste de textes bruts.
        chunk_size (int): Taille max d'un chunk en caractères.
        chunk_overlap (int): Chevauchement entre chunks.
    
    Returns:
        list: Liste de chunks prêts pour l'embedding.
    """
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    chunks = []
    for texte in textes:
        splits = text_splitter.split_text(texte)
        chunks.extend(splits)

    print(f"Chunks créés : {len(chunks)}")
    return chunks


def creer_index(chunks, api_key):
    """Crée les embeddings et l'index Faiss à partir des chunks.
    
    Args:
        chunks (list): Liste de textes chunkés.
        api_key (str): Clé API Mistral.
    
    Returns:
        FAISS: Index Faiss contenant les vecteurs.
    """
    embeddings = MistralAIEmbeddings(model="mistral-embed", api_key=api_key)
    return FAISS.from_texts(chunks, embeddings)


def sauvegarder_index(vectorstore, chemin):
    """Sauvegarde l'index Faiss sur disque.
    
    Args:
        vectorstore (FAISS): Index Faiss.
        chemin (str): Dossier de sauvegarde.
    """
    vectorstore.save_local(chemin)
    print("Index Faiss créé et sauvegardé !")


if __name__ == "__main__":
    api_key = os.getenv("MISTRAL_API_KEY")

    textes = charger_textes("evenements_nettoyes.json")
    chunks = chunker_textes(textes, chunk_size=500, chunk_overlap=50)
    vectorstore = creer_index(chunks, api_key)
    sauvegarder_index(vectorstore, "faiss_index")
