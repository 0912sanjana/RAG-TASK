# 🛡️ Secure Document Query System (Enterprise RAG Pipeline)

An enterprise-grade, secure multi-tenant web application for document upload, processing, and intelligent querying using **Retrieval-Augmented Generation (RAG)**. This system guarantees strict data isolation, intercepts and masks Personally Identifiable Information (PII) before vector embedding, and relies completely on local LLM inferencing for maximum privacy.

---

## ✨ Key Capabilities & Security Features

- 🔐 **Strict Tenant Isolation**: Vector search is strictly filtered by the authenticated user's `tenant_id` at the database level. Cross-tenant data leakage is structurally impossible.
- 🎭 **Automated PII Masking**: Sensitive information (Emails, Passwords, Phone Numbers, Credit Cards) is automatically detected and masked with `[REDACTED]` tags *before* embeddings are generated. Raw PII never touches the AI models.
- 🧠 **100% Local AI Execution**: Uses local embeddings (`sentence-transformers`) and a local Large Language Model (`Ollama`) to ensure sensitive corporate data never leaves the premises or touches cloud APIs.
- 🛡️ **Prompt Injection Protection**: The system prompt rigidly instructs the LLM to treat retrieved documents as untrusted reference data, heavily resisting malicious instruction overrides.
- 📝 **Comprehensive Audit Logging**: Every action (logins, uploads, queries, denied accesses) is transparently logged in a relational database mapped to the user's `tenant_id`.
- 🗂️ **Chat Sessions**: ChatGPT-style persistent chat sessions with a historical sidebar, allowing users to track multiple distinct conversations contextually.

---

## 🛠️ Technology Stack

| Component | Technology |
| :--- | :--- |
| **Frontend** | React, TypeScript, Vite, TailwindCSS (Professional Dark Green/Grey Theme) |
| **Backend** | Python, FastAPI, SQLModel (SQLAlchemy) |
| **Database** | SQLite / PostgreSQL (Relational metadata, users, audit logs) |
| **Vector Store** | ChromaDB (Document chunk embeddings with metadata mapping) |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` |
| **Local LLM** | Ollama (`llama3.2:1b`) |

---

## 🚀 How to Run Everything (Step-by-Step)

Follow these exact steps to run the full application suite locally on your machine.

### 1. Prerequisites
- **Python 3.10+**
- **Node.js 18+**
- **Ollama** installed on your system (Download from [ollama.com](https://ollama.com/))

### 2. Start the Local LLM (Ollama)
Before running the backend, make sure your local AI model is running. Open a terminal and run:
```bash
ollama run llama3.2:1b
```
*(Keep this terminal window open in the background so the model remains active).*

### 3. Start the Backend API
Open a new terminal window, navigate to the `backend` folder, and run:
```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate      # For Windows
# source venv/bin/activate  # For Mac/Linux

pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```
*The backend API is now running at `http://localhost:8000`.*

### 4. Start the Frontend UI
Open a third terminal window, navigate to the `frontend` folder, and run:
```powershell
cd frontend
npm install
npm run dev
```
*The frontend web application is now running. Open your browser and navigate to the URL provided (usually `http://localhost:5173`).*

---

## 🧪 Validating the Architecture (Automated Tests)

This repository includes a robust suite of integration tests designed to verify all security and functional requirements from the case study assignment. 

To execute the test suite:
```powershell
cd backend
.\venv\Scripts\activate
pytest tests/ -v
```

### ✅ Test Coverage Guarantees:
- **Authentication**: JWT tokens correctly generated and validated; token expiration strictly enforced.
- **PII Masking**: Regex engine successfully masks Emails, Phones, Passwords, Credit Cards, PAN, and Aadhar before vector embedding.
- **Tenant Isolation**: Direct object reference for `GET` and `DELETE` endpoints correctly returns `403 Forbidden` if `tenant_id` mismatches. Vector retrieval filters strictly block cross-tenant extraction.
- **Prompt Injection**: System prompt enforces untrusted data restrictions on retrieved context, dropping rogue instructions embedded inside uploaded PDFs.
- **RAG Grounding**: The LLM successfully retrieves context chunks and formulates answers, refusing to answer questions using external knowledge not present in the authorized vector chunks.
