import streamlit as st
import requests
import plotly.graph_objects as go
from streamlit_ace import st_ace

st.set_page_config(
    page_title="CodeRefine AI",
    page_icon="⬡",
    layout="wide"
)

BACKEND = "http://127.0.0.1:8000"

# ── CUSTOM CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif !important;
    background-color: #08050f !important;
    color: #d4c4f0 !important;
}

.stApp {
    background: #08050f !important;
}

/* ── Hide default streamlit elements ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; padding-bottom: 2rem !important; max-width: 1200px; }

/* ── Top header bar ── */
.top-header {
    background: linear-gradient(135deg, #130a24 0%, #0e0820 100%);
    border: 1px solid #2a1d3d;
    border-radius: 14px;
    padding: 20px 30px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: relative;
    overflow: hidden;
}
.top-header::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, #c084fc, #f472b6);
    border-radius: 14px 14px 0 0;
}
.header-left h1 {
    font-size: 28px !important;
    font-weight: 800 !important;
    color: #ffffff !important;
    margin: 0 !important;
    letter-spacing: -0.5px;
}
.header-left h1 span { color: #c084fc; }
.header-sub {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px;
    color: #5a4870;
    margin-top: 4px;
}
.header-badge {
    background: #170f24;
    border: 1px solid #2a1d3d;
    border-radius: 20px;
    padding: 6px 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #7c5fa0;
}
.status-dot {
    display: inline-block;
    width: 8px; height: 8px;
    background: #c084fc;
    border-radius: 50%;
    box-shadow: 0 0 8px #c084fc;
    margin-right: 6px;
    animation: pulse 2s infinite;
}
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #100b1a !important;
    border-right: 1px solid #2a1d3d !important;
}
[data-testid="stSidebar"] .stRadio label {
    color: #d4c4f0 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    padding: 8px 12px !important;
    border-radius: 8px !important;
    transition: all 0.2s !important;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(192,132,252,0.08) !important;
    color: #c084fc !important;
}
[data-testid="stSidebarContent"] { padding: 20px 16px !important; }

