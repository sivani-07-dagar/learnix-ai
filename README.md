# 📚 Learnix — Learn From Your Own Book

An AI-powered RAG-based study app built with Streamlit + OpenAI.

---

## 🚀 Quick Setup

### 1. Clone / Download the project
```bash
cd learnix
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up your API key
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key:
# OPENAI_API_KEY=sk-your-key-here
```

### 5. Run the app
```bash
streamlit run app.py
```

App opens at: **http://localhost:8501**

---

## 📁 Project Structure

```
learnix/
├── app.py                    # Main Streamlit entry point
├── requirements.txt
├── .env.example
├── README.md
│
├── auth/
│   ├── __init__.py
│   └── db.py                 # SQLite auth + book management
│
├── rag/
│   ├── __init__.py
│   └── pipeline.py           # PDF extraction, embeddings, FAISS, LLM calls
│
├── pages/
│   ├── __init__.py
│   ├── landing.py            # Landing + Login + Signup
│   ├── home.py               # Dashboard + Book upload/management
│   ├── ai_tutor.py           # AI Tutor page
│   ├── notes_gen.py          # Notes Generator page
│   └── solved_paper.py       # Solved Paper page
│
├── utils/
│   ├── __init__.py
│   └── styles.py             # CSS, UI helpers, PDF generation
│
├── database/                 # SQLite DB (auto-created)
├── uploads/                  # User PDF uploads (auto-created)
└── vectors/                  # FAISS vector stores (auto-created)
```

---

## 🛠️ Features

| Feature | Description |
|---|---|
| 🔐 Auth | Signup / Login / Logout with bcrypt password hashing |
| 📚 Book Library | Upload multiple PDFs, each user sees only their books |
| 🤖 AI Tutor | Ask questions, get structured explanations (4 modes) |
| 📝 Notes Generator | Auto-generate exam notes (4 styles) + Download TXT/PDF |
| 📄 Solved Paper | Upload question paper → extract questions → solve from your book |
| 🎨 Modern UI | Dark theme, custom CSS, cards, animations |

---

## ⚙️ Tech Stack

- **Frontend**: Streamlit + Custom HTML/CSS
- **AI**: OpenAI GPT-4o-mini + text-embedding-3-small
- **RAG**: FAISS vector store + chunked embeddings
- **PDF**: pdfplumber (extraction) + fpdf2 (generation)
- **Auth**: SQLite + bcrypt

---

## 📝 Notes

- First book upload may take 30-60 seconds (building vector index)
- Each user's books and vectors are stored separately
- AI answers are grounded in the selected book's content
- Requires an active OpenAI API key with sufficient credits
