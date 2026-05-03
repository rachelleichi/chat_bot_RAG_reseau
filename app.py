import os
import requests
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware  # <-- Import nécessaire
import redis
from pydantic import BaseModel
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI()

# --- FIX CORS POUR LE FRONTEND ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Autorise toutes les origines pour le développement
    allow_credentials=True,
    allow_methods=["*"],  # Autorise POST, OPTIONS, GET, etc.
    allow_headers=["*"],
)
# ---------------------------------

if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_index():
    return FileResponse('static/index.html')

# 1. Configuration Redis (Mémoire)
r = redis.Redis(host=os.getenv("REDIS_HOST", "localhost"), port=6379, db=0, decode_responses=True)

# 2. Chargement de la Base de Vecteurs (RAG)
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

class ChatRequest(BaseModel):
    user_id: str
    message: str

SYSTEM_PROMPT = """Tu es un expert en cybersécurité (CCNA, CCNP, CyBOK). 
Réponds TOUJOURS en français. 
Utilise le contexte suivant pour répondre à la question. 
Si tu ne connais pas la réponse, dis que tu ne sais pas.

Contexte:
{context}
"""

def call_ollama(model, prompt):
    # On remplace host.docker.internal par l'IP de ta passerelle Docker
    url = "http://172.19.0.1:11434/api/generate" 
    data = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    try:
        response = requests.post(url, json=data)
        return response.json().get("response", "Erreur de génération")
    except Exception as e:
        return f"Erreur de connexion à Ollama: {str(e)}"

@app.post("/chat")
async def chat(request: ChatRequest):
    # A. Récupérer l'historique Redis
    history = r.get(f"hist:{request.user_id}") or ""
    
    # B. RAG : Chercher des infos dans les documents indexés
    docs = retriever.invoke(request.message)
    context_text = "\n".join([doc.page_content for doc in docs])
    
    # C. Construction du Prompt avec contexte et historique
    full_prompt = f"{SYSTEM_PROMPT.format(context=context_text)}\n\nHistorique:\n{history}\n\nQuestion: {request.message}\nRéponse:"
    
    # D. Appel à l'IA locale (Ollama)
    answer = call_ollama("smollm2:1.7b", full_prompt)
    
    # E. Mise à jour de la mémoire (5 derniers échanges environ)
    new_history = (history + f"\nUser: {request.message}\nAI: {answer}")[-2000:]
    r.setex(f"hist:{request.user_id}", 3600, new_history)
    
    return {"response": answer, "sources": [doc.metadata.get("source") for doc in docs]}