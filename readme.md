# 📄 PDF Chat - RAG Based AI Chatbot

An intelligent **PDF Chat Application** built using **FastAPI, JWT Authentication, Retrieval-Augmented Generation (RAG), and LLMs**.  
Users can securely login, upload PDF documents, and ask questions directly from the uploaded PDF using AI-powered context-aware responses.

This project is designed for students, professionals, researchers, and businesses who want to interact with PDF documents intelligently.

---

## 🚀 Features

- 🔐 User Login & Registration with JWT Authentication
- 📄 Upload PDF Documents
- 💬 Ask Questions from Uploaded PDF
- 🤖 AI-Powered Answers using RAG Pipeline
- 🧠 Semantic Search with Vector Database
- 📚 Previous Chat History
- 🔄 Start New Chat Sessions
- ⚡ FastAPI High-Speed Backend
- 🎨 Clean and Responsive UI

---

## 🛠️ Tech Stack

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite / PostgreSQL
- JWT Authentication

### AI / ML
- LangChain
- RAG Pipeline
- FAISS Vector Store
- Hugging Face / OpenAI LLMs
- Embeddings Model

### Frontend
- HTML
- CSS
- JavaScript

### Tools
- Uvicorn
- Git
- Docker (Optional)

---

## 📂 Project Structure

```bash
ai-chatbot/
│── app/
│   ├── auth.py
│   ├── database.py
│   ├── db_init.py
│   ├── documents.py
│   ├── main.py
│   ├── models.py
│   ├── rag.py
│   ├── routes.py
│   └── utils.py
│
│── static/
│── data/
│── .env
│── .gitignore
│── requirements.txt
│── README.md


## Installation
```
1. Clone the repository:
```
   
git clone https://github.com/yourusername/pdf-chat-rag.git
cd C:\Users\user\Desktop\ai-chatbot\ai-chatbot
```
   

2. Create and activate a Python virtual environment:
```
   
   python -m venv .venv
   .venv\Scripts\activate
   ```
   

3. Install required packages:
```
   
   pip install -r requirements.txt
   ```
   

4.Create .env
```
OPENAI_API_KEY=your_api_key
SECRET_KEY=your_secret_key
DATABASE_URL=sqlite:///./users.db
```


5. Run the application:
```
   
   uvicorn app.main:app --reload
   ```