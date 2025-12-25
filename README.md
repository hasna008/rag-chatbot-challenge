# RAG Chatbot 

Système de Q&A basé sur RAG  pour répondre aux questions sur un document PDF.

**Lancer l'application**

# Builder les containers
./docker.sh build

# Ingérer le document
./docker.sh ingest

# Démarrer les services
./docker.sh up

## Accéder à l'application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000


## Architecture

-Backend: FastAPI + LangChain + ChromaDB
-Frontend: Next.js 14 + React 18
-Vector Store: ChromaDB
-LLM: llama2:7b
-Embeddings: xbai-embed-large:latest


##Auteur
JHABLI HASNA