/* ── Sidebar title ── */
.sidebar-logo {
    background: linear-gradient(135deg, #170f24, #1a0f2e);
    border: 1px solid #2a1d3d;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 20px;
    text-align: center;
}
.sidebar-logo h2 {
    font-size: 20px !important;
    font-weight: 800 !important;
    color: #fff !important;
    margin: 0 !important;
}
.sidebar-logo h2 span { color: #c084fc; }
.sidebar-logo p {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    color: #5a4870;
    margin: 4px 0 0 0;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] > div > div {
    background: #170f24 !important;
    border: 1px solid #2a1d3d !important;
    border-radius: 8px !important;
    color: #d4c4f0 !important;
    font-family: 'JetBrains Mono', monospace !important;
}
[data-testid="stSelectbox"] > div > div:focus-within {
    border-color: #c084fc !important;
    box-shadow: 0 0 0 3px rgba(192,132,252,0.12) !important;
}

/* ── Text input ── */
[data-testid="stTextInput"] input {
    background: #170f24 !important;
    border: 1px solid #2a1d3d !important;
    border-radius: 8px !important;
    color: #d4c4f0 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: #c084fc !important;
    box-shadow: 0 0 0 3px rgba(192,132,252,0.12) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #c084fc, #f472b6) !important;
    color: #1a0030 !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    border: none !important;
    border-radius: 9px !important;
    padding: 12px 28px !important;
    width: 100% !important;
    transition: all 0.2s !important;
    letter-spacing: 0.3px !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 24px rgba(192,132,252,0.4) !important;
    opacity: 0.95 !important;
}
.stButton > button:active { transform: none !important; }

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    background: #170f24 !important;
    border: 2px dashed #2a1d3d !important;
    border-radius: 12px !important;
    padding: 16px !important;
    transition: all 0.2s !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: #c084fc !important;
    background: rgba(192,132,252,0.04) !important;
}
[data-testid="stFileUploader"] label {
    color: #d4c4f0 !important;
    font-weight: 600 !important;
}

/* ── Result box ── */
.result-box {
    background: #06030e;
    border: 1px solid #2a1d3d;
    border-left: 3px solid #c084fc;
    border-radius: 12px;
    padding: 22px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    line-height: 1.8;
    color: #d4c4f0;
    white-space: pre-wrap;
    word-break: break-word;
    margin-top: 8px;
}

/* ── Result header ── */
.result-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 14px;
    padding-bottom: 12px;
    border-bottom: 1px solid #2a1d3d;
}
.result-title {
    font-family: 'Syne', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: #ffffff;
}
.tag {
    font-family: 'JetBrains Mono', monospace;
    font-size: 10px;
    padding: 3px 10px;
    border-radius: 20px;
    letter-spacing: 1px;
}
.tag-purple { background: rgba(192,132,252,0.12); color: #c084fc; border: 1px solid rgba(192,132,252,0.25); }
.tag-pink   { background: rgba(244,114,182,0.1);  color: #f472b6; border: 1px solid rgba(244,114,182,0.2); }

/* ── Section label ── */
.section-label {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: #5a4870;
    font-family: 'JetBrains Mono', monospace;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: #2a1d3d;
}

/* ── Card ── */
.feature-card {
    background: #130a24;
    border: 1px solid #2a1d3d;
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 16px;
    position: relative;
    overflow: hidden;
}
.feature-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 3px; height: 100%;
    background: linear-gradient(180deg, #c084fc, #f472b6);
}

/* ── Spinner ── */
[data-testid="stSpinner"] { color: #c084fc !important; }

/* ── Error / warning ── */
[data-testid="stAlert"] {
    background: rgba(244,114,182,0.08) !important;
    border: 1px solid rgba(244,114,182,0.25) !important;
    border-radius: 8px !important;
    color: #f472b6 !important;
}

/* ── Success ── */
.stSuccess {
    background: rgba(167,139,250,0.08) !important;
    border: 1px solid rgba(167,139,250,0.2) !important;
    color: #a78bfa !important;
}

/* ── Complexity table ── */
.c-table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    margin-top: 12px;
}
.c-table th {
    text-align: left; padding: 10px 14px;
    background: #170f24; color: #5a4870;
    font-size: 10px; letter-spacing: 1.5px; text-transform: uppercase;
    border-bottom: 1px solid #2a1d3d;
}
.c-table td { padding: 10px 14px; border-bottom: 1px solid #1a0f2e; }
.c-low  { color: #a78bfa; font-weight: 600; }
.c-mid  { color: #fbbf24; font-weight: 600; }
.c-high { color: #f87171; font-weight: 600; }

/* ── Divider ── */
hr { border-color: #2a1d3d !important; }

/* ── Streamlit ace editor ── */
.streamlit-ace { border-radius: 10px !important; border: 1px solid #2a1d3d !important; }
</style>
""", unsafe_allow_html=True)

# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="top-header">
    <div class="header-left">
        <h1>⬡ Code<span>Refine</span> AI</h1>
        <div class="header-sub">// detect bugs &nbsp;·&nbsp; fix errors &nbsp;·&nbsp; optimize &nbsp;·&nbsp; security scan</div>
    </div>
    <div class="header-badge"><span class="status-dot"></span>llama-3.3-70b-versatile · :8000</div>
</div>
""", unsafe_allow_html=True)

# ── SIDEBAR ─────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <h2>Code<span>Refine</span></h2>
        <p>AI · v2.0</p>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["⚡ AI Code Review", "📂 Upload File", "🌐 GitHub Scan", "📊 Complexity Analysis"],
        label_visibility="collapsed"
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#3a2855;padding:12px;
    background:#100b1a;border:1px solid #2a1d3d;border-radius:8px;">
        <div style="color:#5a4870;margin-bottom:6px;font-size:10px;letter-spacing:1px;">ENDPOINTS</div>
        /review-code<br>/upload-file<br>/github-scan<br>/complexity-analysis
    </div>
    """, unsafe_allow_html=True)

# ── HELPER ─────────────────────────────────────────────────────────────────────
LANGUAGES = [
    "python","javascript","typescript","java","c","cpp","csharp",
    "go","rust","php","ruby","kotlin","swift","bash","sql","html","css"
]

def detect_language_frontend(filename):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return {
        "py": "python", "js": "javascript", "ts": "typescript",
        "java": "java", "c": "c", "cpp": "cpp", "cs": "csharp",
        "go": "go", "rs": "rust", "php": "php",
    }.get(ext, "python")

def post(endpoint, payload):
    try:
        r = requests.post(f"{BACKEND}{endpoint}", json=payload, timeout=60)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Backend not running. Run: `python -m uvicorn main:app --reload` in the backend folder.")
    except requests.exceptions.Timeout:
        st.error("⏱️ Request timed out. Try a smaller snippet.")
    except requests.exceptions.HTTPError as e:
        detail = e.response.json().get("detail", str(e)) if e.response else str(e)
        st.error(f"❌ Server error: {detail}")
    except Exception as e:
        st.error(f"❌ Unexpected error: {e}")
    return None


    try:
        r = requests.post(f"{BACKEND}{endpoint}", json=payload, timeout=60)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Backend not running. Run: `python -m uvicorn main:app --reload` in the backend folder.")
    except requests.exceptions.Timeout:
        st.error("⏱️ Request timed out. Try a smaller snippet.")
    except requests.exceptions.HTTPError as e:
        detail = e.response.json().get("detail", str(e)) if e.response else str(e)
        st.error(f"❌ Server error: {detail}")
    except Exception as e:
        st.error(f"❌ Unexpected error: {e}")
    return None

def show_result(result, tag_type="REVIEW", tag_lang="PYTHON"):
    st.markdown(f"""
    <div class="result-box">
        <div class="result-header">
            <div class="result-title">🤖 AI Analysis</div>
            <span class="tag tag-purple">{tag_type}</span>
            <span class="tag tag-pink">{tag_lang.upper()}</span>
        </div>
        <div>{result}</div>
    </div>
    """, unsafe_allow_html=True)

# ── PAGE 1: AI CODE REVIEW ─────────────────────────────────────────────────────
if page == "⚡ AI Code Review":
    st.markdown('<div class="section-label">Input Code</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        lang = st.selectbox("Language", LANGUAGES, key="review_lang")
        code = st_ace(
            language=lang,
            theme="tomorrow_night",
            height=380,
            auto_update=True,
            key="review_editor",
            placeholder="# Paste your code here..."
        )
        # session state for buttons
        if "review_action" not in st.session_state:
            st.session_state.review_action = None
        if "review_code_snapshot" not in st.session_state:
            st.session_state.review_code_snapshot = ""

        btn1, btn2, btn3 = st.columns(3)
        with btn1:
            if st.button("⚡ Analyze", key="review_btn"):
                st.session_state.review_action = "analyze"
                st.session_state.review_code_snapshot = code
        with btn2:
            if st.button("🔧 Fix Code", key="fix_btn"):
                st.session_state.review_action = "fix"
                st.session_state.review_code_snapshot = code
        with btn3:
            if st.button("▶ Run Code", key="run_btn"):
                st.session_state.review_action = "run"
                st.session_state.review_code_snapshot = code

    with col2:
        st.markdown('<div class="section-label">AI Review</div>', unsafe_allow_html=True)

        action = st.session_state.get("review_action")
        snap   = st.session_state.get("review_code_snapshot", "")

        if not action or not snap.strip():
            st.markdown("""
            <div style="text-align:center;padding:80px 20px;color:#3a2855;">
                <div style="font-size:48px;margin-bottom:12px;opacity:0.4">🤖</div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:13px;">
                    Paste code on the left<br>and click a button
                </div>
            </div>
            """, unsafe_allow_html=True)

        elif action == "analyze":
            with st.spinner("AI is analyzing your code…"):
                data = post("/review-code", {"code": snap, "language": lang})
            st.session_state.review_action = None
            if data:
                show_result(data.get("result", ""), "REVIEW", lang)

        elif action == "fix":
            with st.spinner("AI is fixing your code…"):
                data = post("/fix-code", {"code": snap, "language": lang})
            st.session_state.review_action = None
            if data:
                st.markdown(f"""
                <div class="result-header" style="margin-bottom:10px;">
                    <div class="result-title">🔧 Fixed Code</div>
                    <span class="tag tag-purple">FIXED</span>
                    <span class="tag tag-pink">{lang.upper()}</span>
                </div>
                """, unsafe_allow_html=True)
                st.code(data.get("fixed_code", ""), language=lang)
                if data.get("explanation"):
                    show_result(data.get("explanation", ""), "CHANGES", lang)

        elif action == "run":
            with st.spinner("Running your code…"):
                data = post("/run-code", {"code": snap, "language": lang})
            st.session_state.review_action = None
            if data:
                status = "SUCCESS" if not data.get("error") else "ERROR"
                st.markdown(f"""
                <div class="result-header" style="margin-bottom:10px;">
                    <div class="result-title">▶ Execution Output</div>
                    <span class="tag tag-purple">{status}</span>
                </div>
                """, unsafe_allow_html=True)
                if data.get("output"):
                    st.markdown(f'<div class="result-box">{data["output"]}</div>', unsafe_allow_html=True)
                if data.get("error"):
                    st.markdown(f'<div class="result-box" style="border-left-color:#f87171;color:#f87171;">{data["error"]}</div>', unsafe_allow_html=True)

# ── PAGE 2: UPLOAD FILE ────────────────────────────────────────────────────────
elif page == "📂 Upload File":
    st.markdown('<div class="section-label">Upload Source File</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    if "upload_action" not in st.session_state:
        st.session_state.upload_action = None
    if "upload_code" not in st.session_state:
        st.session_state.upload_code = None
    if "upload_lang" not in st.session_state:
        st.session_state.upload_lang = None

    with col1:
        file = st.file_uploader("Upload a code file (max 100 KB)", type=["py","js","ts","java","c","cpp","cs","go","rs","php"])
        if file:
            try:
                code = file.read().decode("utf-8")
                detected_lang = detect_language_frontend(file.name)
                st.code(code[:2000] + ("…" if len(code) > 2000 else ""), language="python")
            except:
                st.error("Could not decode file.")
                code = None
                detected_lang = "python"

            if code:
                ub1, ub2, ub3 = st.columns(3)
                with ub1:
                    if st.button("🔍 Analyze", key="upload_analyze"):
                        st.session_state.upload_action = "analyze"
                        st.session_state.upload_code = code
                        st.session_state.upload_lang = detected_lang
                with ub2:
                    if st.button("🔧 Fix Code", key="upload_fix"):
                        st.session_state.upload_action = "fix"
                        st.session_state.upload_code = code
                        st.session_state.upload_lang = detected_lang
                with ub3:
                    if st.button("▶ Run Code", key="upload_run"):
                        st.session_state.upload_action = "run"
                        st.session_state.upload_code = code
                        st.session_state.upload_lang = detected_lang

    with col2:
        st.markdown('<div class="section-label">AI Review</div>', unsafe_allow_html=True)
        u_action = st.session_state.get("upload_action")
        u_code   = st.session_state.get("upload_code")
        u_lang   = st.session_state.get("upload_lang", "python")

        if not file or not u_action or not u_code:
            st.markdown("""
            <div style="text-align:center;padding:80px 20px;color:#3a2855;">
                <div style="font-size:48px;margin-bottom:12px;opacity:0.4">📁</div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:13px;">
                    Upload a file on the left<br>then click a button
                </div>
            </div>
            """, unsafe_allow_html=True)

        elif u_action == "analyze":
            with st.spinner("Analyzing uploaded file…"):
                try:
                    r = requests.post(
                        f"{BACKEND}/upload-file",
                        files={"file": (file.name, u_code.encode(), "text/plain")},
                        timeout=60,
                    )
                    r.raise_for_status()
                    data = r.json()
                    st.success(f"✅ Language detected: **{data['language']}**")
                    show_result(data.get("result", ""), "FILE REVIEW", data["language"])
                except Exception as e:
                    st.error(f"❌ Error: {e}")
            st.session_state.upload_action = None

        elif u_action == "fix":
            with st.spinner("AI is fixing your code…"):
                data = post("/fix-code", {"code": u_code, "language": u_lang})
            st.session_state.upload_action = None
            if data:
                st.markdown(f"""
                <div class="result-header" style="margin-bottom:10px;">
                    <div class="result-title">🔧 Fixed Code</div>
                    <span class="tag tag-purple">FIXED</span>
                    <span class="tag tag-pink">{u_lang.upper()}</span>
                </div>
                """, unsafe_allow_html=True)
                st.code(data.get("fixed_code", ""), language=u_lang)
                if data.get("explanation"):
                    show_result(data.get("explanation", ""), "CHANGES", u_lang)

        elif u_action == "run":
            with st.spinner("Running your code…"):
                data = post("/run-code", {"code": u_code, "language": u_lang})
            st.session_state.upload_action = None
            if data:
                status = "SUCCESS" if not data.get("error") else "ERROR"
                st.markdown(f"""
                <div class="result-header" style="margin-bottom:10px;">
                    <div class="result-title">▶ Execution Output</div>
                    <span class="tag tag-purple">{status}</span>
                </div>
                """, unsafe_allow_html=True)
                if data.get("output"):
                    st.markdown(f'<div class="result-box">{data["output"]}</div>', unsafe_allow_html=True)
                if data.get("error"):
                    st.markdown(f'<div class="result-box" style="border-left-color:#f87171;color:#f87171;">{data["error"]}</div>', unsafe_allow_html=True)

# ── PAGE 3: GITHUB SCAN ────────────────────────────────────────────────────────
elif page == "🌐 GitHub Scan":
    st.markdown('<div class="section-label">GitHub Repository Scanner</div>', unsafe_allow_html=True)

    if "github_action" not in st.session_state:
        st.session_state.github_action = None
    if "github_result" not in st.session_state:
        st.session_state.github_result = None

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown('<div class="feature-card">Scans up to 50 files from any public GitHub repository. Detects bugs, bad practices, and security issues across the entire codebase.</div>', unsafe_allow_html=True)
        repo = st.text_input("Repository URL", placeholder="https://github.com/username/repo")
        gb1, gb2, gb3 = st.columns(3)
        with gb1:
            if st.button("🔎 Scan Repo", key="github_scan"):
                if not repo.strip():
                    st.warning("Please enter a GitHub URL.")
                else:
                    st.session_state.github_action = "scan"
        with gb2:
            if st.button("🔧 Fix Code", key="github_fix"):
                if not st.session_state.get("github_result"):
                    st.warning("Scan a repo first.")
                else:
                    st.session_state.github_action = "fix"
        with gb3:
            if st.button("▶ Run Code", key="github_run"):
                if not st.session_state.get("github_result"):
                    st.warning("Scan a repo first.")
                else:
                    st.session_state.github_action = "run"

    with col2:
        st.markdown('<div class="section-label">AI Review</div>', unsafe_allow_html=True)
        g_action = st.session_state.get("github_action")

        if not g_action:
            st.markdown("""
            <div style="text-align:center;padding:80px 20px;color:#3a2855;">
                <div style="font-size:48px;margin-bottom:12px;opacity:0.4">🌐</div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:13px;">
                    Enter a repo URL on the left<br>to scan the codebase
                </div>
            </div>
            """, unsafe_allow_html=True)

        elif g_action == "scan":
            with st.spinner("Cloning and scanning repository…"):
                data = post("/github-scan", {"repo_url": repo})
            st.session_state.github_action = None
            if data:
                st.session_state.github_result = data.get("result", "")
                show_result(data.get("result", ""), "REPO SCAN", "GITHUB")

        elif g_action == "fix":
            with st.spinner("AI is fixing the code…"):
                data = post("/fix-code", {"code": st.session_state.github_result, "language": "python"})
            st.session_state.github_action = None
            if data:
                st.markdown("""
                <div class="result-header" style="margin-bottom:10px;">
                    <div class="result-title">🔧 Fixed Code</div>
                    <span class="tag tag-purple">FIXED</span>
                </div>
                """, unsafe_allow_html=True)
                st.code(data.get("fixed_code", ""), language="python")
                if data.get("explanation"):
                    show_result(data.get("explanation", ""), "CHANGES", "python")

        elif g_action == "run":
            with st.spinner("Running scanned code…"):
                data = post("/run-code", {"code": st.session_state.github_result, "language": "python"})
            st.session_state.github_action = None
            if data:
                status = "SUCCESS" if not data.get("error") else "ERROR"
                st.markdown(f"""
                <div class="result-header" style="margin-bottom:10px;">
                    <div class="result-title">▶ Execution Output</div>
                    <span class="tag tag-purple">{status}</span>
                </div>
                """, unsafe_allow_html=True)
                if data.get("output"):
                    st.markdown(f'<div class="result-box">{data["output"]}</div>', unsafe_allow_html=True)
                if data.get("error"):
                    st.markdown(f'<div class="result-box" style="border-left-color:#f87171;color:#f87171;">{data["error"]}</div>', unsafe_allow_html=True)

# ── PAGE 4: COMPLEXITY ANALYSIS ────────────────────────────────────────────────
elif page == "📊 Complexity Analysis":
    st.markdown('<div class="section-label">Cyclomatic Complexity</div>', unsafe_allow_html=True)

    if "comp_action" not in st.session_state:
        st.session_state.comp_action = None
    if "comp_code_snapshot" not in st.session_state:
        st.session_state.comp_code_snapshot = ""

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        lang = st.selectbox("Language", LANGUAGES, key="c_lang")
        code = st_ace(
            language=lang,
            theme="tomorrow_night",
            height=300,
            auto_update=True,
            key="c_editor",
            placeholder="# Paste your code here..."
        )
        cb1, cb2, cb3 = st.columns(3)
        with cb1:
            if st.button("📈 Analyze", key="comp_analyze"):
                st.session_state.comp_action = "analyze"
                st.session_state.comp_code_snapshot = code
        with cb2:
            if st.button("🔧 Fix Code", key="comp_fix"):
                st.session_state.comp_action = "fix"
                st.session_state.comp_code_snapshot = code
        with cb3:
            if st.button("▶ Run Code", key="comp_run"):
                st.session_state.comp_action = "run"
                st.session_state.comp_code_snapshot = code

    with col2:
        st.markdown('<div class="section-label">AI Review</div>', unsafe_allow_html=True)
        c_action = st.session_state.get("comp_action")
        c_snap   = st.session_state.get("comp_code_snapshot", "")

        if not c_action or not c_snap.strip():
            st.markdown("""
            <div style="text-align:center;padding:80px 20px;color:#3a2855;">
                <div style="font-size:48px;margin-bottom:12px;opacity:0.4">📊</div>
                <div style="font-family:'JetBrains Mono',monospace;font-size:13px;">
                    Paste code on the left<br>to see complexity breakdown
                </div>
            </div>
            """, unsafe_allow_html=True)

        elif c_action == "analyze":
            with st.spinner("Calculating complexity…"):
                data = post("/complexity-analysis", {"code": c_snap, "language": lang})
            st.session_state.comp_action = None
            if data:
                complexity = data.get("complexity", [])
                if complexity:
                    scores = [b["complexity"] for b in complexity]
                    avg = sum(scores) / len(scores)
                    fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=round(avg, 1),
                        title={"text": "Avg Complexity", "font": {"color": "#d4c4f0", "size": 14}},
                        number={"font": {"color": "#c084fc", "size": 36}},
                        gauge={
                            "axis": {"range": [0, 20], "tickcolor": "#5a4870"},
                            "bar": {"color": "c084fc"},
                            "bgcolor": "170f24",
                            "steps": [
                                {"range": [0, 5],  "color": "1a0f2e"},
                                {"range": [5, 10], "color": "1e1020"},
                                {"range": [10, 20],"color": "1f0a0a"},
                            ],
                            "bordercolor": "2a1d3d",
                        }
                    ))
                    fig.update_layout(
                        paper_bgcolor="#06030e", plot_bgcolor="#06030e",
                        font={"color": "#d4c4f0"}, height=220,
                        margin=dict(t=40, b=10, l=20, r=20)
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    rows = ""
                    for b in complexity:
                        c = b["complexity"]
                        cls = "c-low" if c <= 5 else "c-mid" if c <= 10 else "c-high"
                        rating = "✅ Low" if c <= 5 else "⚠️ Medium" if c <= 10 else "❌ High"
                        rows += f'<tr><td>{b["name"]}</td><td class="{cls}">{c}</td><td class="{cls}">{rating}</td></tr>'
                    st.markdown(f"""
                    <table class="c-table">
                        <thead><tr><th>Function</th><th>Score</th><th>Rating</th></tr></thead>
                        <tbody>{rows}</tbody>
                    </table>
                    """, unsafe_allow_html=True)
                show_result(data.get("explanation", ""), "COMPLEXITY", lang)

        elif c_action == "fix":
            with st.spinner("AI is fixing your code…"):
                data = post("/fix-code", {"code": c_snap, "language": lang})
            st.session_state.comp_action = None
            if data:
                st.markdown(f"""
                <div class="result-header" style="margin-bottom:10px;">
                    <div class="result-title">🔧 Fixed Code</div>
                    <span class="tag tag-purple">FIXED</span>
                    <span class="tag tag-pink">{lang.upper()}</span>
                </div>
                """, unsafe_allow_html=True)
                st.code(data.get("fixed_code", ""), language=lang)
                if data.get("explanation"):
                    show_result(data.get("explanation", ""), "CHANGES", lang)

        elif c_action == "run":
            with st.spinner("Running your code…"):
                data = post("/run-code", {"code": c_snap, "language": lang})
            st.session_state.comp_action = None
            if data:
                status = "SUCCESS" if not data.get("error") else "ERROR"
                st.markdown(f"""
                <div class="result-header" style="margin-bottom:10px;">
                    <div class="result-title">▶ Execution Output</div>
                    <span class="tag tag-purple">{status}</span>
                </div>
                """, unsafe_allow_html=True)
                if data.get("output"):
                    st.markdown(f'<div class="result-box">{data["output"]}</div>', unsafe_allow_html=True)
                if data.get("error"):
                    st.markdown(f'<div class="result-box" style="border-left-color:#f87171;color:#f87171;">{data["error"]}</div>', unsafe_allow_html=True)