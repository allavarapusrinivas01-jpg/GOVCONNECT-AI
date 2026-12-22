import json
import sqlite3
import hashlib
import hmac
from pathlib import Path
from datetime import datetime

import streamlit as st

BASE = Path(__file__).parent
DATA_FILE = BASE / "data" / "schemes.json"
DB_FILE = BASE / "govconnect.db"

st.set_page_config(page_title="GOVCONNECT AI", page_icon="🌐", layout="wide")

# ---------- Database ----------
def db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY, password_hash TEXT NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL, scheme TEXT NOT NULL,
        portal TEXT, reference TEXT, status TEXT NOT NULL,
        applied_on TEXT NOT NULL)""")
    conn.commit()
    return conn

conn = db()

def pw_hash(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def register(username, password):
    try:
        conn.execute("INSERT INTO users VALUES (?,?)", (username, pw_hash(password)))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def login_ok(username, password):
    row = conn.execute("SELECT password_hash FROM users WHERE username=?", (username,)).fetchone()
    return bool(row and hmac.compare_digest(row[0], pw_hash(password)))

# ---------- Content ----------
LANG = {
    "English": {
        "tag": "Government services, understood in your language.",
        "login": "Login / Create account", "user": "Username", "pass": "Password",
        "sign_in": "Sign in", "create": "Create account", "logout": "Log out",
        "dashboard": "Dashboard", "discover": "Find schemes", "tracker": "My applications",
        "category": "Choose a category", "all": "All categories",
        "question": "What government service or scheme are you looking for?",
        "search": "Find relevant schemes", "matches": "Potentially relevant schemes",
        "none": "No matching records found. Try a broader description.",
        "elig": "Eligibility checklist", "docs": "Documents to prepare",
        "portal": "Open official portal", "save": "Save application for tracking",
        "reference": "Application/reference number (if available)",
        "status": "Current status", "add": "Add to my tracker",
        "about": "Discover schemes, review published conditions and reach official application channels.",
        "warning": "Prototype only. Eligibility and scheme details must be confirmed on the official department website. The department makes the final decision.",
        "saved": "Application saved to your tracker.", "noapps": "No applications saved yet.",
        "voice": "Optional voice recording (transcription is not enabled in this demo)",
        "profile": "Signed in as"
    },
    "తెలుగు": {
        "tag": "ప్రభుత్వ సేవలను మీ భాషలో తెలుసుకోండి.",
        "login": "లాగిన్ / ఖాతా సృష్టించండి", "user": "వినియోగదారు పేరు", "pass": "పాస్‌వర్డ్",
        "sign_in": "లాగిన్", "create": "ఖాతా సృష్టించండి", "logout": "లాగ్అవుట్",
        "dashboard": "డ్యాష్‌బోర్డ్", "discover": "పథకాలను వెతకండి", "tracker": "నా దరఖాస్తులు",
        "category": "వర్గాన్ని ఎంచుకోండి", "all": "అన్ని వర్గాలు",
        "question": "మీకు ఏ ప్రభుత్వ సేవ లేదా పథకం కావాలి?",
        "search": "పథకాలను వెతకండి", "matches": "సంబంధిత పథకాలు",
        "none": "సరిపోలే సమాచారం లేదు. మరింత విస్తృతంగా వెతకండి.",
        "elig": "అర్హత చెక్‌లిస్ట్", "docs": "సిద్ధం చేసుకోవాల్సిన పత్రాలు",
        "portal": "అధికారిక పోర్టల్ తెరవండి", "save": "ట్రాకర్‌లో దరఖాస్తును సేవ్ చేయండి",
        "reference": "దరఖాస్తు / రిఫరెన్స్ నంబర్ (ఉంటే)",
        "status": "ప్రస్తుత స్థితి", "add": "నా ట్రాకర్‌లో చేర్చండి",
        "about": "పథకాలను కనుగొని, అర్హత వివరాలు తెలుసుకుని అధికారిక దరఖాస్తు మార్గాలను చేరుకోండి.",
        "warning": "ఇది ప్రోటోటైప్ మాత్రమే. అర్హత మరియు పథకం వివరాలను అధికారిక వెబ్‌సైట్‌లో నిర్ధారించండి. తుది నిర్ణయం సంబంధిత శాఖదే.",
        "saved": "దరఖాస్తు ట్రాకర్‌లో సేవ్ అయింది.", "noapps": "ఇంకా దరఖాస్తులు సేవ్ చేయలేదు.",
        "voice": "ఐచ్ఛిక వాయిస్ రికార్డింగ్ (ఈ డెమోలో మాటలను టెక్స్ట్‌గా మార్చడం లేదు)",
        "profile": "లాగిన్ అయినవారు"
    },
    "हिन्दी": {
        "tag": "सरकारी सेवाएँ, आपकी भाषा में।",
        "login": "लॉगिन / खाता बनाएँ", "user": "यूज़रनेम", "pass": "पासवर्ड",
        "sign_in": "लॉगिन", "create": "खाता बनाएँ", "logout": "लॉगआउट",
        "dashboard": "डैशबोर्ड", "discover": "योजनाएँ खोजें", "tracker": "मेरे आवेदन",
        "category": "श्रेणी चुनें", "all": "सभी श्रेणियाँ",
        "question": "आप किस सरकारी सेवा या योजना की जानकारी चाहते हैं?",
        "search": "योजनाएँ खोजें", "matches": "संभावित संबंधित योजनाएँ",
        "none": "कोई रिकॉर्ड नहीं मिला। व्यापक शब्दों से खोजें।",
        "elig": "पात्रता चेकलिस्ट", "docs": "आवश्यक दस्तावेज़",
        "portal": "आधिकारिक पोर्टल खोलें", "save": "ट्रैकर में आवेदन सेव करें",
        "reference": "आवेदन / संदर्भ संख्या (यदि उपलब्ध हो)",
        "status": "वर्तमान स्थिति", "add": "मेरे ट्रैकर में जोड़ें",
        "about": "योजनाएँ खोजें, शर्तें समझें और आधिकारिक आवेदन पोर्टल तक पहुँचें।",
        "warning": "यह केवल प्रोटोटाइप है। पात्रता और विवरण आधिकारिक वेबसाइट पर जाँचें। अंतिम निर्णय विभाग का होगा।",
        "saved": "आवेदन ट्रैकर में सेव हो गया।", "noapps": "अभी कोई आवेदन सेव नहीं है।",
        "voice": "वैकल्पिक वॉयस रिकॉर्डिंग (इस डेमो में ट्रांसक्रिप्शन उपलब्ध नहीं है)",
        "profile": "लॉगिन उपयोगकर्ता"
    }
}

def load_schemes():
    if not DATA_FILE.exists():
        return []
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        st.error("Could not read data/schemes.json. Check that it contains valid JSON.")
        return []

schemes = load_schemes()
lang = st.sidebar.selectbox("Language / భాష / भाषा", list(LANG.keys()))
t = LANG[lang]

st.markdown("""
<style>
/* Force a consistent, readable light theme (prevents pale text on white). */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: #f3f7f6 !important;
    color: #172b35 !important;
}
[data-testid="stHeader"] { background: #10283a !important; }
.block-container { max-width: 1150px; padding-top: 1.2rem; padding-bottom: 2rem; }
html, body, [class*="css"], p, label, li, span, div {
    color: #20343d;
}
h1, h2, h3, h4, h5, h6, [data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2, [data-testid="stMarkdownContainer"] h3 {
    color: #10283a !important;
}
.hero {
    background: linear-gradient(110deg,#10283a 0%,#145b64 55%,#168477 100%);
    padding: 1.7rem 1.9rem; border-radius: 18px; color: #ffffff !important;
    margin-bottom: 1.2rem; box-shadow: 0 8px 24px rgba(16,40,58,.14);
}
.hero h1 { color: #ffffff !important; margin: 0; font-size: 2.25rem; }
.hero p { color: #e0f4f0 !important; margin: .45rem 0 0; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#10283a,#173d49) !important;
}
[data-testid="stSidebar"] * { color: #f3fbfa !important; }
[data-testid="stSidebar"] [data-baseweb="select"] * { color: #172b35 !important; }
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stNumberInput"] input {
    background: #ffffff !important; color: #172b35 !important;
    border: 1px solid #b9cbc8 !important; border-radius: 9px !important;
}
[data-testid="stTextArea"] textarea::placeholder,
[data-testid="stTextInput"] input::placeholder { color: #65777d !important; opacity: 1; }
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff !important; border: 1px solid #d4e1de !important;
    border-radius: 14px !important; padding: .35rem;
}
div[data-testid="stMetric"] {
    background: #ffffff !important; padding: 14px; border-radius: 12px;
    border: 1px solid #d4e1de; box-shadow: 0 3px 12px rgba(16,40,58,.05);
}
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] { color: #10283a !important; }
.stButton > button, [data-testid="stFormSubmitButton"] > button,
.stLinkButton > a {
    background: linear-gradient(100deg,#c83d52,#df5362) !important;
    color: #ffffff !important; border: 0 !important; border-radius: 9px !important;
    font-weight: 650 !important;
}
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover,
.stLinkButton > a:hover { background: #a92e43 !important; color: #ffffff !important; }
[data-testid="stAlert"] { border-radius: 10px; }
hr { border-color: #cbd9d6 !important; }
small, .stCaption, [data-testid="stCaptionContainer"] { color: #60747a !important; }
</style>
""", unsafe_allow_html=True)

st.markdown(f'<div class="hero"><h1>🌐 GOVCONNECT AI</h1><p>{t["tag"]}</p></div>', unsafe_allow_html=True)

# ---------- Authentication ----------
if "username" not in st.session_state:
    st.session_state.username = None

if not st.session_state.username:
    st.subheader(t["login"])
    tab_login, tab_register = st.tabs([t["sign_in"], t["create"]])
    with tab_login:
        with st.form("login_form"):
            u = st.text_input(t["user"])
            p = st.text_input(t["pass"], type="password")
            submitted = st.form_submit_button(t["sign_in"], use_container_width=True)
        if submitted:
            if login_ok(u.strip(), p):
                st.session_state.username = u.strip()
                st.rerun()
            else:
                st.error("Invalid username or password.")
    with tab_register:
        with st.form("register_form"):
            nu = st.text_input(t["user"], key="new_user")
            np = st.text_input(t["pass"], type="password", key="new_pass")
            np2 = st.text_input("Confirm password", type="password")
            create = st.form_submit_button(t["create"], use_container_width=True)
        if create:
            if len(nu.strip()) < 3 or len(np) < 6:
                st.error("Use a username of at least 3 characters and password of at least 6 characters.")
            elif np != np2:
                st.error("Passwords do not match.")
            elif register(nu.strip(), np):
                st.success("Account created. Sign in using your credentials.")
            else:
                st.error("That username already exists.")
    st.info("Create an account or sign in to use your personal dashboard.")
    st.caption(t["warning"])
    st.stop()

username = st.session_state.username
st.sidebar.success(f'{t["profile"]}: {username}')
if st.sidebar.button(t["logout"], use_container_width=True):
    st.session_state.username = None
    st.rerun()

page = st.sidebar.radio("Navigate", [t["dashboard"], t["discover"], t["tracker"]])

if page == t["dashboard"]:
    st.subheader(t["dashboard"])
    c1, c2, c3 = st.columns(3)
    c1.metric("Available scheme records", len(schemes))
    saved_count = conn.execute("SELECT COUNT(*) FROM applications WHERE username=?", (username,)).fetchone()[0]
    c2.metric("Saved applications", saved_count)
    c3.metric("Languages", "3")
    st.write("### Browse service categories")
    categories = sorted({x.get("category", "Other") for x in schemes})
    if categories:
        cols = st.columns(3)
        for i, cat in enumerate(categories):
            with cols[i % 3]:
                st.markdown(f"**📁 {cat}**")
                st.caption(f'{sum(1 for x in schemes if x.get("category") == cat)} scheme record(s)')
    else:
        st.info("Add scheme records to data/schemes.json to populate categories.")
    st.info("Use the Discover page to search schemes and review eligibility and documents.")

elif page == t["discover"]:
    st.subheader(t["question"])
    categories = [t["all"]] + sorted({x.get("category", "Other") for x in schemes})
    selected_category = st.selectbox(t["category"], categories)
    query = st.text_area("Search", placeholder="Example: student scholarship, farmer support, health insurance…", height=90, label_visibility="collapsed")
    st.caption(t["voice"])
    if hasattr(st, "audio_input"):
        st.audio_input("Record a voice query (optional)")
    if st.button(t["search"], type="primary", use_container_width=True):
        terms = [w.lower() for w in query.split() if len(w) > 2]
        scored = []
        for item in schemes:
            if selected_category != t["all"] and item.get("category") != selected_category:
                continue
            hay = " ".join([
                str(item.get("name", "")), str(item.get("category", "")),
                str(item.get("description", "")),
                " ".join(map(str, item.get("keywords", [])))
            ]).lower()
            score = sum(term in hay for term in terms)
            if score or not terms:
                scored.append((score, item))
        st.session_state.results = [x[1] for x in sorted(scored, key=lambda x: x[0], reverse=True)]
    for idx, item in enumerate(st.session_state.get("results", [])):
        with st.container(border=True):
            st.subheader(f'{item.get("name","Unnamed scheme")} · {item.get("category","Other")}')
            st.write(item.get("description", "No description provided."))
            left, right = st.columns(2)
            eligibility = item.get("eligibility", [])
            documents = item.get("documents", [])
            with left:
                st.markdown(f"**{t['elig']}**")
                checks = []
                for j, condition in enumerate(eligibility):
                    checks.append(st.checkbox(str(condition), key=f"elig_{idx}_{j}"))
                if eligibility:
                    if all(checks):
                        st.success("All listed demo checks marked. This is not an official eligibility decision.")
                    else:
                        st.warning("Review and complete the listed checks. Confirm the official rules.")
            with right:
                st.markdown(f"**{t['docs']}**")
                for doc in documents:
                    st.write(f"☐ {doc}")
            st.markdown("**How to proceed**")
            for n, step in enumerate(item.get("steps", []), 1):
                st.write(f"{n}. {step}")
            url = item.get("official_url", "")
            if url.startswith("https://") or url.startswith("http://"):
                st.link_button(t["portal"], url)
            else:
                st.warning("No verified official portal URL is configured for this record.")
            with st.form(f"track_{idx}"):
                ref = st.text_input(t["reference"])
                status = st.selectbox(t["status"], ["Planning to apply", "Application submitted", "Under review", "Approved", "Rejected", "More information required"])
                save = st.form_submit_button(t["save"])
            if save:
                conn.execute(
                    "INSERT INTO applications(username,scheme,portal,reference,status,applied_on) VALUES (?,?,?,?,?,?)",
                    (username, item.get("name", "Unnamed scheme"), url, ref, status, datetime.now().strftime("%Y-%m-%d %H:%M"))
                )
                conn.commit()
                st.success(t["saved"])

    if not st.session_state.get("results") and "results" in st.session_state:
        st.info(t["none"])

else:
    st.subheader(t["tracker"])
    rows = conn.execute(
        "SELECT id,scheme,portal,reference,status,applied_on FROM applications WHERE username=? ORDER BY id DESC",
        (username,)
    ).fetchall()
    if not rows:
        st.info(t["noapps"])
    for row in rows:
        app_id, scheme, portal, reference, status, applied_on = row
        with st.container(border=True):
            st.markdown(f"**{scheme}**")
            st.caption(f"Saved: {applied_on} · Reference: {reference or 'Not entered'}")
            if portal and (portal.startswith("https://") or portal.startswith("http://")):
                st.link_button(t["portal"], portal, key=f"portal_{app_id}")
            new_status = st.selectbox(t["status"], ["Planning to apply", "Application submitted", "Under review", "Approved", "Rejected", "More information required"], index=["Planning to apply", "Application submitted", "Under review", "Approved", "Rejected", "More information required"].index(status) if status in ["Planning to apply", "Application submitted", "Under review", "Approved", "Rejected", "More information required"] else 0, key=f"status_{app_id}")
            new_ref = st.text_input(t["reference"], value=reference or "", key=f"ref_{app_id}")
            if st.button("Update", key=f"update_{app_id}"):
                conn.execute("UPDATE applications SET status=?, reference=? WHERE id=? AND username=?", (new_status, new_ref, app_id, username))
                conn.commit()
                st.success("Application updated.")
                st.rerun()

st.divider()
st.caption(t["warning"])
st.caption("GOVCONNECT AI is an information and navigation prototype. It does not submit applications or verify live government application status.")
