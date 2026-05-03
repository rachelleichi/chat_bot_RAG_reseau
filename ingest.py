__import__('pysqlite3')
import sys
sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')

import os
import json
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader, UnstructuredMarkdownLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

# Configuration
SOURCE_DIR = "./Sources"
DB_DIR = "./chroma_db"

def load_documents():
    documents = []
    
    # 1. Charger les PDFs
    print("Chargement des PDFs...")
    pdf_loader = DirectoryLoader(SOURCE_DIR, glob="**/*.pdf", loader_cls=PyPDFLoader)
    documents.extend(pdf_loader.load())

    # 2. Charger les Markdowns (.md)
    print("Chargement des fichiers Markdown...")
    md_loader = DirectoryLoader(SOURCE_DIR, glob="**/*.md", loader_cls=UnstructuredMarkdownLoader)
    documents.extend(md_loader.load())

    # 3. Charger les JSONs (Exams et MITRE)
    print("Chargement des fichiers JSON...")
    for json_file in Path(SOURCE_DIR).rglob("*.json"):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                content = json.dumps(data, indent=2)
                documents.append(Document(page_content=content, metadata={"source": str(json_file)}))
        except Exception as e:
            print(f"Erreur sur {json_file}: {e}")
    
    return documents

def run_ingestion():
    docs = load_documents()
    
    # --- CHANGEMENT ICI : OPTIMISATION DU TRANSFORMING ---
    # On utilise des séparateurs logiques pour la doc technique
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000, 
        chunk_overlap=200,
        separators=["\n\n", "\n", "---", ".", " ", ""],
        add_start_index=True # Aide le RAG à se situer dans le doc
    )
    splits = text_splitter.split_documents(docs)
    
    # Création des embeddings
    print(f"Génération des vecteurs pour {len(splits)} morceaux...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Stockage dans ChromaDB
    print(f"Stockage dans {DB_DIR}...")
    vectorstore = Chroma.from_documents(
        documents=splits, 
        embedding=embeddings, 
        persist_directory=DB_DIR
    )
    print("Terminé ! Ta base de connaissance est prête.")

if __name__ == "__main__":
    run_ingestion()