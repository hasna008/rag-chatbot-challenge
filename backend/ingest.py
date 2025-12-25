import os
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from config import Config

def ingest_documents():
    print(" Démarrage de l'ingestion...")
    
    # Charger le PDF
    pdf_path = "data/Schatzinsel_E.pdf"
    if not os.path.exists(pdf_path):
        print(f" Fichier PDF non trouvé: {pdf_path}")
        print(" ===Assurez-vous que votre PDF est dans le dossier 'data/'===")
        return
    
    print(f" Chargement du PDF: {pdf_path}")
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    print(f" {len(documents)} pages chargées")
    
    # Découper en chunks
    print(" Découpage en chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=Config.CHUNK_SIZE,
        chunk_overlap=Config.CHUNK_OVERLAP,
        length_function=len
    )
    chunks = text_splitter.split_documents(documents)
    print(f" {len(chunks)} chunks créés")
    
    # Créer les embeddings avec Ollama
    print(f" Création des embeddings avec {Config.EMBEDDING_MODEL}...")
    print(f" Connexion à Ollama: {Config.OLLAMA_HOST}")
    
    try:
        embeddings = OllamaEmbeddings(
            model=Config.EMBEDDING_MODEL,
            base_url=Config.OLLAMA_HOST
        )
        
        # Tester la connexion
        test_embed = embeddings.embed_query("test")
        print(f" Connexion à Ollama réussie (dimension: {len(test_embed)})")
        
    except Exception as e:
        print(f" Erreur de connexion à Ollama: {e}")
        print(" Assurez-vous que Ollama est démarré sur votre machine")
        print(f" Vérifiez que le modèle '{Config.EMBEDDING_MODEL}' est installé")
        print(f"   Commande: ollama pull {Config.EMBEDDING_MODEL}")
        return
    
    # Stocker dans ChromaDB
    print("💾 Stockage dans ChromaDB...")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=Config.CHROMA_PATH
    )
    
    print(f" Ingestion terminée!")
    print(f" {len(chunks)} chunks stockés dans ChromaDB")
    print(f" Base de données: {Config.CHROMA_PATH}")

if __name__ == "__main__":
    ingest_documents()