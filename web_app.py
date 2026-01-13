import streamlit as st
from streamlit_lottie import st_lottie
import requests
import sqlite3
import ollama
import random
import os


# -------------------- CONFIG --------------------
MODEL_NAME = "qwen2.5:7b"
st.set_page_config(page_title="BookMate: AI", page_icon="🤖", layout="wide", initial_sidebar_state="expanded")



LIBRARY_TIMINGS = "Monday–Friday: 8AM–8PM | Saturday: 9AM–5PM | Sunday: Closed"
BORROW_RULES = "You can borrow a maximum of 5 books for 14 days. Late fee is $0.50 per day."
# Basic library info - update as needed 
LIBRARY_NAME = "BookMate: AI Library"
LIBRARY_LOCATION = "Main Library Building, 100 Library Lane (update in code)"
LIBRARY_DESCRIPTION = "A bright, welcoming space with tall shelves, comfy seating, dedicated study nooks, and natural light."
LIBRARY_FLOORS = 3

# -------------------- DATABASE HELPERS --------------------
def get_all_books():
    try:
        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute("SELECT title, author, genre FROM books")
        books = cursor.fetchall()
        conn.close()
        return books
    except:
        return []

def count_books():
    return len(get_all_books())

def get_books_by_genre(genre):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT title, author FROM books WHERE LOWER(genre)=?",
        (genre.lower(),)
    )
    results = cursor.fetchall()
    conn.close()
    return results

def is_book_available(title_query):
    for title, _, _ in get_all_books():
        if title_query.lower() in title.lower():
            return True, title
    return False, None

# -------------------- CHAT PERSISTENCE HELPERS --------------------
def init_chat_db(db_path="library.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            ts TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def save_chat_message(role, content, db_path="library.db"):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO chat_history (role, content) VALUES (?, ?)", (role, content))
        conn.commit()
        conn.close()
    except Exception:
        pass


