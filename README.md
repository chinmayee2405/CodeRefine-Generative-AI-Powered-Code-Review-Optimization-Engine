# 💻 CodeRefine AI

An AI-powered code review platform built with FastAPI and Streamlit. Paste code, upload files, or point it at a GitHub repo — it analyzes bugs, security issues, and complexity using the Groq LLM API.

---

## Features

- **AI Code Review** — paste code in 30+ languages and get instant bug detection, fixes, and optimization suggestions
- **File Upload** — upload a source file and get a full analysis
- **GitHub Repo Scanner** — clone any public GitHub repo and scan up to 50 files at once
- **Complexity Analysis** — cyclomatic complexity breakdown with an AI explanation
- **Dark / Light mode** toggle

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | FastAPI + Uvicorn |
| Frontend | Streamlit + streamlit-ace |
| AI Model | Groq API (llama-3.3-70b-versatile) |
| Code Analysis | Radon |
| Repo Cloning | GitPython |

---

## Project Structure

```
Codereviwer/
├── backend/
│   └── main.py          # FastAPI backend
├── frontend/
│   └── app.py           # Streamlit frontend
├── .env                 # API keys (never commit this)
├── requirements.txt
└── run_app.py           # Starts both servers
```

---

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/your-username/Codereviwer.git
cd Codereviwer
```

### 2. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your API key

Create a `.env` file in the root folder:

```
GROQ_API_KEY="your_groq_api_key_here"
```

Get a free API key at [console.groq.com](https://console.groq.com).

### 5. Run the app

```bash
python run_app.py
```

Then open your browser at **http://localhost:8501**

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| POST | `/review-code` | Review pasted code |
| POST | `/upload-file` | Upload and review a file |
| POST | `/github-scan` | Scan a GitHub repository |
| POST | `/complexity-analysis` | Cyclomatic complexity + AI explanation |

---

## Supported Languages

Python, JavaScript, TypeScript, Java, C, C++, C#, Go, Rust, PHP, and more.

---

## Important Notes

- Never commit your `.env` file — it contains your API key
- GitHub scan only accepts `https://github.com/` URLs
- Files larger than 100 KB are skipped during repo scans

