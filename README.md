# 🌐 AI Research Assistant (React + FastAPI)

A premium, enterprise-grade AI Research Assistant built with a **React** frontend and **FastAPI** backend. This application leverages **LangChain** and **Llama 3** to perform independent deep-dive research with real-time data integration.

## ✨ Key Features

- 🎨 **Premium React UI**: Modern dark-mode interface with glassmorphism, fluid animations (**Tailwind CSS v4**), and custom typography (Outfit).
- ⚡ **FastAPI Backend**: High-performance asynchronous API for real-time research processing.
- 🔍 **Multi-Source Research**: Integrates Wikipedia and Arxiv for scientific and general knowledge.
- 📚 **RAG Integration**: Local documentation retrieval for technical Python queries (powered by Ollama).
- 🧠 **Llama 3 Powered**: Lightning-fast analysis via Groq.

## 🛠️ Technology Stack

- **Frontend**: [React 19](https://reactjs.org/) + [Vite 7](https://vitejs.dev/) + [Tailwind CSS v4](https://tailwindcss.com/)
- **Backend**: [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/)
- **LLM**: Meta Llama 3.1 8B via [Groq](https://groq.com/)
- **Orchestration**: [LangChain](https://www.langchain.com/)
- **Embeddings & Vector Store**: Ollama (Gemma:2b) & FAISS

## 🚀 Getting Started

### Prerequisites

- **Node.js 18+** & **npm**
- **Python 3.10+**
- **Ollama**: Installed and **running** locally.
- **Groq API Key**: Obtain one from the [Groq Cloud Console](https://console.groq.com/).

### Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd search_engine
   ```

2. **Backend Setup**:
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Pull embedding model (Crucial for RAG)
   ollama pull gemma:2b
   
   # Configure .env
   echo "GROQ_API_KEY=your_key_here" > .env
   ```

3. **Frontend Setup**:
   ```bash
   cd ui
   npm install
   ```

### Running the Application

You need two terminals running simultaneously:

**Terminal 1 (Backend)**:
```bash
cd api
python main.py
```
*Note: Ensure the virtual environment is activated.*

**Terminal 2 (Frontend)**:
```bash
cd ui
npm run dev
```

## 📂 Project Structure

```text
search_engine/
├── api/
│   ├── main.py         # FastAPI Entry Point
│   ├── agent.py        # LangChain Agent Logic
│   └── __init__.py
├── ui/                 # React Frontend (Vite + Tailwind v4)
│   ├── src/
│   │   ├── App.tsx     # Main UI Logic
│   │   └── main.tsx    # Entry Point
│   ├── index.html
│   └── vite.config.js
├── .env                # API Keys
├── requirements.txt    # Backend dependencies
└── README.md           # Documentation
```

## ⚖️ License

This project is open-source. Feel free to contribute or modify it!