def load_chat_messages(limit=20, offset=0, search=None, db_path="library.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    if search:
        sql = "SELECT role, content, ts FROM chat_history WHERE content LIKE ? ORDER BY id DESC LIMIT ? OFFSET ?"
        cursor.execute(sql, (f"%{search}%", limit, offset))
    else:
        sql = "SELECT role, content, ts FROM chat_history ORDER BY id DESC LIMIT ? OFFSET ?"
        cursor.execute(sql, (limit, offset))
    rows = cursor.fetchall()
    conn.close()
    return rows


def count_chat_messages(search=None, db_path="library.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    if search:
        cursor.execute("SELECT COUNT(*) FROM chat_history WHERE content LIKE ?", (f"%{search}%",))
    else:
        cursor.execute("SELECT COUNT(*) FROM chat_history")
    count = cursor.fetchone()[0]
    conn.close()
    return count


def clear_chat_history(db_path="library.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM chat_history")
    conn.commit()
    conn.close()

# ensure chat table exists and load recent messages into session state

init_chat_db()

# -------------------- AVATAR --------------------
from avatar_component import show_avatar

# Display avatar at the top
show_avatar()

# -------------------- SIDEBAR --------------------
st.sidebar.title("🔍 Library Catalog")
books = get_all_books()

# --- Chat history in Sidebar ---
st.sidebar.subheader("💬 Chat History")
# pagination & search state
if "chat_page" not in st.session_state:
    st.session_state.chat_page = 0
if "chat_page_size" not in st.session_state:
    st.session_state.chat_page_size = 10
if "chat_search" not in st.session_state:
    st.session_state.chat_search = ""

# Search controls
def _sync_search_from_sidebar():
    st.session_state.chat_search = st.session_state.get("chat_search_sidebar", "")

st.sidebar.text_input("Search messages", key="chat_search_sidebar", placeholder="Search chat text...", on_change=_sync_search_from_sidebar)


# compute pagination
total_msgs = count_chat_messages(st.session_state.chat_search)
page_size = st.session_state.chat_page_size
total_pages = max(1, (total_msgs + page_size - 1) // page_size)
if st.session_state.chat_page >= total_pages:
    st.session_state.chat_page = max(0, total_pages - 1)

# Navigation controls removed (user requested). Show static page indicator instead.
st.sidebar.markdown(f"Page {st.session_state.chat_page + 1} / {total_pages}")

# load messages for the page
offset = st.session_state.chat_page * page_size
msgs = load_chat_messages(limit=page_size, offset=offset, search=st.session_state.chat_search)

if msgs:
    # Only show the latest user and bot message
    latest_user = next((c for r, c, t in msgs if r == "user"), None)
    latest_bot = next((c for r, c, t in msgs if r == "assistant"), None)
    st.markdown('<div class="sidebar-history">', unsafe_allow_html=True)
    if latest_user:
        st.markdown(f"<div class='chat-user'><strong>You:</strong> {latest_user}</div>", unsafe_allow_html=True)
    if latest_bot:
        st.markdown(f"<div class='chat-assistant'><strong>Bot:</strong> {latest_bot}</div>", unsafe_allow_html=True)
        show_avatar(text=latest_bot)
    st.markdown('</div>', unsafe_allow_html=True)
else:
    st.sidebar.info("No messages found.")

if st.sidebar.button("Clear chat history"):
    clear_chat_history()
    st.session_state.messages = []
    st.session_state.awaiting_summary = False


if books:
    genres = sorted(set(book[2] for book in books))
    selected_genre = st.sidebar.selectbox("Filter by Genre:", ["All"] + genres)

    st.sidebar.subheader("📚 Books")
    for title, author, genre in books:
        if selected_genre == "All" or genre == selected_genre:
            st.sidebar.write(f"📖 **{title}** by {author}")
else:
    st.sidebar.warning("Library database not found.")

# -------------------- THEME & MAIN UI --------------------
# Theme selector (Light/Dark)
if "theme" not in st.session_state:
    st.session_state.theme = "Light (Creme & Olive)"

with st.sidebar:
    st.markdown("### 🎨 Theme")
    theme_choice = st.selectbox(
        "Choose theme:",
        ["Light (Creme & Olive)", "Dark (Olive & Creme)"],
        index=0 if st.session_state.get("theme", "Light (Creme & Olive)").startswith("Light") else 1,
    )
    st.session_state.theme = theme_choice
    # Toggle: Use Ollama for general/fallback questions (may use model quota)
    st.sidebar.checkbox("Use Ollama fallback for general questions (may use model quota)", key="use_ollama", value=False)


def _get_css(theme):
    if theme.startswith("Light"):
        olive = "#556B2F"
        olive_dark = "#3b4d20"
        creme = "#f5f1e6"
        bg = creme
        text = "#222222"
        card = "#ffffff"
    else:
        olive = "#9fbf6b"
        olive_dark = "#274016"
        creme = "#e9e3cf"
        bg = "#1b2b12"
        text = "#f9f6ef"
        card = "#24311a"

    return f"""
    <style>
    :root {{
        --olive: {olive};
        --olive-dark: {olive_dark};
        --creme: {creme};
        --bg: {bg};
        --text: {text};
        --card: {card};
    }}
    .stApp {{
        background-color: var(--bg);
        color: var(--text);
        font-family: "Helvetica Neue", Arial, sans-serif;
    }}
    /* Header */
    .bookmate-header h1 {{
        color: var(--olive);
        margin: 0;
        padding: 6px 0;
        font-size: 2rem;
    }}
    .bookmate-punch {{
        color: var(--olive);
        margin: 0 0 10px 0;
        font-style: italic;
        opacity: 0.95;
    }}

    /* Featured heading */
    .featured-heading {{
        color: var(--olive);
        font-weight: 800;
        font-size: 1.25rem;
        margin-bottom: 8px;
    }}

    /* Layout spacing */
    .block-container {{ padding-top: 3.5rem; padding-left: 1rem; padding-right:1rem; }}
    .bookmate-header {{ max-width: 960px; margin-left: auto; margin-right: auto; padding-top: 1rem; padding-bottom: 0.5rem; margin-top: 8px; }}
    .bookmate-header h1 {{ font-size: 1.9rem; word-break: break-word; }}
    .bookmate-punch {{ margin-top: 0.25rem; font-size: 1rem; }}
    .stMarkdown p {{ margin: 0; }}

    /* Sidebar theming — force the sidebar root and overlays to match the page background */
    /* Target the sidebar root, overlay, aside/section variants, complementary roles, and common Streamlit wrapper classes */
    html body div[data-testid="stAppViewContainer"] div[data-testid="stSidebar"],
    div[data-testid="stSidebar"], .stSidebar, aside[aria-label*="Sidebar"], section[aria-label*="Sidebar"],
    div[role="complementary"], div[role="complementary"] > div, div[role="complementary"] * ,
    div[data-testid="stSidebar"] > div, div[data-testid="stSidebar"] .css-1y4p8pa, .stSidebar .css-1y4p8pa,
    div[data-testid="stSidebar"] .css-1d391kg, div[data-testid="stSidebar"] .css-1aumxhk, div[data-testid="stSidebar"] .css-18e3th9, div[data-testid="stSidebar"] .css-1lcbmhc,
    div[class*="sidebar"][style], div[class*="stSidebar"][style], div[class*="overlay"], .overlay, div[class*="stSidebarOverlay"] {{
        background-color: var(--bg) !important;
        background-image: none !important;
        color: var(--text) !important;
        padding: 12px !important;
        box-shadow: none !important;
        min-height: 100vh !important;
    }}

    /* Make any nested containers transparent so they don't show their own backgrounds */
    div[data-testid="stSidebar"] *, .stSidebar * {{
        background: transparent !important;
        background-color: transparent !important;
        box-shadow: none !important;
        border: none !important;
    }}

    /* For mobile overlay uses and pseudo-elements */
    div[data-testid="stSidebar"]::before, div[data-testid="stSidebar"]::after,
    .stSidebar::before, .stSidebar::after {{
        background: transparent !important;
        display: none !important;
    }}

    /* Force overlay/presentation containers used by some Streamlit builds to match */
    div[role="presentation"], div[role="presentation"] > div, div[role="dialog"] {{
        background-color: var(--bg) !important;
        background-image: none !important;
        box-shadow: none !important;
    }}

    /* Ensure inputs inside sidebar keep their styled backgrounds and full width */
    div[data-testid="stSidebar"] input, div[data-testid="stSidebar"] textarea, div[data-testid="stSidebar"] select,
    div[data-testid="stSidebar"] .stTextInput>div>div>input, div[data-testid="stSidebar"] .stTextArea>div>div>textarea {{
        background: var(--creme) !important;
        color: var(--text) !important;
        border-radius: 8px !important;
        border: 1px solid rgba(0,0,0,0.06) !important;
        width: 100% !important;
    }}

    /* Sidebar: final override — target the left-most app column, common Streamlit wrappers and internal classes */
    div[data-testid="stAppViewContainer"] > div > div:first-child,
    div[data-testid="stAppViewContainer"] > div > div:first-child *,
    div[data-testid="stSidebar"], .stSidebar, aside[aria-label*="Sidebar"], section[aria-label*="Sidebar"],
    div[role="complementary"], div[class*="sidebar"],
    .css-1d391kg, .css-1aumxhk, .css-1v3pvmt, .css-1rs6os, .css-1y4p8pa, .css-1r6slb6,
    div[role="complementary"] > div, div[role="presentation"], div[role="dialog"] {{
        background-color: var(--bg) !important;
        background-image: none !important;
        color: var(--text) !important;
        padding: 12px !important;
        box-shadow: none !important;
        min-height: 100vh !important;
        border-radius: 0 !important;
    }}

    /* Make sure nested sections do not retain their own backgrounds */
    div[data-testid="stAppViewContainer"] > div > div:first-child div, div[data-testid="stAppViewContainer"] > div > div:first-child section, div[data-testid="stAppViewContainer"] > div > div:first-child aside {{
        background: transparent !important;
        background-color: transparent !important;
        box-shadow: none !important;
        border: none !important;
    }}

    /* Sidebar controls: inputs keep creme but sidebar wrapper matches page */
    .stSidebar input, .stSidebar textarea, .stSidebar select {{
        background: var(--creme) !important;
        color: var(--text) !important;
        border-radius: 8px;
        padding: 6px 8px;
        border: 1px solid rgba(0,0,0,0.06);
        width: 100% !important;
    }}

    /* Buttons: make all buttons use creme background and olive text, except the Send button */
    .stButton>button, button {{
        background: var(--creme) !important;
        color: var(--olive) !important;
        border-radius: 8px !important;
        padding: 8px 12px !important;
        border: 1px solid rgba(0,0,0,0.06) !important;
        box-shadow: none !important;
    }}
    .stButton>button:hover, button:hover {{
        background: rgba(0,0,0,0.02) !important;
        opacity: 0.95;
    }}
    /* Keep the chat/send button olive to highlight it specifically (higher specificity) */
    .stChatInput .stButton>button, .stChatInput button, .stButton>button[title="Send"], button[title="Send"] {{
        background: var(--olive) !important;
        color: var(--creme) !important;
        border-radius: 999px !important;
    }}

    /* Page control tiles (Prev/Next, expand/contract triggers) — match the creme look */
    .expand-trigger, .contract-trigger, .expand-trigger > div, .contract-trigger > div, .css-1544g2n, .css-1544g2n > div {{
        background: var(--creme) !important;
        color: var(--olive) !important;
        border: 1px solid rgba(0,0,0,0.06) !important;
        border-radius: 10px !important;
        padding: 10px !important;
        box-shadow: none !important;
    }}

    /* Global form controls (chat input, text fields) */
    input[type="text"], input[type="search"], textarea {{
        background: var(--creme) !important;
        color: var(--text) !important;
        border-radius: 8px !important;
        border: 1px solid rgba(0,0,0,0.06) !important;
        padding: 10px !important;
    }}
    input::placeholder, textarea::placeholder {{ color: rgba(0,0,0,0.35) !important; }}

    /* Final forceful override: ensure the left column (sidebar) and all its descendants use the page background */
    html, body, #root, #root > div, #root > div > div, div[data-testid="stAppViewContainer"], div[data-testid="stAppViewContainer"] > div, div[data-testid="stAppViewContainer"] > div > div, div[data-testid="stAppViewContainer"] > div > div:first-child, div[data-testid="stAppViewContainer"] > div > div:first-child * {{
        background-color: var(--bg) !important;
        background-image: none !important;
        color: var(--text) !important;
    }}

    /* Target Streamlit's internal background wrapper inside the left column (commonly .st-bg) */
    div[data-testid="stAppViewContainer"] > div > div:first-child .st-bg, div[data-testid="stAppViewContainer"] > div > div:first-child .st-b3, div[data-testid="stAppViewContainer"] > div > div:first-child .st-bh {{
        background-color: var(--bg) !important;
        background-image: none !important;
        box-shadow: none !important;
    }}

    /* Force any global Streamlit background wrappers with .st-bg/.st-b3 to match creme */
    .st-bg.st-b3, .st-bg.st-b3 > div, .st-b3 {{
        background-color: var(--bg) !important;
        background: var(--bg) !important;
        background-image: none !important;
        box-shadow: none !important;
        border: none !important;
    }}

    /* Remove any remaining debug outlines */
    div[data-testid="stSidebar"], div[role="complementary"], aside[aria-label*="Sidebar"], section[aria-label*="Sidebar"], div[class*="sidebar"] {{
        outline: none !important;
    }}

    /* Chat input styling (single box: parent transparent, input styled) */
    /* Make form/wrapper transparent so there aren't nested bordered boxes */
    .stChatInput, .stChatInput .stTextInput, .stChatInput .stTextArea, .stForm, form[role="form"], div[role="group"], .stForm > div {{
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0 !important;
        margin: 0 !important;
        border-radius: 0 !important;
    }}

    /* Some Streamlit builds wrap forms in fieldset/divs; ensure they are transparent */
    .stForm fieldset, .stForm fieldset > div, .stForm .stBlock, .stForm .css-1y4p8pa {{
        background: transparent !important;
        border: none !important;
        box-shadow: none !important;
        padding: 0 !important;
        margin: 0 !important;
    }}

    /* Style only the actual input/textbox/textarea so there's a single clean box */
    .stChatInput [role="textbox"], .stChatInput [contenteditable="true"], .stChatInput div[contenteditable], .stChatInput textarea, .stChatInput input, .stTextInput>div>div>input, .stTextArea>div>div>textarea {{
        background: var(--creme) !important;
        color: var(--text) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(0,0,0,0.06) !important;
        padding: 10px !important;
        box-shadow: none !important;
    }}

    .stChatInput [role="textbox"]::placeholder, .stTextInput>div>div>input::placeholder, .stTextArea>div>div>textarea::placeholder {{ color: rgba(0,0,0,0.35) !important; }}

    /* Ensure send button matches */
    .stChatInput .stButton>button, .stChatInput button, .stButton>button[title="Send"], button[title="Send"] {{ background: var(--olive) !important; color: var(--creme) !important; border-radius: 999px !important; }}

    /* Chat bubbles and history */
    .sidebar-history {{ max-height: 360px; overflow-y: auto; padding: 0.25rem 0; }}
    .chat-user {{ color: var(--text); background: rgba(255,255,255,0.02); padding:8px; border-left:4px solid var(--olive); margin-bottom:8px; border-radius:6px; }}
    .chat-assistant {{ color: var(--text); background: rgba(0,0,0,0.03); padding:8px; border-left:4px solid var(--olive-dark); margin-bottom:8px; border-radius:6px; }}

    /* Featured cards */
    .featured-card {{ background: var(--creme); padding: 14px; border-radius: 10px; box-shadow: 0 6px 18px rgba(0,0,0,0.04); margin-bottom: 14px; }}
    .featured-title {{ color: var(--olive); font-weight: 700; margin-bottom: 6px; font-size:1.05rem; }}
    .featured-meta {{ color: var(--text); opacity: 0.9; font-size: 0.95rem; margin-bottom: 8px; }}

    /* Punch CTA */
    .punch-cta {{ background: linear-gradient(90deg, rgba(85,107,47,0.95), rgba(155,191,107,0.95)); color: var(--creme); padding: 8px 12px; border-radius: 999px; display:inline-block; margin-top:6px; }}

    /* Top header / banner override: ensure the top bar and any fixed header use the creme page background */
    header, html > body > header, div[role="banner"], div[data-testid="stToolbar"], div[style*="top: 0px"], div[style*="position: fixed"], .streamlit-header, .css-1v0mbdj {{
        background-color: var(--bg) !important;
        background-image: none !important;
        color: var(--text) !important;
        box-shadow: none !important;
        border-bottom: none !important;
    }}

    </style>
    """

# Inject theme CSS
st.markdown(_get_css(st.session_state.theme), unsafe_allow_html=True)

# Helper: Detect simple intents and extract genre/keywords
def detect_intent(text):
    t = text.lower()
    # empathy intent
    if any(x in t for x in ["sad", "upset", "depressed", "feeling low", "feeling down", "not okay", "not ok", "unhappy", "lonely", "heartbroken", "bad day", "crying", "stressed", "anxious"]):
        return "empathy", {}
    # farewell intent
    if any(x in t for x in ["bye", "goodbye", "take care", "allah hafiz", "byee"]):
        return "farewell", {}
    genres = {g.lower() for _, _, g in get_all_books()}
    # humor or flirt
    if any(x in t for x in ["joke", "tell me a joke", "make me laugh"]):
        return "joke", {}
    if any(x in t for x in ["i love you", "marry me", "you're cute", "you are cute", "i think you are cute"]):
        return "flirt", {}
    # request book PDF intent (should be checked before borrow intent)
    if any(x in t for x in ["read book", "need a book", "download book", "get book", "book pdf", "send book", "give book"]):
        return "request_book_pdf", {}
    # borrow intent (request to borrow a book)
    if any(x in t for x in ["i need to borrow", "can i borrow", "may i borrow", "i want to borrow", "can i get", "borrow a book", "borrow"]):
        return "borrow", {}
    # prioritize specific library info
    if "where" in t and "library" in t:
        return "location", {}
    if any(x in t for x in ["describe", "what does the library", "looks like"]):
        return "describe", {}
    if "floor" in t or "floors" in t:
        return "floors", {}
    # recommendation intents
    if any(x in t for x in ["recommend", "suggest", "best book", "something to read", "what should i read"]):
        for g in genres:
            if g in t:
                return "recommend", {"genre": g}
        return "recommend", {}
    # summary intent
    if "summary" in t or "summarize" in t or "give a summary" in t:
        return "summary", {}
    # availability
    if any(x in t for x in ["available", "do you have", "is there", "is" , "have"]):
        return "availability", {}
    return "general", {}


# --- Humor & playful replies ---
JOKES = [
    "Why did the scarecrow win an award? Because he was outstanding in his field!",
    "I told my computer I needed a break, and it said: 'No problem — I'll go to sleep.'",
    "Why don't programmers like nature? Too many bugs.",
]

FLIRT_RESPONSES = [
    "Aww, I'm flattered! I'm a virtual assistant, but I appreciate the love 💚",
    "Haha — I have a strict 'no-marriage' policy, but I'll be your favorite reading buddy! 📚",
    "You're sweet 😄 — let's find a great book together!",
]


def get_random_joke():
    return random.choice(JOKES)


def get_flirt_response():
    return random.choice(FLIRT_RESPONSES)


def recommend_books(genre=None, n=3):
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()
    # Only recommend books from the requested genre
    if genre:
        cursor.execute("SELECT title, author, genre FROM books WHERE LOWER(genre)=? ORDER BY RANDOM() LIMIT ?", (genre.lower(), n))
    else:
        # If no genre specified, default to 'Science' for science requests
        cursor.execute("SELECT title, author, genre FROM books WHERE LOWER(genre)='science' ORDER BY RANDOM() LIMIT ?", (n,))
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_summary_for_title(title):
    # Use GPT for summaries
    # Original Ollama chat-based summary logic
    try:
        import ollama
        MODEL_NAME = "qwen2.5:7b"  # reverted to qwen model
        prompt = f"Give a detailed plot summary of the book '{title}'. The summary should be at least 4-5 lines long and cover the main themes, characters, and storyline. Do not add extra explanation beyond the summary."
        response = ollama.chat(model=MODEL_NAME, messages=[{"role": "user", "content": prompt}])
        print("Ollama raw response:", response)  # Debug log
        summary = response.get("message", {}).get("content")
        if not summary or len(summary.strip()) < 20:
            return "Sorry, a summary is currently unavailable or too short. Ollama did not return a valid summary."
        return summary.strip()
    except Exception as e:
        import traceback
        error_msg = f"Sorry, a summary is currently unavailable.\nError: {str(e)}"
        print("Ollama summary error:", traceback.format_exc())
        return error_msg


def _reason_for(reco):
    title, author, genre = reco
    return f"A compelling {genre} pick by {author}."


def render_featured_books(n=3):
    recs = recommend_books(n=n)
    if not recs:
        return
    st.markdown('<h3 class="featured-heading">🌟 Featured picks</h3>', unsafe_allow_html=True)
    cols = st.columns(n)
    for i, (title, author, genre) in enumerate(recs):
        with cols[i]:
            st.markdown(f"<div class='featured-card'>", unsafe_allow_html=True)
            st.markdown(f"<div class='featured-title'>{title}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='featured-meta'>by {author} • {genre}</div>", unsafe_allow_html=True)
            st.markdown(f"<div style='margin-bottom:8px;'>{_reason_for((title,author,genre))}</div>", unsafe_allow_html=True)
            if st.button("Summary", key=f"feat_sum_{i}"):
                summary = get_summary_for_title(title)
                st.session_state.messages.append({"role": "assistant", "content": f"Summary of **{title}**:\n{summary}"})
                save_chat_message("assistant", f"Summary of {title}: {summary}")
            if st.button("Save to Favorites", key=f"feat_save_{i}"):
                if "favorites" not in st.session_state:
                    st.session_state.favorites = []
                st.session_state.favorites.append((title, author))
                st.success("Saved to favorites")
            st.markdown("</div>", unsafe_allow_html=True)

# Header and punchline
st.markdown(
    f"""
    <div class="bookmate-header" style="text-align:center;">
        <h1>🤖 BookMate: AI — Your Library Guide</h1>
        <p class="bookmate-punch">Connecting readers with stories.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Render featured books under the header
render_featured_books(3)

# Dedicated live chat container (only recent messages rendered on main page)
chat_area = st.container()

def render_live_messages(n=6):
    """Render the last n messages inside the main page chat area."""
    with chat_area:
        # Live chat header (kept brief)
        st.markdown("**Live Chat**")
        recent = st.session_state.get("messages", [])[-n:]
        for msg in recent:
            role = msg.get("role")
            content = msg.get("content")
            if role == "user":
                st.markdown(f"<div class='chat-user'><strong>You:</strong> {content}</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='chat-assistant'><strong>Bot:</strong> {content}</div>", unsafe_allow_html=True)
        st.markdown("---")

if "messages" not in st.session_state:
    # load last 40 messages from DB into session for immediate display
    rows = load_chat_messages(limit=40, offset=0)
    st.session_state.messages = [{"role": r[0], "content": r[1]} for r in reversed(rows)]  # oldest first
if "awaiting_summary" not in st.session_state:
    st.session_state.awaiting_summary = False
# recommendation and genre follow-up flags
if "awaiting_recommendation" not in st.session_state:
    st.session_state.awaiting_recommendation = False
if "awaiting_genre_reco" not in st.session_state:
    st.session_state.awaiting_genre_reco = False
# borrow follow-up flag
if "awaiting_borrow" not in st.session_state:
    st.session_state.awaiting_borrow = False
if "last_recommendations" not in st.session_state:
    st.session_state.last_recommendations = []
if "favorites" not in st.session_state:
    st.session_state.favorites = []

# initialize pagination/search state for main history (mirrors sidebar)
if "chat_page" not in st.session_state:
    st.session_state.chat_page = 0
if "chat_page_size" not in st.session_state:
    st.session_state.chat_page_size = 10
if "chat_search" not in st.session_state:
    st.session_state.chat_search = ""



# Chat history is stored in the sidebar. The live chat input and immediate replies
# are shown inline when sent; historical messages are available in the sidebar only.


# -------------------- CHAT LOGIC --------------------
# Use a form-based input so we can reliably style the text box and send button
prompt = None
with st.form(key="chat_form", clear_on_submit=True):
    input_val = st.text_input(
        "Ask about summaries, availability, timings, borrowing rules...",
        key="chat_text",
        placeholder="Ask about summaries, availability, timings, borrowing rules...",
        label_visibility="collapsed",
    )
    submitted = st.form_submit_button("Send")
if submitted and input_val:
    prompt = input_val

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    save_chat_message("user", prompt)
    # Do not render immediately to avoid temporary duplicates while awaiting a response.
    # The live area will be updated after the assistant's reply is appended.

    p = prompt.lower()
    response_text = ""


    # Determine intent early to handle quick replies safely
    intent, params = detect_intent(p)

    # Handle quick intents first
    if intent == "joke":
        response_text = get_random_joke()
    elif intent == "flirt":
        response_text = get_flirt_response()

    # Handle book PDF request intent (PRIORITY)
    handled_pdf = False
    if intent == "request_book_pdf" or st.session_state.get("awaiting_pdf"):
        handled_pdf = True
        if intent == "request_book_pdf":
            st.session_state.awaiting_pdf = True
            response_text = "Which book would you like to read? Please enter the exact title."
        else:
            detected_title = None
            for title, _, _ in get_all_books():
                if title.lower() in p:
                    detected_title = title
                    break
            # If not found in DB, use user input as title
            if not detected_title:
                detected_title = prompt.strip()
            if detected_title:
                # Search Open Library and Project Gutenberg
                openlib_url = f"https://openlibrary.org/search?q={detected_title.replace(' ', '+')}"
                gutenberg_url = f"https://www.gutenberg.org/ebooks/search/?query={detected_title.replace(' ', '+')}"
                response_text = (
                    f"I couldn't find a local PDF, but you can try these sources for '{detected_title}':\n"
                    f"- [Open Library]({openlib_url})\n"
                    f"- [Project Gutenberg]({gutenberg_url})\n"
                    "If the book is in the public domain, you may be able to read or download it there."
                )
                st.session_state.awaiting_pdf = False
            else:
                response_text = "I didn't find that title. Please paste the exact book title you'd like to read."
        st.session_state.messages.append({"role": "assistant", "content": response_text})
        save_chat_message("assistant", response_text)
        render_live_messages(6)

    if not handled_pdf:

        # If we previously asked which book summary the user wants, check next message for a title
        if st.session_state.get("awaiting_summary"):
            detected_title = None
            for title, _, _ in get_all_books():
                if title.lower() in p:
                    detected_title = title
                    break
            if detected_title:
                # convert to a summary request so existing logic handles it
                p = f"summary {detected_title.lower()}"
                st.session_state.awaiting_summary = False
            else:
                # still waiting — ask user to paste exact title
                response_text = "I didn't find that title. Please paste the exact book title from the library."

        # If we previously asked for a genre for recommendations, handle it here
        genre_followup_handled = False
        if st.session_state.get("awaiting_genre_reco"):
            # try to match a genre from the library
            chosen_genre = None
            genres = sorted(set(g for _, _, g in get_all_books()))
            for g in genres:
                if g.lower() in p:
                    chosen_genre = g
                    break
            if chosen_genre:
                recs = recommend_books(genre=chosen_genre, n=3)
                if recs:
                    st.session_state.last_recommendations = [r[0] for r in recs]
                    st.session_state.awaiting_recommendation = True
                    st.session_state.awaiting_genre_reco = False
                    lines = [f"{i+1}. **{t}** by {a} — {_reason_for(r)}" for i, r in enumerate(recs) for t, a, _ in [r]]
                    response_text = "Here are a few books in that genre:\n" + "\n".join(lines) + "\n\nReply with a number (1-3) or paste a title for more info or a summary."
                else:
                    response_text = "I couldn't find books in that genre. Try another one."
            else:
                short_list = ", ".join(genres[:8])
                response_text = f"I didn't recognise that genre. Try one of these: {short_list}."
            # Immediately append and skip further logic
            st.session_state.messages.append({"role": "assistant", "content": response_text})
            save_chat_message("assistant", response_text)
            render_live_messages(6)
            genre_followup_handled = True

        if not genre_followup_handled:
            # If we previously asked the user which book they want to borrow, check the message for a title
            if st.session_state.get("awaiting_borrow"):
                detected_title = None
                for title, _, _ in get_all_books():
                    if title.lower() in p:
                        detected_title = title
                        break
                if detected_title:
                    found, matched = is_book_available(detected_title)
                    if found:
                        response_text = f"✅ Yes, **{matched}** is available for borrowing."
                    else:
                        response_text = f"Sorry, **{detected_title}** is not available in our library."
                    st.session_state.awaiting_borrow = False
                else:
                    # still waiting for a title
                    response_text = "I didn't find that title. Please paste the exact book title you'd like to borrow."

            # If we previously gave recommendations, accept 1-3 or title to follow up
            if st.session_state.get("awaiting_recommendation") and st.session_state.get("last_recommendations"):
                # if user sent a number
                try:
                    idx = int(p.strip()) - 1
                    if 0 <= idx < len(st.session_state.last_recommendations):
                        chosen = st.session_state.last_recommendations[idx]
                        summary = get_summary_for_title(chosen)
                        response_text = f"Summary of **{chosen}**:\n{summary}"
                        st.session_state.awaiting_recommendation = False
                    else:
                        response_text = "Please reply with a number corresponding to the recommendations (1-3) or paste a title."
                except Exception:
                    # check if pasted title
                    chosen = None
                    for title, _, _ in get_all_books():
                        if title.lower() in p:
                            chosen = title
                            break
                    if chosen:
                        summary = get_summary_for_title(chosen)
                        response_text = f"Summary of **{chosen}**:\n{summary}"
                        st.session_state.awaiting_recommendation = False
                    # else we continue with normal intent handling

            # -------- GREETING & GENERAL CONVERSATION --------
            # (intent already detected earlier)
            if intent == "empathy":
                response_text = (
                    "I'm really sorry you're feeling this way. Remember, it's okay to have tough days. If you need someone to talk to, I'm here to listen. Take care of yourself, and don't hesitate to reach out to friends, family, or a professional if you need support. 💚"
                )
            if intent == "farewell":
                response_text = "Allah Hafiz! Take care and see you soon 😊👋"
            elif any(x in p for x in ["hi", "hello", "hey", "salam"]):
                response_text = (
                    "Salam😊! 👋 How can I help you today?\n\n"
                    "You can ask me about:\n"
                    "• 📚 Total books\n"
                    "• 📖 Book summaries\n"
                    "• 🔎 Book availability\n"
                    "• ⏰ Library timings\n"
                    "• 📘 Book recommendations\n"
                    "I can also answer general questions or have a quick chat."
                )
            elif any(x in p for x in ["how are you", "how's it going", "how r you", "how are u"]):
                response_text = "I'm BookMate: AI — doing great and ready to help! 😊"
            elif any(x in p for x in ["who are you", "what are you", "who is this"]):
                response_text = (
                    "I'm BookMate: AI, your library assistant and general-purpose helper. "
                    "I can find books, give summaries, recommend reads, and answer general questions."
                )
            elif any(x in p for x in ["what can you do", "what do you do", "capabilities", "help me"]):
                response_text = (
                    "I can search the library, provide summaries, check availability, list timings, "
                    "explain borrowing rules, recommend books, and answer general questions (date/time, small talk, etc.)."
                )
            elif intent == "location":
                response_text = f"📍 {LIBRARY_NAME} is located at {LIBRARY_LOCATION}."
            elif intent == "describe":
                response_text = f"🏛️ {LIBRARY_DESCRIPTION}"
            elif intent == "floors":
                response_text = f"🏢 The library has {LIBRARY_FLOORS} floors."
            elif "date" in p and any(x in p for x in ["today", "what is the date", "what's the date", "date today"]):
                from datetime import date
                today = date.today().strftime("%A, %B %d, %Y")
                response_text = f"📅 Today is {today}."
            elif any(x in p for x in ["time", "what time", "current time"]):
                from datetime import datetime
                now = datetime.now().strftime("%H:%M")
                response_text = f"⏰ Current time: {now}"

            # -------- TOTAL BOOK COUNT (FLEXIBLE MATCH) --------
            elif ("book" in p and ("how many" in p or "how many books" in p or "number of books" in p or "book count" in p or "total books" in p)):
                response_text = f"📊 There are **{count_books()} books** available in the library."

            # -------- LIBRARY TIMINGS (FLEXIBLE MATCH) --------
            elif ("library" in p and ("tim" in p or "hour" in p or "open" in p or "close" in p)) or any(x in p for x in ["what are the library timings", "library timings"]):
                response_text = f"⏰ **Library Timings:**\n{LIBRARY_TIMINGS}"

            # -------- BORROW REQUEST (PREFER DIRECT FLOW) --------
            elif intent == "borrow" or any(x in p for x in ["i need to borrow", "can i borrow", "may i borrow", "i want to borrow", "borrow a book"]):
                st.session_state.awaiting_borrow = True
                response_text = "Sure — which book are you looking to borrow? Please paste the exact title."

            # -------- BORROWING RULES (SPECIFIC QUERY) --------
            elif any(x in p for x in ["borrow rules", "borrowing rules", "late fee", "borrow policy", "how to borrow"]):
                response_text = f"📖 **Borrowing Rules:**\n{BORROW_RULES}"

            # -------- BOOK AVAILABILITY (FLEXIBLE) --------
            elif ("available" in p or "do you have" in p or "is there" in p or "have" in p) or intent == "availability":
                # Try to match a title directly in the user's text
                found, title = is_book_available(p)
                if found:
                    response_text = f"✅ Yes, **{title}** is available for borrowing."
                else:
                    # If we couldn't find a title, ask a clarifying question
                    st.session_state.awaiting_borrow = True
                    response_text = "Which book do you mean? Please paste the exact title and I'll check availability."

            # -------- JOKES (FLEXIBLE MATCH) --------
            elif any(x in p for x in ["joke", "tell me a joke", "make me laugh", "funny"]):
                response_text = get_random_joke()

            # -------- BOOK RECOMMENDATION (GENRE-FIRST FLOW) --------
            elif intent == "recommend" or any(x in p for x in ["recommend", "suggest", "best book", "something to read"]):
                genre = params.get("genre")
                genres = sorted(set(g for _, _, g in get_all_books()))
                if not genre:
                    st.session_state.awaiting_genre_reco = True
                    genre_list = ", ".join(genres[:8])
                    response_text = f"Sure! What genre are you interested in?\nSome options: {genre_list}."
                else:
                    recs = recommend_books(genre=genre, n=3)
                    if recs:
                        st.session_state.last_recommendations = [r[0] for r in recs]
                        st.session_state.awaiting_recommendation = True
                        lines = [f"{i+1}. **{t}** by {a} — {_reason_for(r)}" for i, r in enumerate(recs) for t, a, _ in [r]]
                        response_text = "Here are three books you might enjoy:\n" + "\n".join(lines) + "\n\nReply with a number (1-3) or paste a title for more info or a summary."
                    else:
                        response_text = "Sorry, I couldn't find recommendations right now. Try specifying a genre or asking again."

            # -------- BOOK SUMMARY --------
            elif "summary" in p:
                detected_title = None
                for title, _, _ in get_all_books():
                    if title.lower() in p:
                        detected_title = title
                        break

                if not detected_title:
                    available = "\n".join([f"• {b[0]}" for b in get_all_books()])
                    st.session_state.awaiting_summary = True
                    response_text = (
                        "Sure 🙂 Which book would you like a summary of? (Please paste the exact title)\n\n"
                        f"📚 Available books:\n{available}"
                    )
                else:
                    with st.spinner("Generating summary..."):
                        response_text = get_summary_for_title(detected_title)

            # -------- FALLBACK --------
            else:
                response_text = (
                    "I'm here to help 😊\n\n"
                    "Try asking:\n"
                    "• total books?\n"
                    "• recommend me a book\n"
                    "• is 1984 available?\n"
                    "• what are the library timings?\n"
                    "• give summary of the alchemist"
                )

            # If still empty, use Ollama fallback (if enabled) or default help text
            if not response_text or not response_text.strip():
                response_text = (
                    "I'm here to help 😊\n\n"
                    "Try asking:\n"
                    "• total books?\n"
                    "• recommend me a book\n"
                    "• is 1984 available?\n"
                    "• what are the library timings?\n"
                    "• give summary of the alchemist"
                )

            # Append assistant response and persist, then render the live messages area
            st.session_state.messages.append({"role": "assistant", "content": response_text})
            save_chat_message("assistant", response_text)
            render_live_messages(6)





