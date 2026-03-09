import os
import re
import tempfile
import shutil
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
from dotenv import load_dotenv
from groq import Groq
from radon.complexity import cc_visit
import git

load_dotenv()

app = FastAPI()

# Allow Streamlit frontend origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_methods=["*"],
    allow_headers=["*"],
)

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY not found. Please add it to your .env file")

client = Groq(api_key=api_key)

logging.basicConfig(level=logging.INFO)

# ── Constants ──────────────────────────────────────────────────────────────────
MAX_CODE_LENGTH = 50_000      # ~50 KB of code per review request
MAX_FILE_SIZE   = 100 * 1024  # 100 KB for uploaded files
MAX_REPO_FILES  = 50

SUPPORTED_EXTENSIONS = (
    ".py", ".js", ".java", ".cpp", ".c",
    ".ts", ".go", ".rs", ".php", ".cs",
)

# Internal / link-local IP ranges to block for SSRF protection
_BLOCKED_IP_RE = re.compile(
    r"(localhost|127\.\d+\.\d+\.\d+|0\.0\.0\.0"
    r"|10\.\d+\.\d+\.\d+"
    r"|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+"
    r"|192\.168\.\d+\.\d+"
    r"|169\.254\.\d+\.\d+"
    r"|::1|fd[0-9a-f]{2}:)",
    re.IGNORECASE,
)


# ── Models ─────────────────────────────────────────────────────────────────────

class CodeRequest(BaseModel):
    code: str
    language: str

    @field_validator("code")
    @classmethod
    def code_length(cls, v: str) -> str:
        if len(v) > MAX_CODE_LENGTH:
            raise ValueError(f"Code exceeds {MAX_CODE_LENGTH} character limit")
        return v


class GithubRequest(BaseModel):
    repo_url: str

    @field_validator("repo_url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        if not (v.startswith("https://github.com/") or v.startswith("git@github.com:")):
            raise ValueError("Only github.com URLs are accepted")
        if _BLOCKED_IP_RE.search(v):
            raise ValueError("URL targets a blocked address")
        return v


# ── Helpers ────────────────────────────────────────────────────────────────────

def detect_language(filename: str) -> str:
    """Detect language from file extension using os.path.splitext."""
    ext = os.path.splitext(filename.lower())[1]
    return {
        ".py": "python", ".js": "javascript", ".java": "java",
        ".cpp": "cpp",   ".c": "c",           ".ts": "typescript",
        ".go": "go",     ".rs": "rust",        ".php": "php",
        ".cs": "csharp",
    }.get(ext, "unknown")


def analyze_complexity(code: str) -> list[dict]:
    try:
        return [
            {"name": block.name, "complexity": block.complexity}
            for block in cc_visit(code)
        ]
    except Exception:
        logging.exception("Error analyzing complexity")
        return []


def ask_llm(prompt: str) -> str:
    try:
        chat = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=2048,
        )
        return chat.choices[0].message.content
    except Exception as e:
        logging.exception("LLM request failed")
        return f"LLM error: {e}"


# ── Endpoints ──────────────────────────────────────────────────────────────────

@app.get("/")
def home():
    return {"message": "AI Code Reviewer API is running"}


@app.post("/review-code")
def review_code(request: CodeRequest):
    prompt = (
        f"You are a senior software engineer.\n\n"
        f"Analyze the following {request.language} code.\n\n"
        "Tasks:\n"
        "1. Detect bugs or errors\n"
        "2. Suggest fixes\n"
        "3. Provide optimized code\n"
        "4. Explain improvements\n"
        "5. Identify security risks if any\n\n"
        f"Code:\n```\n{request.code}\n```"
    )
    return {"language": request.language, "result": ask_llm(prompt)}


@app.post("/upload-file")
async def upload_file(file: UploadFile = File(...)):
    # Validate extension before reading
    language = detect_language(file.filename or "")
    if language == "unknown":
        raise HTTPException(status_code=400, detail="Unsupported file type")

    content = await file.read(MAX_FILE_SIZE + 1)
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large (max 100 KB)")

    code = content.decode(errors="ignore")
    prompt = (
        f"You are an expert software engineer.\n\n"
        f"Analyze this {language} code.\n\n"
        "Tasks:\n"
        "1. Detect errors or bugs\n"
        "2. Fix the errors\n"
        "3. Suggest improvements\n"
        "4. Provide optimized code\n"
        "5. Explain what was wrong\n\n"
        f"Code:\n```\n{code}\n```"
    )
    return {"filename": file.filename, "language": language, "result": ask_llm(prompt)}


@app.post("/github-scan")
def github_scan(request: GithubRequest):
    tmp_dir = tempfile.mkdtemp()
    try:
        try:
            git.Repo.clone_from(request.repo_url, tmp_dir, depth=1)
        except Exception as e:
            logging.exception("Failed to clone repository")
            raise HTTPException(status_code=400, detail=f"Error cloning repository: {e}")

        code_snippets: list[str] = []
        file_count = 0

        for root, dirs, files in os.walk(tmp_dir):
            # Skip hidden dirs (e.g. .git)
            dirs[:] = [d for d in dirs if not d.startswith(".")]

            for fname in files:
                if not fname.endswith(SUPPORTED_EXTENSIONS):
                    continue
                path = os.path.join(root, fname)
                try:
                    if os.path.getsize(path) > MAX_FILE_SIZE:
                        logging.info("Skipping large file %s", path)
                        continue
                    with open(path, "r", errors="ignore") as f:
                        code_snippets.append(f"# {fname}\n" + f.read())
                    file_count += 1
                    if file_count >= MAX_REPO_FILES:
                        break
                except Exception:
                    logging.exception("Failed reading file %s", path)

            if file_count >= MAX_REPO_FILES:
                break

        if not code_snippets:
            raise HTTPException(status_code=404, detail="No supported code files found")

        # FIX: send all collected snippets, not just first 3
        combined_code = "\n\n".join(code_snippets)
        # Truncate to avoid LLM context limits
        combined_code = combined_code[:MAX_CODE_LENGTH]

        prompt = (
            "Analyze the following repository code.\n\n"
            "Tasks:\n"
            "1. Detect bugs or bad practices\n"
            "2. Suggest improvements\n"
            "3. Suggest optimized code\n"
            "4. Detect security issues\n"
            "5. Explain fixes\n\n"
            f"Code:\n```\n{combined_code}\n```"
        )
        return {"result": ask_llm(prompt)}

    finally:
        try:
            shutil.rmtree(tmp_dir)
        except Exception:
            logging.exception("Failed to remove temp dir %s", tmp_dir)


@app.post("/complexity-analysis")
def complexity_analysis(request: CodeRequest):
    complexity = analyze_complexity(request.code)
    prompt = (
        f"Analyze time and space complexity of this {request.language} code.\n\n"
        "Tasks:\n"
        "1. Explain complexity\n"
        "2. Suggest optimization\n"
        "3. Fix inefficient logic if present\n\n"
        f"Code:\n```\n{request.code}\n```"
    )
    return {"complexity": complexity, "explanation": ask_llm(prompt)}