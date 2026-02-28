"""
rag_chain.py — Chatbot RAG Puls-Events.

Charge l'index Faiss et le LLM Mistral, puis lance une boucle de chat
interactive. Pour chaque question, recherche les événements les plus
proches et génère une réponse contextualisée en français.
"""

import os
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI, MistralAIEmbeddings
from langchain_community.vectorstores import FAISS

load_dotenv()


def charger_index(api_key):
    """Charge l'index Faiss depuis le disque.
    
    Args:
        api_key (str): Clé API Mistral pour le modèle d'embeddings.
    
    Returns:
        FAISS: Index vectoriel chargé.
    """
    embeddings = MistralAIEmbeddings(model="mistral-embed", api_key=api_key)
    return FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)


def rechercher(vectorstore, question, k=5):
    """Recherche les k événements les plus proches dans Faiss.
    
    Args:
        vectorstore (FAISS): Index vectoriel.
        question (str): Question de l'utilisateur.
        k (int): Nombre de résultats à retourner.
    
    Returns:
        str: Contexte concaténé des événements retrouvés.
    """
    docs = vectorstore.similarity_search(question, k=k)
    return "\n\n".join([doc.page_content for doc in docs])


def generer_reponse(llm, question, contexte):
    """Génère une réponse via Mistral à partir du contexte.
    
    Args:
        llm (ChatMistralAI): Modèle de génération Mistral.
        question (str): Question de l'utilisateur.
        contexte (str): Textes des événements retrouvés.
    
    Returns:
        str: Réponse générée en français.
    """
    messages = [
        ("system", "Tu es un assistant culturel pour la ville de Versailles. "
                   "Réponds aux questions uniquement à partir du contexte fourni. "
                   "Si tu ne trouves pas l'information, dis-le. Réponds en français.\n\n"
                   f"Contexte :\n{contexte}"),
        ("human", question)
    ]
    reponse = llm.invoke(messages)
    return reponse.content


if __name__ == "__main__":
    api_key = os.getenv("MISTRAL_API_KEY")

    vectorstore = charger_index(api_key)
    llm = ChatMistralAI(model="mistral-small-latest", api_key=api_key)

    print("Chatbot Puls-Events")
    print("Posez vos questions sur les événements à Versailles (tapez 'quit' pour quitter)\n")

    while True:
        question = input("Vous : ")
        if question.lower() in ["quit", "exit", "q"]:
            print("Au revoir !")
            break

        contexte = rechercher(vectorstore, question)
        reponse = generer_reponse(llm, question, contexte)
        print(f"\nAssistant : {reponse}\n")
