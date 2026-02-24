"""
test_search.py — Test de la recherche de similarité Faiss.

Charge l'index Faiss, effectue une recherche pour vérifier que
les résultats sont pertinents. 
Script de validation intermédiaire utilisé avant la mise en place du chatbot complet (rag_chain.py).
"""


import os
from dotenv import load_dotenv
from langchain_mistralai import MistralAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()
api_key = os.getenv("MISTRAL_API_KEY")


embeddings = MistralAIEmbeddings(model="mistral-embed", api_key=api_key)
vectorstore = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)


question = "un concert de jazz ?"
resultats = vectorstore.similarity_search(question, k=3)


print(f"Question : {question}\n")
for i, doc in enumerate(resultats):
    print(f"Résultat {i+1} ")
    print(doc.page_content[:200])
    print()
