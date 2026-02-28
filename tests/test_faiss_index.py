"""
test_faiss_index.py — Tests sur l'index Faiss et la recherche vectorielle.

Vérifie que l'index existe, se charge correctement,
et que la recherche de similarité retourne des résultats.
"""

import os
import pytest
from dotenv import load_dotenv

load_dotenv()


def test_dossier_faiss_existe():
    """Vérifie que le dossier faiss_index/ existe."""
    assert os.path.exists("faiss_index"), "Le dossier faiss_index/ n'existe pas"


def test_fichier_index_existe():
    """Vérifie que le fichier index.faiss existe."""
    assert os.path.exists("faiss_index/index.faiss"), "Le fichier index.faiss n'existe pas"


def test_recherche_faiss():
    """Vérifie que Faiss charge l'index et retourne des résultats pertinents."""
    from langchain_mistralai import MistralAIEmbeddings
    from langchain_community.vectorstores import FAISS

    api_key = os.getenv("MISTRAL_API_KEY")
    embeddings = MistralAIEmbeddings(model="mistral-embed", api_key=api_key)
    vectorstore = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)

    resultats = vectorstore.similarity_search("concert", k=3)
    assert len(resultats) > 0, "Faiss ne renvoie aucun résultat"
    assert len(resultats[0].page_content) > 0, "Les résultats sont vides"
