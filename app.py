import streamlit as st
import streamlit.components.v1 as components
from openai import OpenAI
from exporters.pptx import deck_to_pptx
from pathlib import Path
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
import os, json, re, time
import html as html_lib
import requests
try:
    from tavily import TavilyClient
    _TAVILY_AVAILABLE = True
except ImportError:
    _TAVILY_AVAILABLE = False

load_dotenv()
_DEFAULT_STYLE = Path("styles/default.md").read_text(encoding="utf-8")


@st.cache_resource
def _ensure_backend():
    """BACKEND_URL이 localhost면 FastAPI를 백그라운드 스레드로 자동 실행."""
    backend_url = os.getenv("BACKEND_URL", "http://localhost:8000")
    is_local = any(h in backend_url for h in ("localhost", "127.0.0.1"))
    if not is_local:
        return f"external: {backend_url}"

    # 이미 실행 중이면 스킵
    try:
        r = requests.get(f"{backend_url}/health", timeout=1)
        if r.status_code == 200:
            return "already_running"
    except Exception:
        pass

    try:
        import sys, threading, uvicorn
        sys.path.insert(0, str(Path(__file__).parent / "backend"))
        from main import app as _fastapi_app  # noqa: PLC0415

        host = "127.0.0.1"
        port = int(backend_url.split(":")[-1]) if ":" in backend_url else 8000

        t = threading.Thread(
            target=uvicorn.run,
            args=(_fastapi_app,),
            kwargs={"host": host, "port": port, "log_level": "error"},
            daemon=True,
        )
        t.start()
        time.sleep(2)
        return f"started at {host}:{port}"
    except Exception as e:
        return f"error: {e}"


_ensure_backend()

