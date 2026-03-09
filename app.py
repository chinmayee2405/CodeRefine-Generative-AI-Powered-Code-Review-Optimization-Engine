import streamlit as st
import requests
import plotly.graph_objects as go
from streamlit_ace import st_ace

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CodeRefine AI",
    page_icon="💻",
    layout="wide",
)

BACKEND = "http://127.0.0.1:8000"

# ── Sidebar ────────────────────────────────────────────────────────────────────
st.sidebar.title("⚙️ CodeRefine AI")
theme_mode = st.sidebar.toggle("🌗 Light / Dark Mode", value=True)
page = st.sidebar.radio(
    "Navigation",
    [
        "🧠 AI Code Review",
        "📂 Upload Code",
        "🌐 GitHub Repo Scan",
        "📊 Complexity Analysis",
    ],
)

# ── Theme ──────────────────────────────────────────────────────────────────────
bg_color    = "#080c10" if theme_mode else "#f5f7fa"
card_color  = "#111820" if theme_mode else "#ffffff"
text_color  = "#e2e8f0" if theme_mode else "#111"

st.markdown(f"""
<style>
body, .stApp {{ background-color:{bg_color}; color:{text_color}; }}
.card {{ background:{card_color}; padding:20px; border-radius:12px;
         box-shadow:0 6px 20px rgba(0,0,0,0.2); margin-bottom:20px; }}
.big-title {{ font-size:40px; font-weight:700; margin-bottom:10px; }}
</style>
""", unsafe_allow_html=True)

LANGUAGES = [
    "python","javascript","typescript","java","c","cpp","csharp",
    "go","rust","php","ruby","kotlin","swift","scala","dart",
    "sql","bash","powershell","html","css","json","yaml","markdown",
]

st.markdown('<div class="big-title">💻 AI Code Review Platform</div>', unsafe_allow_html=True)


# ── Helper ─────────────────────────────────────────────────────────────────────
def post(endpoint: str, payload: dict):
    """POST to backend; returns parsed JSON or None on error."""
    try:
        r = requests.post(f"{BACKEND}{endpoint}", json=payload, timeout=60)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error("❌ Backend is not running. Start it with: uvicorn main:app --reload")
    except requests.exceptions.Timeout:
        st.error("⏱️ Request timed out — the AI is taking too long. Try a smaller snippet.")
    except requests.exceptions.HTTPError as e:
        detail = e.response.json().get("detail", str(e)) if e.response else str(e)
        st.error(f"❌ Server error: {detail}")
    except Exception as e:
        st.error(f"❌ Unexpected error: {e}")
    return None


# ── Page 1 – AI Code Review ────────────────────────────────────────────────────
if page == "🧠 AI Code Review":
    st.subheader("🧠 AI Code Review")
    lang = st.selectbox("Language", LANGUAGES)
    code = st_ace(language=lang, theme="monokai", height=400, auto_update=True, key="editor")

    if st.button("🚀 Analyze Code"):
        if not code.strip():
            st.warning("Please paste some code first.")
        else:
            with st.spinner("AI is analyzing your code…"):
                # FIX: use correct endpoint /review-code with {code, language}
                data = post("/review-code", {"code": code, "language": lang})
            if data:
                st.success("✅ Analysis complete")
                st.markdown("### 🤖 AI Suggestions")
                st.markdown(data.get("result", "No result returned."))


# ── Page 2 – Upload Code ───────────────────────────────────────────────────────
elif page == "📂 Upload Code":
    st.subheader("📂 Upload Code File")
    file = st.file_uploader("Upload a source code file (max 100 KB)")

    if file:
        try:
            code = file.read().decode("utf-8")
        except UnicodeDecodeError:
            st.error("Could not decode file as UTF-8.")
            code = None

        if code:
            st.code(code[:3000] + ("…" if len(code) > 3000 else ""), line_numbers=True)

            if st.button("🔍 Analyze Uploaded Code"):
                with st.spinner("Analyzing…"):
                    # FIX: use multipart upload endpoint
                    try:
                        r = requests.post(
                            f"{BACKEND}/upload-file",
                            files={"file": (file.name, code.encode(), "text/plain")},
                            timeout=60,
                        )
                        r.raise_for_status()
                        data = r.json()
                        st.success(f"✅ Language detected: **{data['language']}**")
                        st.markdown("### 🤖 AI Suggestions")
                        st.markdown(data.get("result", ""))
                    except requests.exceptions.ConnectionError:
                        st.error("❌ Backend is not running.")
                    except Exception as e:
                        st.error(f"❌ Error: {e}")


# ── Page 3 – GitHub Repo Scan ──────────────────────────────────────────────────
elif page == "🌐 GitHub Repo Scan":
    st.subheader("🌐 GitHub Repository Analyzer")
    repo = st.text_input("GitHub Repo URL (e.g. https://github.com/user/repo)")

    if st.button("🔎 Scan Repo"):
        if not repo.strip():
            st.warning("Please enter a repository URL.")
        else:
            with st.spinner("Cloning and analyzing repository…"):
                # FIX: actually call the backend endpoint
                data = post("/github-scan", {"repo_url": repo})
            if data:
                st.success("✅ Scan complete")
                st.markdown("### 🤖 AI Analysis")
                st.markdown(data.get("result", ""))


# ── Page 4 – Complexity Analysis ───────────────────────────────────────────────
elif page == "📊 Complexity Analysis":
    st.subheader("📊 Code Complexity Analysis")
    lang = st.selectbox("Language", LANGUAGES, key="complexity_lang")
    code = st_ace(language=lang, theme="monokai", height=350, auto_update=True, key="complexity_editor")

    if st.button("📈 Analyze Complexity"):
        if not code.strip():
            st.warning("Please paste some code first.")
        else:
            with st.spinner("Analyzing complexity…"):
                data = post("/complexity-analysis", {"code": code, "language": lang})

            if data:
                complexity = data.get("complexity", [])
                if complexity:
                    st.markdown("### 📊 Cyclomatic Complexity")
                    # Build gauge chart from actual data
                    names = [b["name"] for b in complexity]
                    scores = [b["complexity"] for b in complexity]
                    avg_score = sum(scores) / len(scores)

                    fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=avg_score,
                        title={"text": "Avg Cyclomatic Complexity"},
                        gauge={
                            "axis": {"range": [0, 20]},
                            "bar": {"color": "cyan"},
                            "steps": [
                                {"range": [0, 5],  "color": "#1a3a2a"},
                                {"range": [5, 10], "color": "#3a3a1a"},
                                {"range": [10, 20],"color": "#3a1a1a"},
                            ],
                        },
                    ))
                    st.plotly_chart(fig)

                    st.markdown("| Function | Complexity |")
                    st.markdown("|---|---|")
                    for b in complexity:
                        st.markdown(f"| {b['name']} | {b['complexity']} |")
                else:
                    st.info("No cyclomatic complexity data (non-Python code is not parsed by radon).")

                st.markdown("### 🤖 AI Explanation")
                st.markdown(data.get("explanation", ""))