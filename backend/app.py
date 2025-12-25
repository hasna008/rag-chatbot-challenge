from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.llms import Ollama
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from config import Config
import os

app = FastAPI(title="RAG Chatbot API", version="1.0.0")

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Question(BaseModel):
    question: str

class Answer(BaseModel):
    answer: str
    sources: list[str]

# Variables globales
qa_chain = None

# Template de prompt personnalisé
PROMPT_TEMPLATE = """Utilise le contexte suivant pour répondre à la question. 
Si tu ne connais pas la réponse, dis simplement que tu ne sais pas, n'invente pas de réponse.

Contexte: {context}

Question: {question}

Réponse détaillée:"""

@app.on_event("startup")
async def startup_event():
    global qa_chain
    
    print(" Démarrage de l'application RAG ...")
    
    if not os.path.exists(Config.CHROMA_PATH):
        print(" ChromaDB n'existe pas. Veuillez d'abord exécuter l'ingestion.")
        print("   Commande: ./docker.sh ingest")
        return
    
    try:
        print(f" Connexion à Ollama: {Config.OLLAMA_HOST}")
        
        # Initialiser les embeddings
        embeddings = OllamaEmbeddings(
            model=Config.EMBEDDING_MODEL,
            base_url=Config.OLLAMA_HOST
        )
        
        # Charger le vectorstore
        print(" Chargement de ChromaDB...")
        vectorstore = Chroma(
            persist_directory=Config.CHROMA_PATH,
            embedding_function=embeddings
        )
        
        # Initialiser le LLM
        print(f" Initialisation du modèle: {Config.OLLAMA_MODEL}")
        llm = Ollama(
            model=Config.OLLAMA_MODEL,
            base_url=Config.OLLAMA_HOST,
            temperature=0
        )
        
        # Créer le prompt
        prompt = PromptTemplate(
            template=PROMPT_TEMPLATE,
            input_variables=["context", "question"]
        )
        
        # Créer la chaîne RAG
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=vectorstore.as_retriever(
                search_type="similarity",
                search_kwargs={"k": 3}
            ),
            return_source_documents=True,
            chain_type_kwargs={"prompt": prompt}
        )
        
        print(" Modèle RAG chargé avec succès!")
        
    except Exception as e:
        print(f" Erreur lors de l'initialisation: {e}")
        print(" Assurez-vous que Ollama est démarré")
        print(f" Vérifiez que les modèles sont installés:")
        print(f"   - ollama pull {Config.OLLAMA_MODEL}")
        print(f"   - ollama pull {Config.EMBEDDING_MODEL}")

@app.get("/")
def root():
    return {
        "status": "running",
        "message": "RAG Chatbot API",
        "config": {
            "ollama_host": Config.OLLAMA_HOST,
            "llm_model": Config.OLLAMA_MODEL,
            "embedding_model": Config.EMBEDDING_MODEL
        },
        "endpoints": {
            "POST /ask": "Poser une question",
            "GET /health": "Vérifier le statut"
        }
    }

@app.get("/health")
def health():
    status = {
        "status": "healthy",
        "chroma_db_exists": os.path.exists(Config.CHROMA_PATH),
        "qa_chain_loaded": qa_chain is not None
    }
    return status

@app.post("/ask", response_model=Answer)
async def ask_question(question: Question):
    if qa_chain is None:
        raise HTTPException(
            status_code=503, 
            detail="Le modèle RAG n'est pas initialisé. Vérifiez les logs du backend."
        )
    
    try:
        if not question.question.strip():
            raise HTTPException(status_code=400, detail="Question vide")
        
        print(f"📝 Question reçue: {question.question}")
        
        # Invoquer la chaîne RAG
        result = qa_chain.invoke({"query": question.question})
        
        # Extraire les sources uniques
        sources = list(set([
            os.path.basename(doc.metadata.get("source", "unknown"))
            for doc in result["source_documents"]
        ]))
        
        print(f" Réponse générée avec {len(sources)} source(s)")
        
        return Answer(
            answer=result["result"],
            sources=sources
        )
    
    except Exception as e:
        print(f" Erreur: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)