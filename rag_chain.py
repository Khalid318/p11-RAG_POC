"""
rag_chain.py — Chatbot RAG Puls-Events.

Charge l'index Faiss et le LLM Mistral, puis lance une boucle de chat
interactive. Pour chaque question :
1. Recherche les 5 événements les plus proches dans Faiss
2. Construit un prompt avec le contexte retrouvé
3. Envoie à Mistral pour générer une réponse en français
"""


import os
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI, MistralAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()
api_key = os.getenv("MISTRAL_API_KEY")

# 1 Charger l'index Faiss
embeddings = MistralAIEmbeddings(model="mistral-embed", api_key=api_key)
vectorstore = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)

# 2 Créer le LLM Mistral
llm = ChatMistralAI(model="mistral-small-latest", api_key=api_key)

# 3 Boucle de chat
print("Chatbot Puls-Events")
print("Posez vos questions sur les événements à Versailles (tapez 'quit' pour quitter)\n")

while True:
    question = input("Vous : ")
    if question.lower() in ["quit", "exit", "q"]:
        print("Au revoir !")
        break

    # Recherche top 5 événements les plus proches
    docs = vectorstore.similarity_search(question, k=5)
    contexte = "\n\n".join([doc.page_content for doc in docs])

    # Construire le prompt avec le contexte
    messages = [
        ("system", "Tu es un assistant culturel pour la ville de Versailles. "
                   "Réponds aux questions uniquement à partir du contexte fourni. "
                   "Si tu ne trouves pas l'information, dis-le. Réponds en français.\n\n"
                   f"Contexte :\n{contexte}"),
        ("human", question)
    ]

    reponse = llm.invoke(messages)
    print(f"\nAssistant : {reponse.content}\n")
