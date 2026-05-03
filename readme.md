
# Projet Chatbot Cyber : Assistant RAG Souverain (IUT)

## Presentation
Ce projet est une solution de **RAG (Retrieval-Augmented Generation)** 100% locale conçue pour assister les étudiants en réseaux et télécommunications dans leurs révisions. Il permet d'interroger intelligemment des ressources techniques (cours CCNA/CCNP, documentations MITRE, fichiers de logs) de manière sécurisée et privée sans qu'aucune donnée ne transite par Internet.

### Points forts
- **Confidentialite** : Flux de données local (Air-gapped possible), répondant aux enjeux de souveraineté numérique.
- **Precision Technique** : Utilisation de séparateurs spécifiques (RecursiveCharacterTextSplitter) pour préserver l'intégrité des configurations Cisco et des structures JSON lors du découpage des textes.
- **Accessibilite** : Optimisé pour fonctionner sur des processeurs (CPU) standards, typiques des ordinateurs portables étudiants.

---

## Architecture et Choix Techniques

Le projet repose sur une architecture modulaire où chaque technologie a été choisie pour sa pertinence en ingénierie logicielle :

| Composant | Technologie | Justification |
| --- | --- | --- |
| **Moteur LLM** | **Ollama (SmolLM2 1.7B)** | Choix d'un modèle SLM (Small Language Model) léger. Sa petite taille permet une inférence rapide sur CPU tout en restant performant sur des tâches de synthèse technique. |
| **Base Vectorielle** | **ChromaDB** | Base de données spécialisée dans le stockage de vecteurs. Elle permet de transformer des documents en coordonnées mathématiques pour effectuer des recherches par similarité sémantique. |
| **Backend API** | **FastAPI** | Framework Python moderne et asynchrone. Il garantit une latence minimale et génère automatiquement une documentation interactive (Swagger). |
| **Memoire Vive** | **Redis** | Base de données NoSQL en mémoire utilisée pour stocker l'historique des échanges. Cela permet au chatbot de garder le contexte d'une discussion. |
| **Conteneurisation** | **Docker Compose** | Garantit la portabilité du projet. L'infrastructure se lance de la même manière sur n'importe quel système Linux ou Windows (WSL2). |

---

## Guide d Installation

### 1. Pre-requis
- Systeme : Linux (Ubuntu recommandé) ou Windows avec WSL2.
- Outils : Docker et Docker Compose installés.
- Python 3.10+ pour la phase d'ingestion des documents.

### 2. Installation et Lancement de Ollama
Ollama sert de moteur d'intelligence artificielle sur votre machine hôte.

1. **Installer Ollama** :
   Rendez-vous sur ollama.com ou utilisez la commande suivante sur Linux :
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ```
2. **Telecharger le modele specifique** :
   Nous utilisons `smollm2:1.7b` pour son excellent rapport performance/légèreté :
   ```bash
   ollama pull smollm2:1.7b
   ```

### 3. Configuration de l acces reseau (Passerelle Docker)
Par défaut, Ollama n'écoute que sur l'interface locale. Pour que le container Docker puisse l'interroger, il faut ouvrir l'accès :

1. **Modifier le service** :
   ```bash
   sudo systemctl edit ollama.service
   ```
2. **Ajouter la configuration suivante** :
   ```ini
   [Service]
   Environment="OLLAMA_HOST=0.0.0.0"
   ```
3. **Appliquer les changements** :
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl restart ollama
   ```

### 4. Preparation de la base de connaissances
1. Placez vos documents (PDF, JSON, Markdown) dans le dossier nommé `Sources/`.
2. Installez les bibliothèques Python nécessaires :
   ```bash
   pip install -r requirements.txt
   ```
3. **Lancer l ingestion** :
   Cette étape découpe vos fichiers et les transforme en vecteurs dans le dossier `chroma_db/` :
   ```bash
   python3 ingest.py
   ```

### 5. Lancement de l interface et du Backend
Vérifiez dans le fichier `app.py` que l'adresse IP de `call_ollama` correspond à votre passerelle Docker (généralement `172.19.0.1`). Ensuite, lancez l'infrastructure :
```bash
docker-compose up --build
```

### 6. Utilisation
L'interface est accessible sur votre navigateur à l'adresse : **http://localhost:8000**

---

## Fonctionnement du Pipeline RAG
1. **Requete** : L'utilisateur pose une question via l'interface React.
2. **Retriever** : Le système cherche dans ChromaDB les morceaux de documents les plus proches de la question.
3. **Augmentation** : Ces extraits sont ajoutés à un "Prompt système" avec l'historique récupéré depuis Redis.
4. **Generation** : Ollama génère une réponse basée uniquement sur les documents fournis, évitant ainsi les hallucinations de l'IA.

---

## Auteur
Projet réalisé dans le cadre du cursus IUT - Spécialisation Cybersécurité et Réseaux.
```