st.set_page_config(
    page_title="Helloworldlabs",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, sans-serif !important;
    background-color: #fafafa !important;
}
.main .block-container { background: #fafafa; padding-top: 1.5rem; max-width: 1280px; }

[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #ebebeb !important;
}
[data-testid="stSidebar"] * { font-family: 'Inter', sans-serif !important; }

h1 { font-size:48px!important; font-weight:600!important; letter-spacing:-2.4px!important; line-height:48px!important; color:#171717!important; }
h2 { font-size:32px!important; font-weight:600!important; letter-spacing:-1.28px!important; line-height:40px!important; color:#171717!important; }
h3 { font-size:24px!important; font-weight:600!important; letter-spacing:-0.96px!important; line-height:32px!important; color:#171717!important; }
p, li { font-size:16px; color:#4d4d4d; line-height:24px; }
code, pre { font-family:'JetBrains Mono',monospace!important; font-size:13px!important; }
hr { border-color:#ebebeb!important; }

.stButton > button {
    font-family:'Inter',sans-serif!important;
    transition: opacity 0.15s;
}
.stButton > button[kind="primary"] {
    background:#171717!important; color:#ffffff!important;
    border:none!important; border-radius:100px!important;
    font-size:16px!important; font-weight:500!important;
    padding:0 24px!important; height:48px!important;
}
.stButton > button[kind="primary"]:hover { opacity:0.82; }
.stButton > button:not([kind]) {
    background:#ffffff!important; color:#171717!important;
    border:1px solid #ebebeb!important; border-radius:6px!important;
    font-size:13px!important; font-weight:500!important;
    padding:0 12px!important; height:30px!important;
}
.stButton > button:not([kind]):hover { border-color:#a1a1a1!important; }

/* file uploader — targeted overrides only, no revert */
[data-testid="stFileUploader"] section {
    padding: 8px !important;
    border: 1px dashed #ebebeb !important;
    border-radius: 6px !important;
    background: #fafafa !important;
    min-height: unset !important;
}
[data-testid="stFileUploader"] button {
    background: #ffffff !important;
    color: #171717 !important;
    border: 1px solid #ebebeb !important;
    border-radius: 6px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    height: 48px !important;
    width: 100% !important;
    padding: 0 20px !important;
    overflow: hidden !important;
    cursor: pointer !important;
}
[data-testid="stFileUploader"] button:hover {
    border-color: #a1a1a1 !important;
}
[data-testid="stFileUploader"] button svg,
[data-testid="stFileUploader"] button [data-testid="stIconMaterial"] {
    display: none !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] {
    font-size: 11px !important;
    color: #888888 !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] small {
    font-size: 10px !important;
    color: #a1a1a1 !important;
}

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    font-family:'Inter',sans-serif!important; font-size:14px!important;
    background:#ffffff!important; border:1px solid #ebebeb!important;
    border-radius:6px!important; color:#171717!important;
}
[data-baseweb="select"] > div { border-radius:6px!important; border-color:#ebebeb!important; }
[data-testid="stProgressBar"] > div > div { background:#171717!important; border-radius:100px!important; }
[data-testid="stProgressBar"] > div { background:#ebebeb!important; border-radius:100px!important; }
[data-testid="stChatMessage"] {
    background:#ffffff!important; border:1px solid #ebebeb!important;
    border-radius:8px!important;
    box-shadow:0px 1px 1px rgba(0,0,0,0.02),0px 2px 2px rgba(0,0,0,0.04)!important;
}
[data-testid="stChatInput"] textarea {
    border-radius:8px!important; border:1px solid #ebebeb!important;
    font-family:'Inter',sans-serif!important; font-size:14px!important;
}
[data-testid="stExpander"] {
    background:#ffffff!important; border:1px solid #ebebeb!important;
    border-radius:8px!important;
}
.eyebrow {
    font-family:'JetBrains Mono',monospace;
    font-size:12px; color:#888888; margin-bottom:8px;
}
</style>
""", unsafe_allow_html=True)

# ── session state ────────────────────────────────────────────────────────────
for k, v in {
    "token": None,
    "username": None,
    "role": None,
    "deck": None,
    "current_chapter": 0,
    "current_slide": 0,
    "chat_history": [],
    "progress": {},
    "style_guide": _DEFAULT_STYLE,
    "style_overridden": False,
    "template_mode": True,
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


_BACKEND = os.getenv("BACKEND_URL", "http://localhost:8000")


def _api_login(username: str, password: str) -> dict | None:
    try:
        r = requests.post(
            f"{_BACKEND}/auth/login",
            json={"username": username, "password": password},
            timeout=10,
        )
        if r.status_code == 200:
            return r.json()
        return {"error": r.json().get("detail", "로그인 실패")}
    except requests.exceptions.ConnectionError:
        return {"error": f"백엔드 연결 실패 ({_BACKEND})"}
    except Exception as e:
        return {"error": str(e)}


def _api_verify(token: str) -> bool:
    try:
        r = requests.get(
            f"{_BACKEND}/auth/verify",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        return r.status_code == 200
    except Exception:
        return False


def _render_login():
    st.markdown("""
<style>
.login-wrap {
    display:flex; justify-content:center; align-items:center;
    min-height:80vh;
}
.login-card {
    background:#ffffff; border:1px solid #ebebeb; border-radius:12px;
    padding:48px 40px; width:100%; max-width:400px;
    box-shadow:0px 2px 2px rgba(0,0,0,0.04),0px 8px 16px -4px rgba(0,0,0,0.06);
}
</style>
""", unsafe_allow_html=True)

    grad = "linear-gradient(135deg,#007cf0 0%,#7928ca 50%,#f9cb28 100%)"
    st.markdown(
        f'<div style="height:3px;background:{grad};border-radius:100px;margin-bottom:32px;"></div>',
        unsafe_allow_html=True,
    )

    col_l, col_m, col_r = st.columns([1, 2, 1])
    with col_m:
        st.markdown(
            '<div style="text-align:center;margin-bottom:28px;">'
            '<span style="font-weight:600;font-size:18px;color:#171717;letter-spacing:-0.5px;">Helloworldlabs</span>'
            '<br><span style="font-family:\'JetBrains Mono\',monospace;font-size:11px;color:#888888;">// edu platform</span>'
            '</div>',
            unsafe_allow_html=True,
        )

        username = st.text_input("아이디", placeholder="username", key="login_user")
        password = st.text_input("비밀번호", placeholder="password", type="password", key="login_pass")

        if st.button("로그인", use_container_width=True, type="primary"):
            if not username or not password:
                st.error("아이디와 비밀번호를 입력하세요.")
            else:
                with st.spinner("인증 중..."):
                    result = _api_login(username, password)
                if result and "error" not in result:
                    st.session_state.token    = result["access_token"]
                    st.session_state.username = result["username"]
                    st.session_state.role     = result["role"]
                    st.rerun()
                else:
                    err = result.get("error", "로그인 실패") if result else "서버 오류"
                    st.error(err)

        st.markdown(
            '<p style="font-family:\'JetBrains Mono\',monospace;font-size:10px;'
            'color:#a1a1a1;text-align:center;margin-top:16px;">'
            '// 토큰 인증 · 8h 세션</p>',
            unsafe_allow_html=True,
        )


def get_client():
    key = os.getenv("OPENAI_API_KEY", "")
    if not key:
        st.error("`.env` 파일에 OPENAI_API_KEY가 없습니다.")
        st.stop()
    return OpenAI(api_key=key)


@st.cache_data(show_spinner=False)
def _cached_pptx(deck_json: str) -> bytes:
    return deck_to_pptx(json.loads(deck_json))


def get_tavily():
    if not _TAVILY_AVAILABLE:
        return None
    key = os.getenv("TAVILY_API_KEY", "")
    return TavilyClient(api_key=key) if key else None


def search_topic_context(topic: str, target: str) -> str:
    """Tavily 2쿼리 병렬 실행 → 프롬프트 주입용 컨텍스트 반환."""
    client = get_tavily()
    if not client:
        return ""
    queries = [
        f"{topic} {target} tutorial key concepts",
        f"{topic} best practices examples 2024",
    ]
    snippets = []

    def _fetch(q):
        return client.search(q, max_results=3, search_depth="basic")

    with ThreadPoolExecutor(max_workers=2) as ex:
        futures = {ex.submit(_fetch, q): q for q in queries}
        for f in as_completed(futures):
            try:
                for r in f.result().get("results", []):
                    content = r.get("content", "").strip()
                    if content:
                        snippets.append(f"### {r.get('title','')}\n{content[:600]}")
            except Exception:
                pass

    return "\n\n".join(snippets[:5])


# ── slide HTML renderer ──────────────────────────────────────────────────────
def _e(s: str) -> str:
    return html_lib.escape(str(s))


def render_slide(slide: dict, chapter_label: str, slide_num: int,
                 total_slides: int, course_title: str) -> str:
    stype      = slide.get("slide_type", "concept")
    title      = _e(slide.get("title", ""))
    subtitle   = _e(slide.get("subtitle", ""))
    points     = slide.get("body_points", [])
    code       = slide.get("code_block", "")
    insight    = slide.get("key_insight", "")
    bot_note   = slide.get("bottom_note", "")
    chapter_e  = _e(chapter_label)
    course_e   = _e(course_title)

    grad = "linear-gradient(135deg,#007cf0 0%,#00dfd8 28%,#7928ca 56%,#ff0080 78%,#ff4d4d 90%,#f9cb28 100%)"

    # ── COVER ────────────────────────────────────────────────────────────────
    if stype == "cover":
        points_html = "".join(
            f'<li style="margin-bottom:6px;font-size:13px;color:#4d4d4d;">{_e(p)}</li>'
            for p in points[:5]
        )
        bottom_html = ""
        if bot_note:
            bottom_html = f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:11px;color:#888888;">{_e(bot_note)}</div>'

        return f"""
<div style="width:100%;aspect-ratio:16/9;background:#ffffff;border:1px solid #ebebeb;border-radius:8px;
     position:relative;display:flex;flex-direction:column;overflow:hidden;
     box-shadow:0px 2px 2px rgba(0,0,0,0.04),0px 8px 16px -4px rgba(0,0,0,0.06);
     font-family:'Inter',-apple-system,sans-serif;">

  <!-- gradient accent top -->
  <div style="position:absolute;top:0;left:0;right:0;height:3px;background:{grad};"></div>

  <!-- top bar -->
  <div style="display:flex;justify-content:space-between;align-items:center;
       padding:20px 40px 0 40px;flex-shrink:0;">
    <span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;">{chapter_e}</span>
    <span style="font-weight:600;font-size:13px;color:#171717;letter-spacing:-0.3px;">Helloworldlabs</span>
  </div>

  <!-- main content -->
  <div style="flex:1;display:flex;flex-direction:column;justify-content:center;padding:0 40px 0 40px;">
    <div style="max-width:72%;">
      <div style="font-size:38px;font-weight:600;letter-spacing:-1.6px;line-height:1.1;color:#171717;margin-bottom:12px;">{title}</div>
      <div style="font-size:16px;color:#4d4d4d;line-height:1.5;margin-bottom:20px;">{subtitle}</div>
      {f'<ul style="margin:0;padding-left:18px;list-style:disc;">{points_html}</ul>' if points else ''}
    </div>
  </div>

  <!-- bottom bar -->
  <div style="padding:0 40px 18px 40px;display:flex;justify-content:space-between;align-items:flex-end;flex-shrink:0;">
    {bottom_html}
    <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;margin-left:auto;">
      {slide_num} / {total_slides} &nbsp;·&nbsp; {course_e}
    </div>
  </div>

  <!-- gradient accent bottom-left -->
  <div style="position:absolute;bottom:-60px;right:-60px;width:180px;height:180px;
       background:{grad};border-radius:50%;opacity:0.08;filter:blur(24px);pointer-events:none;"></div>
</div>
"""

    # ── CONCEPT / EXAMPLE (with optional code panel) ─────────────────────────
    has_code = bool(code.strip())
    code_escaped = _e(code)

    points_html = "".join(
        f'<li style="margin-bottom:10px;font-size:14px;color:#4d4d4d;line-height:1.55;">{_e(p)}</li>'
        for p in points
    )

    insight_html = ""
    if insight:
        insight_html = f"""
<div style="background:#fafafa;border:1px solid #ebebeb;border-left:3px solid #171717;
     border-radius:0 6px 6px 0;padding:10px 16px;margin-top:12px;">
  <span style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#888888;">// key insight</span>
  <div style="font-size:13px;color:#171717;line-height:1.5;margin-top:3px;">{_e(insight)}</div>
</div>"""

    bot_note_html = ""
    if bot_note:
        bot_note_html = f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:11px;color:#888888;">{_e(bot_note)}</div>'

    if has_code:
        body_html = f"""
<div style="display:flex;gap:20px;height:100%;">
  <div style="flex:1;display:flex;flex-direction:column;justify-content:flex-start;">
    <ul style="margin:0;padding-left:18px;list-style:disc;">{points_html}</ul>
    {insight_html}
  </div>
  <div style="flex:1;background:#171717;border-radius:8px;padding:16px 20px;overflow:auto;">
    <div style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#ebebeb;white-space:pre-wrap;line-height:1.7;">{code_escaped}</div>
  </div>
</div>"""
    else:
        body_html = f"""
<ul style="margin:0;padding-left:18px;list-style:disc;">{points_html}</ul>
{insight_html}"""

    return f"""
<div style="width:100%;aspect-ratio:16/9;background:#ffffff;border:1px solid #ebebeb;border-radius:8px;
     position:relative;display:flex;flex-direction:column;overflow:hidden;
     box-shadow:0px 2px 2px rgba(0,0,0,0.04),0px 8px 16px -4px rgba(0,0,0,0.06);
     font-family:'Inter',-apple-system,sans-serif;">

  <div style="position:absolute;top:0;left:0;right:0;height:3px;background:{grad};"></div>

  <!-- top bar: chapter + logo -->
  <div style="display:flex;justify-content:space-between;align-items:center;
       padding:18px 40px 0 40px;flex-shrink:0;">
    <span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;">{chapter_e}</span>
    <span style="font-weight:600;font-size:13px;color:#171717;letter-spacing:-0.3px;">Helloworldlabs</span>
  </div>

  <!-- title block: fixed position -->
  <div style="padding:14px 40px 12px 40px;flex-shrink:0;border-bottom:1px solid #ebebeb;">
    <div style="font-size:26px;font-weight:600;letter-spacing:-1.1px;line-height:1.15;color:#171717;">{title}</div>
    <div style="font-size:14px;color:#888888;margin-top:4px;line-height:1.4;">{subtitle}</div>
  </div>

  <!-- body: fills remaining space -->
  <div style="flex:1;padding:16px 40px 12px 40px;overflow:hidden;">
    {body_html}
  </div>

  <!-- bottom bar -->
  <div style="padding:0 40px 14px 40px;display:flex;justify-content:space-between;
       align-items:center;flex-shrink:0;border-top:1px solid #f5f5f5;">
    {bot_note_html}
    <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;margin-left:auto;">
      {slide_num} / {total_slides} &nbsp;·&nbsp; {course_e}
    </div>
  </div>
</div>
"""


# ── quiz slide ───────────────────────────────────────────────────────────────
def render_quiz_slide(slide: dict, chapter_label: str, slide_num: int,
                      total_slides: int, course_title: str) -> str:
    title     = _e(slide.get("title", ""))
    subtitle  = _e(slide.get("subtitle", ""))
    question  = _e(slide.get("quiz_question", ""))
    options   = slide.get("quiz_options", [])
    hint      = _e(slide.get("key_insight", ""))
    bot_note  = _e(slide.get("bottom_note", ""))
    chapter_e = _e(chapter_label)
    course_e  = _e(course_title)
    grad = "linear-gradient(135deg,#007cf0 0%,#00dfd8 28%,#7928ca 56%,#ff0080 78%,#ff4d4d 90%,#f9cb28 100%)"

    opts_html = ""
    labels = ["A", "B", "C", "D"]
    for i, opt in enumerate(options[:4]):
        opts_html += f"""
<div style="background:#fafafa;border:1px solid #ebebeb;border-radius:6px;
     padding:10px 16px;display:flex;align-items:center;gap:12px;">
  <span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#888888;flex-shrink:0;">{labels[i]}</span>
  <span style="font-size:14px;color:#171717;">{_e(opt)}</span>
</div>"""

    hint_html = ""
    if hint:
        hint_html = f"""
<div style="background:#fafafa;border:1px solid #ebebeb;border-left:3px solid #171717;
     border-radius:0 6px 6px 0;padding:10px 16px;">
  <span style="font-family:'JetBrains Mono',monospace;font-size:10px;color:#888888;">// hint</span>
  <div style="font-size:13px;color:#171717;margin-top:3px;">{hint}</div>
</div>"""

    return f"""
<div style="width:100%;aspect-ratio:16/9;background:#ffffff;border:1px solid #ebebeb;border-radius:8px;
     position:relative;display:flex;flex-direction:column;overflow:hidden;
     box-shadow:0px 2px 2px rgba(0,0,0,0.04),0px 8px 16px -4px rgba(0,0,0,0.06);
     font-family:'Inter',-apple-system,sans-serif;">

  <div style="position:absolute;top:0;left:0;right:0;height:3px;background:{grad};"></div>

  <div style="display:flex;justify-content:space-between;align-items:center;padding:18px 40px 0 40px;flex-shrink:0;">
    <span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;">{chapter_e}</span>
    <span style="font-weight:600;font-size:13px;color:#171717;letter-spacing:-0.3px;">Helloworldlabs</span>
  </div>

  <div style="padding:14px 40px 12px 40px;flex-shrink:0;border-bottom:1px solid #ebebeb;">
    <div style="font-size:26px;font-weight:600;letter-spacing:-1.1px;line-height:1.15;color:#171717;">{title}</div>
    <div style="font-size:14px;color:#888888;margin-top:4px;">{subtitle}</div>
  </div>

  <div style="flex:1;padding:16px 40px 12px 40px;display:flex;gap:32px;overflow:hidden;">
    <div style="flex:1.2;">
      <div style="font-size:16px;font-weight:500;color:#171717;line-height:1.5;margin-bottom:16px;">{question}</div>
      {hint_html}
    </div>
    <div style="flex:1;display:flex;flex-direction:column;gap:8px;">{opts_html}</div>
  </div>

  <div style="padding:0 40px 14px 40px;display:flex;justify-content:space-between;align-items:center;flex-shrink:0;border-top:1px solid #f5f5f5;">
    <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;">{bot_note}</div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;margin-left:auto;">
      {slide_num} / {total_slides} &nbsp;·&nbsp; {course_e}
    </div>
  </div>
</div>
"""


# ── summary slide ─────────────────────────────────────────────────────────────
def render_summary_slide(slide: dict, chapter_label: str, slide_num: int,
                         total_slides: int, course_title: str) -> str:
    title     = _e(slide.get("title", ""))
    subtitle  = _e(slide.get("subtitle", ""))
    points    = slide.get("body_points", [])
    bot_note  = _e(slide.get("bottom_note", ""))
    chapter_e = _e(chapter_label)
    course_e  = _e(course_title)
    grad = "linear-gradient(135deg,#007cf0 0%,#00dfd8 28%,#7928ca 56%,#ff0080 78%,#ff4d4d 90%,#f9cb28 100%)"

    cols = [points[i::2] for i in range(2)] if len(points) > 3 else [points, []]
    def col_html(pts):
        return "".join(
            f'<div style="display:flex;align-items:flex-start;gap:10px;margin-bottom:10px;">'
            f'<div style="width:6px;height:6px;background:#171717;border-radius:50%;margin-top:6px;flex-shrink:0;"></div>'
            f'<span style="font-size:14px;color:#4d4d4d;line-height:1.55;">{_e(p)}</span>'
            f'</div>'
            for p in pts
        )

    bot_html = ""
    if bot_note:
        bot_html = f"""
<div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;">// 다음 챕터: {bot_note}</div>"""

    return f"""
<div style="width:100%;aspect-ratio:16/9;background:#ffffff;border:1px solid #ebebeb;border-radius:8px;
     position:relative;display:flex;flex-direction:column;overflow:hidden;
     box-shadow:0px 2px 2px rgba(0,0,0,0.04),0px 8px 16px -4px rgba(0,0,0,0.06);
     font-family:'Inter',-apple-system,sans-serif;">

  <div style="position:absolute;top:0;left:0;right:0;height:3px;background:{grad};"></div>

  <div style="display:flex;justify-content:space-between;align-items:center;padding:18px 40px 0 40px;flex-shrink:0;">
    <span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;">{chapter_e}</span>
    <span style="font-weight:600;font-size:13px;color:#171717;letter-spacing:-0.3px;">Helloworldlabs</span>
  </div>

  <div style="padding:14px 40px 12px 40px;flex-shrink:0;border-bottom:1px solid #ebebeb;">
    <div style="font-size:26px;font-weight:600;letter-spacing:-1.1px;line-height:1.15;color:#171717;">{title}</div>
    <div style="font-size:14px;color:#888888;margin-top:4px;">{subtitle}</div>
  </div>

  <div style="flex:1;padding:16px 40px 12px 40px;display:flex;gap:32px;overflow:hidden;">
    <div style="flex:1;">{col_html(cols[0])}</div>
    <div style="flex:1;">{col_html(cols[1])}</div>
  </div>

  <div style="padding:0 40px 14px 40px;display:flex;justify-content:space-between;
       align-items:center;flex-shrink:0;border-top:1px solid #f5f5f5;">
    {bot_html}
    <div style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;margin-left:auto;">
      {slide_num} / {total_slides} &nbsp;·&nbsp; {course_e}
    </div>
  </div>
</div>
"""


def dispatch_slide(slide, chapter_label, slide_num, total_slides, course_title):
    stype = slide.get("slide_type", "concept")
    if stype == "quiz":
        return render_quiz_slide(slide, chapter_label, slide_num, total_slides, course_title)
    if stype == "summary":
        return render_summary_slide(slide, chapter_label, slide_num, total_slides, course_title)
    return render_slide(slide, chapter_label, slide_num, total_slides, course_title)


# ── prompts ──────────────────────────────────────────────────────────────────
def build_deck_prompt(topic, target, num_chapters, language, style_guide="", research_context=""):
    lang = "Respond entirely in Korean." if language == "한국어" else "Respond entirely in English."
    base_voice = """
## Writing Voice
- Headlines: sentence-case, period-terminated. e.g. "변수는 메모리의 이름표."
- body_points: 3-5 items, parallel structure, each 1-2 sentences max.
- key_insight: one sharp, non-obvious insight engineers appreciate.
- bottom_note: for cover slides — preview what the chapter covers (1 line).
  For summary slides — name the next chapter topic.
  For concept/practice — relevant tip or warning (1 line).
- Mono-voice eyebrows already handled by the app. Keep text content only.
"""
    style_section = f"\n## Uploaded Style Guide\n{style_guide}\n" if style_guide.strip() else ""
    research_section = f"\n## Research Context (use as factual ground truth for slide content)\n{research_context}\n" if research_context.strip() else ""

    slides_per_chapter = 5  # cover + 2 concept + 1 practice/quiz + 1 summary

    return f"""
You are a world-class educational slide deck designer.
{lang}
{base_voice}
{style_section}
{research_section}

Create a {num_chapters}-chapter slide deck for:
- Topic: {topic}
- Target: {target}
- Slides per chapter: {slides_per_chapter} (cover, concept, example, quiz, summary)

Return ONLY valid JSON with this exact structure:
{{
  "course_title": "course title",
  "chapters": [
    {{
      "chapter_id": 1,
      "chapter_label": "// 01 · Short Chapter Name",
      "slides": [
        {{
          "slide_type": "cover",
          "title": "Sentence-case headline.",
          "subtitle": "Supporting line that clarifies the headline.",
          "body_points": ["What you'll learn 1", "What you'll learn 2", "What you'll learn 3"],
          "code_block": "",
          "key_insight": "",
          "bottom_note": "One-line preview of chapter content."
        }},
        {{
          "slide_type": "concept",
          "title": "Core concept headline.",
          "subtitle": "One-line framing.",
          "body_points": ["Point 1 — precise, one sentence.", "Point 2.", "Point 3."],
          "code_block": "",
          "key_insight": "Non-obvious insight here.",
          "bottom_note": "Tip or warning."
        }},
        {{
          "slide_type": "example",
          "title": "Example headline.",
          "subtitle": "What this example demonstrates.",
          "body_points": ["Annotation 1", "Annotation 2", "Annotation 3"],
          "code_block": "# actual runnable code here\\nprint('hello')",
          "key_insight": "What makes this code work.",
          "bottom_note": ""
        }},
        {{
          "slide_type": "quiz",
          "title": "Check: [concept name].",
          "subtitle": "Test your understanding.",
          "quiz_question": "Full question sentence?",
          "quiz_options": ["Option A", "Option B", "Option C", "Option D"],
          "key_insight": "Hint or reasoning clue.",
          "bottom_note": "Answer discussed in next slide."
        }},
        {{
          "slide_type": "summary",
          "title": "이번 챕터 핵심 정리.",
          "subtitle": "오늘 배운 것을 한눈에.",
          "body_points": ["Takeaway 1", "Takeaway 2", "Takeaway 3", "Takeaway 4"],
          "code_block": "",
          "key_insight": "",
          "bottom_note": "Next chapter topic name."
        }}
      ]
    }}
  ]
}}

IMPORTANT: Generate exactly {num_chapters} chapters with exactly {slides_per_chapter} slides each.
Fill every field — no empty strings except where the template shows "".
"""


def build_template_prompt(topic, target, language, style_guide="", research_context=""):
    """Single-chapter, all-5-slide-types template for design review."""
    lang = "Respond entirely in Korean." if language == "한국어" else "Respond entirely in English."
    base_voice = """
## Writing Voice
- Headlines: sentence-case, period-terminated.
- body_points: 3-5 items, parallel, each 1-2 sentences max.
- key_insight: one sharp, non-obvious insight.
- bottom_note: one tight line (tip, warning, or preview).
"""
    style_section = f"\n## Uploaded Style Guide\n{style_guide}\n" if style_guide.strip() else ""
    research_section = f"\n## Research Context (use as factual ground truth for slide content)\n{research_context}\n" if research_context.strip() else ""

    return f"""
You are a world-class educational slide deck designer.
{lang}
{base_voice}
{style_section}
{research_section}

Generate a SINGLE representative chapter (5 slides, one of each type) for design review.
Topic: {topic} | Target: {target}

Return ONLY valid JSON:
{{
  "course_title": "course title",
  "chapters": [
    {{
      "chapter_id": 1,
      "chapter_label": "// 01 · Chapter Name",
      "slides": [
        {{
          "slide_type": "cover",
          "title": "Sentence-case headline.",
          "subtitle": "Supporting sub-headline that clarifies.",
          "body_points": ["Preview point 1", "Preview point 2", "Preview point 3"],
          "code_block": "",
          "key_insight": "",
          "bottom_note": "One-line preview of chapter content."
        }},
        {{
          "slide_type": "concept",
          "title": "Core concept headline.",
          "subtitle": "One-line framing.",
          "body_points": ["Point 1 — precise, one sentence.", "Point 2.", "Point 3.", "Point 4."],
          "code_block": "",
          "key_insight": "Non-obvious, sharp insight for engineers.",
          "bottom_note": "Relevant tip or warning."
        }},
        {{
          "slide_type": "example",
          "title": "Example headline.",
          "subtitle": "What this example demonstrates.",
          "body_points": ["Code annotation 1.", "Code annotation 2.", "Code annotation 3."],
          "code_block": "# 3-8 lines of realistic, runnable code\\nprint('example')",
          "key_insight": "What makes this code work or why it matters.",
          "bottom_note": "Common mistake to avoid."
        }},
        {{
          "slide_type": "quiz",
          "title": "Check: concept name.",
          "subtitle": "Test your understanding.",
          "quiz_question": "Full question sentence ending with ?",
          "quiz_options": ["Option A", "Option B", "Option C", "Option D"],
          "key_insight": "Hint or reasoning clue.",
          "bottom_note": "Answer discussed in the next session."
        }},
        {{
          "slide_type": "summary",
          "title": "핵심 정리.",
          "subtitle": "오늘 배운 것을 한눈에.",
          "body_points": ["Takeaway 1", "Takeaway 2", "Takeaway 3", "Takeaway 4", "Takeaway 5"],
          "code_block": "",
          "key_insight": "",
          "bottom_note": "Next chapter topic name."
        }}
      ]
    }}
  ]
}}

Fill every field richly — this is a design stress-test. No placeholder text.
"""


def build_agent_prompt(deck, language):
    lang = "Always respond in Korean." if language == "한국어" else "Always respond in English."
    return f"""You are an expert AI learning assistant (학습 조교 에이전트).
{lang}

## Deck Context
{json.dumps(deck, ensure_ascii=False, indent=2)}

## ReAct Process
1. Thought: What does the student need?
2. Search: Which chapter/slide is most relevant?
3. Act: EXPLAIN / QUIZ / GUIDE / CLARIFY
4. Observe: End with a follow-up check-in.

Rules: Transform content, don't copy-paste. Use concrete examples. Max 300 words per response.
"""


# ── validation ────────────────────────────────────────────────────────────────
_PLACEHOLDER_TOKENS = {
    "option a", "option b", "option c", "option d",
    "takeaway 1", "takeaway 2", "takeaway 3",
    "point 1", "point 2", "point 3",
    "preview point 1", "preview point 2",
    "code annotation 1", "code annotation 2",
    "full question sentence ending with ?",
    "full question sentence?",
    "next chapter topic name.",
    "answer discussed in the next session.",
    "# actual runnable code here",
    "print('hello')", "print('example')",
}
_PH_PATTERN = re.compile(
    "|".join(re.escape(t) for t in _PLACEHOLDER_TOKENS if len(t) > 10),
    re.IGNORECASE,
)

_REQUIRED_FIELDS = {
    "cover":   ["title", "subtitle", "body_points"],
    "concept": ["title", "subtitle", "body_points", "key_insight"],
    "example": ["title", "subtitle", "body_points", "code_block", "key_insight"],
    "quiz":    ["title", "subtitle", "quiz_question", "quiz_options"],
    "summary": ["title", "subtitle", "body_points"],
}


def validate_deck(deck: dict) -> dict:
    issues, warnings = [], []
    total_slides = 0
    filled_fields = 0
    total_fields = 0

    for ci, ch in enumerate(deck.get("chapters", [])):
        label = ch.get("chapter_label", f"Ch{ci+1}")
        for si, sl in enumerate(ch.get("slides", [])):
            total_slides += 1
            stype = sl.get("slide_type", "concept")
            req = _REQUIRED_FIELDS.get(stype, _REQUIRED_FIELDS["concept"])

            for field in req:
                total_fields += 1
                val = sl.get(field, "")
                if isinstance(val, list):
                    val_str = " ".join(val).lower()
                    empty = len(val) == 0
                else:
                    val_str = str(val).lower().strip()
                    empty = not val_str

                if empty:
                    issues.append(f"{label} · 슬라이드{si+1} · `{field}` 비어있음")
                elif val_str in _PLACEHOLDER_TOKENS or _PH_PATTERN.search(val_str):
                    warnings.append(f"{label} · 슬라이드{si+1} · `{field}` 플레이스홀더 감지")
                else:
                    filled_fields += 1

            # type-specific checks
            if stype == "quiz":
                opts = sl.get("quiz_options", [])
                if len(opts) < 4:
                    issues.append(f"{label} · 슬라이드{si+1} · quiz_options {len(opts)}개 (4개 필요)")
                if not sl.get("quiz_question", "").strip():
                    issues.append(f"{label} · 슬라이드{si+1} · quiz_question 없음")
            if stype == "example" and not sl.get("code_block", "").strip():
                warnings.append(f"{label} · 슬라이드{si+1} · example 슬라이드 code_block 없음")
            if stype in ("concept", "example") and len(sl.get("body_points", [])) < 3:
                warnings.append(f"{label} · 슬라이드{si+1} · body_points {len(sl.get('body_points',[]))}개 (3개+ 권장)")

    fill_rate = round(filled_fields / total_fields * 100) if total_fields else 0
    score = max(0, fill_rate - len(issues) * 5 - len(warnings) * 2)

    return {
        "passed": len(issues) == 0,
        "score": score,
        "fill_rate": fill_rate,
        "total_slides": total_slides,
        "issues": issues,
        "warnings": warnings,
    }


def _show_validation(result: dict, metrics: dict):
    """검증 결과 + 생성 메트릭 expander 렌더링."""
    score = result["score"]
    color = "#171717" if score >= 80 else ("#f9cb28" if score >= 60 else "#ee0000")
    passed_icon = "✓" if result["passed"] else "✗"

    with st.expander(f"{passed_icon} 품질 검증 · 점수 {score}/100  ·  슬라이드 {result['total_slides']}장", expanded=not result["passed"]):
        # score bar
        st.markdown(
            f'<div style="background:#ebebeb;border-radius:100px;height:6px;margin-bottom:12px;">'
            f'<div style="width:{score}%;background:{color};height:6px;border-radius:100px;"></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # metrics row
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("필드 완성도", f"{result['fill_rate']}%")
        m2.metric("리서치 시간", f"{metrics.get('research_s', 0):.1f}s")
        m3.metric("생성 시간", f"{metrics.get('gen_s', 0):.1f}s")
        tok = metrics.get("tokens", {})
        m4.metric("토큰 사용", f"{tok.get('total_tokens', 0):,}")

        if metrics.get("research_found"):
            st.markdown(
                f'<p style="font-family:\'JetBrains Mono\',monospace;font-size:10px;color:#888888;">'
                f'// Tavily 리서치 {metrics["research_found"]}개 결과 주입됨</p>',
                unsafe_allow_html=True,
            )

        if result["issues"]:
            st.markdown("**오류** (필수 수정)")
            for iss in result["issues"]:
                st.markdown(f'<p style="color:#ee0000;font-size:13px;margin:2px 0;">✗ {iss}</p>', unsafe_allow_html=True)
        if result["warnings"]:
            st.markdown("**경고**")
            for w in result["warnings"]:
                st.markdown(f'<p style="color:#888888;font-size:13px;margin:2px 0;">△ {w}</p>', unsafe_allow_html=True)
        if result["passed"] and not result["warnings"]:
            st.success("모든 필드 정상 · 플레이스홀더 없음")


# ── generation ───────────────────────────────────────────────────────────────
def generate_template(topic, target, language, style_guide=""):
    client = get_client()
    t0 = time.time()
    with st.spinner("🔍 주제 리서치 중..."):
        research = search_topic_context(topic, target)
    research_s = time.time() - t0

    prompt = build_template_prompt(topic, target, language, style_guide, research)
    t1 = time.time()
    raw = ""
    status = st.empty()
    stream = client.chat.completions.create(
        model="gpt-4.1",
        max_tokens=4000,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content or ""
        raw += delta
        status.markdown(
            f'<p style="font-family:\'JetBrains Mono\',monospace;font-size:11px;color:#888888;">'
            f'// 생성 중... {len(raw):,}자</p>',
            unsafe_allow_html=True,
        )
    status.empty()
    gen_s = time.time() - t1

    try:
        deck = json.loads(raw.strip())
    except json.JSONDecodeError as e:
        st.error(f"JSON 파싱 실패: {e}\n\n{raw[:400]}")
        return None

    metrics = {
        "research_s": round(research_s, 2),
        "gen_s": round(gen_s, 2),
        "tokens": {"total_tokens": len(raw) // 4},  # stream — 근사치
        "research_found": len(research.split("###")) - 1 if research else 0,
    }
    validation = validate_deck(deck)
    _show_validation(validation, metrics)
    deck["_validation"] = validation
    deck["_metrics"] = metrics
    return deck


def generate_deck(topic, target, num_chapters, language, style_guide=""):
    client = get_client()
    t0 = time.time()
    with st.spinner("🔍 주제 리서치 중..."):
        research = search_topic_context(topic, target)
    research_s = time.time() - t0

    prompt = build_deck_prompt(topic, target, num_chapters, language, style_guide, research)
    t1 = time.time()
    raw = ""
    status = st.empty()
    stream = client.chat.completions.create(
        model="gpt-4.1",
        max_tokens=10000,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content or ""
        raw += delta
        status.markdown(
            f'<p style="font-family:\'JetBrains Mono\',monospace;font-size:11px;color:#888888;">'
            f'// 생성 중... {len(raw):,}자</p>',
            unsafe_allow_html=True,
        )
    status.empty()
    gen_s = time.time() - t1

    raw = re.sub(r"^```json\s*", "", raw.strip())
    raw = re.sub(r"\s*```$", "", raw)
    try:
        deck = json.loads(raw)
    except json.JSONDecodeError as e:
        st.error(f"JSON 파싱 실패: {e}\n\n{raw[:400]}")
        return None

    metrics = {
        "research_s": round(research_s, 2),
        "gen_s": round(gen_s, 2),
        "tokens": {"total_tokens": len(raw) // 4},  # stream — 근사치
        "research_found": len(research.split("###")) - 1 if research else 0,
    }
    validation = validate_deck(deck)
    _show_validation(validation, metrics)
    deck["_validation"] = validation
    deck["_metrics"] = metrics
    return deck


# ── helpers ──────────────────────────────────────────────────────────────────
def all_slides(deck):
    """Flat list of (chapter_idx, slide_idx, slide, chapter_label)."""
    result = []
    for ci, ch in enumerate(deck.get("chapters", [])):
        for si, sl in enumerate(ch.get("slides", [])):
            result.append((ci, si, sl, ch.get("chapter_label", "")))
    return result


def flat_idx(deck, chapter_idx, slide_idx):
    n = 0
    for ci, ch in enumerate(deck.get("chapters", [])):
        if ci == chapter_idx:
            return n + slide_idx + 1
        n += len(ch.get("slides", []))
    return 1


# ── auth gate ────────────────────────────────────────────────────────────────
if not st.session_state.token or not _api_verify(st.session_state.token):
    st.session_state.token    = None
    st.session_state.username = None
    st.session_state.role     = None
    _render_login()
    st.stop()

# ── sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    # ── Logo ──────────────────────────────────────────────────────────────────
    st.markdown(
        '<div style="padding:16px 0 12px 0;border-bottom:1px solid #ebebeb;">'
        '<span style="font-weight:600;font-size:15px;color:#171717;letter-spacing:-0.5px;">Helloworldlabs</span>'
        '<span style="font-family:\'JetBrains Mono\',monospace;font-size:10px;'
        'color:#888888;margin-left:8px;">// edu</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    # ── User info + logout ────────────────────────────────────────────────────
    uname = st.session_state.username or ""
    role  = st.session_state.role or ""
    col_u, col_lo = st.columns([7, 3])
    with col_u:
        st.markdown(
            f'<p style="font-family:\'JetBrains Mono\',monospace;font-size:10px;'
            f'color:#888888;margin:10px 0 2px 0;">// {uname} · {role}</p>',
            unsafe_allow_html=True,
        )
    with col_lo:
        if st.button("로그아웃", key="logout"):
            st.session_state.token    = None
            st.session_state.username = None
            st.session_state.role     = None
            st.session_state.deck     = None
            st.rerun()

    # ── Style guide ───────────────────────────────────────────────────────────
    # status pill
    if st.session_state.style_overridden:
        st.markdown(
            '<div style="background:#fafafa;border:1px solid #ebebeb;border-radius:6px;'
            'padding:5px 10px;margin:14px 0 6px 0;display:flex;justify-content:space-between;align-items:center;">'
            '<span style="font-family:\'JetBrains Mono\',monospace;font-size:10px;color:#4d4d4d;">// 커스텀 가이드 적용됨</span>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.button("기본값으로 초기화", use_container_width=True):
            st.session_state.style_guide = _DEFAULT_STYLE
            st.session_state.style_overridden = False
            st.rerun()
    else:
        st.markdown(
            '<div style="background:#fafafa;border:1px solid #ebebeb;border-radius:6px;'
            'padding:5px 10px;margin:14px 0 6px 0;">'
            '<span style="font-family:\'JetBrains Mono\',monospace;font-size:10px;color:#888888;">// 스타일: Vercel 기본값</span>'
            '</div>',
            unsafe_allow_html=True,
        )

    uploaded = st.file_uploader(
        "스타일 가이드 교체 (.md)",
        type=["md"],
        help="업로드하면 기본 Vercel 가이드를 덮어씁니다.",
    )
    if uploaded:
        st.session_state.style_guide = uploaded.read().decode("utf-8")
        st.session_state.style_overridden = True
        st.rerun()

    # ── Deck settings ─────────────────────────────────────────────────────────
    st.markdown(
        '<p style="font-family:\'JetBrains Mono\',monospace;font-size:11px;'
        'color:#888888;margin:14px 0 6px 0;">// 덱 설정</p>',
        unsafe_allow_html=True,
    )
    topic    = st.text_input("주제", placeholder="예: Python 기초", label_visibility="collapsed")
    st.markdown(
        '<p style="font-size:11px;color:#888888;margin:-8px 0 4px 2px;">주제</p>',
        unsafe_allow_html=True,
    )
    target   = st.selectbox("타겟", ["입문자", "초급자", "중급자", "실무자", "대학생"],
                             label_visibility="collapsed")
    st.markdown(
        '<p style="font-size:11px;color:#888888;margin:-8px 0 4px 2px;">타겟</p>',
        unsafe_allow_html=True,
    )
    language = st.radio("언어", ["한국어", "English"], horizontal=True,
                        label_visibility="collapsed")

    # ── Mode + Generate ───────────────────────────────────────────────────────
    st.markdown(
        '<div style="border-top:1px solid #ebebeb;margin:10px 0 10px 0;"></div>',
        unsafe_allow_html=True,
    )

    mode_col1, mode_col2 = st.columns([7, 3])
    with mode_col1:
        mode_txt = "디자인 검토 모드" if st.session_state.template_mode else "전체 덱 생성 모드"
        st.markdown(
            f'<p style="font-family:\'JetBrains Mono\',monospace;font-size:10px;'
            f'color:#888888;margin:6px 0 4px 0;">// {mode_txt}</p>',
            unsafe_allow_html=True,
        )
    with mode_col2:
        toggle_txt = "전환 →" if st.session_state.template_mode else "← 돌아가기"
        if st.button(toggle_txt, key="mode_toggle"):
            st.session_state.template_mode = not st.session_state.template_mode
            st.rerun()

    if st.session_state.template_mode:
        if st.button("템플릿 생성", use_container_width=True,
                     type="primary", disabled=not topic):
            deck = generate_template(topic, target, language,
                                     st.session_state.style_guide)
            if deck:
                deck["_meta"] = {"topic": topic, "target": target,
                                 "language": language, "is_template": True}
                st.session_state.deck            = deck
                st.session_state.current_chapter = 0
                st.session_state.current_slide   = 0
                st.session_state.chat_history     = []
                st.session_state.progress         = {}
                st.rerun()
        st.markdown(
            '<p style="font-family:\'JetBrains Mono\',monospace;font-size:10px;'
            'color:#888888;margin:4px 0 0 0;">5타입 × 1장</p>',
            unsafe_allow_html=True,
        )
    else:
        num_chapters = st.slider("챕터 수", 2, 10, 4, label_visibility="collapsed")
        st.markdown(
            '<p style="font-size:11px;color:#888888;margin:-8px 0 6px 2px;">챕터 수</p>',
            unsafe_allow_html=True,
        )
        if st.button("전체 덱 생성", use_container_width=True,
                     type="primary", disabled=not topic):
            deck = generate_deck(topic, target, num_chapters, language,
                                 st.session_state.style_guide)
            if deck:
                deck["_meta"] = {"topic": topic, "target": target,
                                 "language": language, "is_template": False}
                st.session_state.deck            = deck
                st.session_state.current_chapter = 0
                st.session_state.current_slide   = 0
                st.session_state.chat_history     = []
                st.session_state.progress         = {}
                st.rerun()

    # ── Navigation (deck loaded) ───────────────────────────────────────────────
    if st.session_state.deck:
        st.markdown(
            '<div style="border-top:1px solid #ebebeb;margin:12px 0 8px 0;"></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<p style="font-family:\'JetBrains Mono\',monospace;font-size:11px;'
            'color:#888888;margin:0 0 6px 0;">// 목차</p>',
            unsafe_allow_html=True,
        )
        chapters = st.session_state.deck.get("chapters", [])
        for ci, ch in enumerate(chapters):
            label     = ch.get("chapter_label", f"챕터 {ci+1}").replace("// ", "")
            n_slides  = len(ch.get("slides", []))
            done      = sum(1 for si in range(n_slides)
                            if st.session_state.progress.get((ci, si), False))
            is_active = ci == st.session_state.current_chapter
            icon      = "✓" if done == n_slides else str(ci + 1)
            btn_style = "primary" if is_active else "secondary"
            if st.button(f"{icon}. {label[:24]}", key=f"ch_{ci}",
                         use_container_width=True):
                st.session_state.current_chapter = ci
                st.session_state.current_slide   = 0
                st.rerun()

        total_slides = sum(len(c.get("slides", [])) for c in chapters)
        done_total   = sum(1 for v in st.session_state.progress.values() if v)
        st.progress(done_total / total_slides if total_slides else 0)
        st.caption(f"{done_total} / {total_slides} 완료")

        if st.button("초기화", use_container_width=True):
            st.session_state.deck         = None
            st.session_state.chat_history = []
            st.session_state.progress     = {}
            st.rerun()


# ── main ─────────────────────────────────────────────────────────────────────
if st.session_state.deck is None:
    st.markdown('<p class="eyebrow">// 마스터 에이전트 아키텍트</p>', unsafe_allow_html=True)
    st.title("16:9 슬라이드 덱 생성기.")
    st.markdown(
        '<p style="font-size:18px;color:#4d4d4d;line-height:28px;margin-bottom:28px;">'
        "주제와 타겟을 입력하면 Vercel 디자인 시스템 기반의 프레젠테이션 슬라이드를 자동 생성합니다."
        "</p>",
        unsafe_allow_html=True,
    )
    st.markdown("""
| 기능 | 설명 |
|------|------|
| **16:9 슬라이드** | Cover · Concept · Example · Quiz · Summary 5-슬라이드 구조 |
| **일관된 레이아웃** | 챕터명·제목·부제목 매 슬라이드 동일 위치 고정 |
| **밀도 있는 하단** | Key Insight · Bottom Note 항상 하단 채움 |
| **스타일 가이드** | `.md` 파일 업로드 → 글쓰기 스타일 자동 반영 |
| **AI 학습 조교** | ReAct 에이전트 내장, 슬라이드 기반 Q&A |
""")
    st.markdown("""
<div style="background:#ffffff;border:1px solid #ebebeb;border-radius:8px;padding:20px 28px;
     box-shadow:0px 1px 1px rgba(0,0,0,0.02),0px 2px 2px rgba(0,0,0,0.04);margin-top:16px;">
  <p style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#888888;margin-bottom:12px;">// 작업 흐름</p>
  <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
    <span style="background:#171717;color:#fff;border-radius:100px;padding:4px 14px;font-size:13px;font-weight:500;">1. 템플릿 생성</span>
    <span style="color:#888;font-size:14px;">→</span>
    <span style="background:#fafafa;border:1px solid #ebebeb;border-radius:100px;padding:4px 14px;font-size:13px;color:#4d4d4d;">2. 디자인 수정</span>
    <span style="color:#888;font-size:14px;">→</span>
    <span style="background:#fafafa;border:1px solid #ebebeb;border-radius:100px;padding:4px 14px;font-size:13px;color:#888888;">3. 전체 덱 생성 (예정)</span>
  </div>
</div>
""", unsafe_allow_html=True)
else:
    deck     = st.session_state.deck
    meta     = deck.get("_meta", {})
    chapters = deck.get("chapters", [])
    ci       = max(0, min(st.session_state.current_chapter, len(chapters) - 1))
    chapter  = chapters[ci]
    slides   = chapter.get("slides", [])
    si       = max(0, min(st.session_state.current_slide, len(slides) - 1))
    slide    = slides[si]

    total_slides_all = sum(len(c.get("slides", [])) for c in chapters)
    fn = flat_idx(deck, ci, si)

    # ── header row ────────────────────────────────────────────────────────────
    col_title, col_nav = st.columns([7, 3])
    with col_title:
        st.markdown(
            f'<p class="eyebrow">{_e(chapter.get("chapter_label",""))}</p>',
            unsafe_allow_html=True,
        )
        st.markdown(
            f'<span style="font-size:13px;color:#888888;">'
            f'슬라이드 {si+1}/{len(slides)} &nbsp;·&nbsp; 전체 {fn}/{total_slides_all}'
            f'</span>',
            unsafe_allow_html=True,
        )
    with col_nav:
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("⬅ 이전"):
                if si > 0:
                    st.session_state.current_slide = si - 1
                elif ci > 0:
                    st.session_state.current_chapter = ci - 1
                    st.session_state.current_slide = len(chapters[ci - 1].get("slides", [])) - 1
                st.rerun()
        with c2:
            if st.button("완료 ✓"):
                st.session_state.progress[(ci, si)] = True
                st.rerun()
        with c3:
            if st.button("다음 ➡"):
                if si < len(slides) - 1:
                    st.session_state.current_slide = si + 1
                elif ci < len(chapters) - 1:
                    st.session_state.current_chapter = ci + 1
                    st.session_state.current_slide = 0
                st.rerun()

    st.markdown("", unsafe_allow_html=True)

    # ── slide render ──────────────────────────────────────────────────────────
    html_str = dispatch_slide(
        slide,
        chapter.get("chapter_label", ""),
        fn, total_slides_all,
        deck.get("course_title", ""),
    )
    st.markdown(html_str, unsafe_allow_html=True)

    # ── slide strip (chapter thumbnails) ─────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    strip_cols = st.columns(len(slides))
    for idx, (col, sl) in enumerate(zip(strip_cols, slides)):
        with col:
            done = st.session_state.progress.get((ci, idx), False)
            active = idx == si
            bg = "#171717" if active else ("#f5f5f5" if done else "#ffffff")
            fg = "#ffffff" if active else "#888888"
            border = "#171717" if active else "#ebebeb"
            label = sl.get("slide_type", "")
            if st.button(
                f"{'✓ ' if done else ''}{label}",
                key=f"strip_{ci}_{idx}",
                use_container_width=True,
            ):
                st.session_state.current_slide = idx
                st.rerun()

    # ── PPTX export ───────────────────────────────────────────────────────────
    st.divider()
    col_dl, col_info = st.columns([2, 5])
    with col_dl:
        pptx_bytes = _cached_pptx(json.dumps(
            {k: v for k, v in deck.items() if not k.startswith("_")},
            ensure_ascii=False, sort_keys=True,
        ))
        filename = f"{deck.get('course_title','deck').replace(' ','_')}.pptx"
        st.download_button(
            label="PPTX 다운로드",
            data=pptx_bytes,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            use_container_width=True,
            type="primary",
        )
    with col_info:
        total_slides_dl = sum(len(c.get("slides", [])) for c in chapters)
        st.markdown(
            f'<p style="font-family:\'JetBrains Mono\',monospace;font-size:11px;color:#888888;'
            f'margin-top:10px;">{total_slides_dl}장 · 16:9 widescreen · Inter + JetBrains Mono</p>',
            unsafe_allow_html=True,
        )

    # ── AI agent chat ─────────────────────────────────────────────────────────
    st.divider()
    st.markdown('<p class="eyebrow">// AI 학습 조교</p>', unsafe_allow_html=True)

    chat_box = st.container(height=360)
    with chat_box:
        if not st.session_state.chat_history:
            with st.chat_message("assistant"):
                lang = meta.get("language", "한국어")
                msg = (f"안녕하세요! **{deck.get('course_title','')}** 학습 조교입니다. "
                       "슬라이드 내용에 대해 질문하세요.")
                st.markdown(msg)
        else:
            for m in st.session_state.chat_history:
                with st.chat_message(m["role"]):
                    st.markdown(m["content"])

    user_input = st.chat_input("슬라이드 내용에 대해 질문하세요...")
    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        client = get_client()
        lang   = meta.get("language", "한국어")
        sysprompt = build_agent_prompt(deck, lang)
        msgs = [{"role": "system", "content": sysprompt}] + [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.chat_history
        ]
        with st.spinner("추론 중..."):
            resp = client.chat.completions.create(
                model="gpt-4.1", max_tokens=1200, messages=msgs
            )
        reply = resp.choices[0].message.content
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()
