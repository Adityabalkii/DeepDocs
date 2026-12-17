# DeepDocs

An AI study assistant. Upload your notes and textbooks (PDF, Word, Excel or CSV) and get cited answers, summaries, quizzes, flashcards and mind maps.

## Features

- **Ask:** cited answers using hybrid retrieval (vector search + BM25, merged with Reciprocal Rank Fusion)
- **Doubt Mode:** simpler, step-by-step explanations
- **Summarize:** TL;DR, Notes and Deep Dive
- **Quiz and Flashcards:** 5 MCQs and 5 flashcards per document
- **Mind Map:** concept graph of the document
- **Compare:** compare two or more documents
- **Auth:** signup and login with bcrypt-hashed passwords

## Tech Stack

- **Backend:** Python 3.12, FastAPI, ChromaDB, sentence-transformers (BAAI/bge-small-en-v1.5), rank-bm25, Gemini 2.5 Flash, SQLite
- **Frontend:** React, Vite, Tailwind CSS v4, React Router, @xyflow/react

## Setup

1. Clone the repo and create a virtual environment (Python 3.12):
   ```
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and add your Gemini API key (from aistudio.google.com):
   ```
   GEMINI_API_KEY=your_key_here
   MODEL_NAME=gemini-2.5-flash
   ```
3. Start the backend (from inside `backend/`):
   ```
   cd backend
   python -m uvicorn app.main:app --reload
   ```
4. Start the frontend (second terminal):
   ```
   cd frontend
   npm install
   npm run dev
   ```
5. Open http://localhost:5173

## Credits

UI redesign by [FRIEND_NAME](https://github.com/FRIEND_USERNAME).