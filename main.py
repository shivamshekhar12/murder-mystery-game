"""
╔══════════════════════════════════════════════╗
║   🔍  MURDER AT BLACKWOOD MANOR              ║
║   Streamlit Detective Game — Gemini Edition  ║
╚══════════════════════════════════════════════╝

Run with:  streamlit run murder_mystery_app.py

Requirements:
    pip install streamlit requests
"""

import json
import random
import requests
import streamlit as st
from typing import Optional, Tuple

# ─────────────────────────────────────────────
#  GEMINI API KEY
# ─────────────────────────────────────────────
GEMINI_API_KEY = "AQ.Ab8RN6LLbO0J-eICWmgZQiCtDc_7CQb3HY6tOhmmGE493WvFKg"
GEMINI_API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-2.0-flash:generateContent?key=" + GEMINI_API_KEY
)

# ─────────────────────────────────────────────
#  PAGE CONFIG  (must be first Streamlit call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Murder at Blackwood Manor",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS  — dark detective theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global background & font ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #0d0d0d;
    color: #e8dcc8;
    font-family: 'Georgia', serif;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background-color: #111111;
    border-right: 2px solid #8b6914;
}
[data-testid="stSidebar"] * {
    color: #e8dcc8 !important;
}

/* ── Headings ── */
h1, h2, h3, h4 {
    color: #c9a84c !important;
    font-family: 'Georgia', serif;
    letter-spacing: 1px;
}

/* ── Suspect cards ── */
.suspect-card {
    background: linear-gradient(135deg, #1a1208, #221a08);
    border: 1px solid #8b6914;
    border-radius: 10px;
    padding: 18px 20px;
    margin-bottom: 14px;
    box-shadow: 0 4px 14px rgba(139,105,20,0.25);
}
.suspect-name {
    font-size: 1.15rem;
    font-weight: bold;
    color: #f0c040;
    margin-bottom: 4px;
}
.suspect-role {
    font-size: 0.88rem;
    color: #a89060;
    font-style: italic;
    margin-bottom: 8px;
}
.suspect-alibi {
    font-size: 0.9rem;
    color: #c8b880;
    border-left: 3px solid #8b6914;
    padding-left: 10px;
    margin-top: 6px;
}

/* ── Clue cards ── */
.clue-card {
    background: #161008;
    border: 1px solid #5a4010;
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 10px;
    font-size: 0.93rem;
    color: #d4c090;
}
.clue-number {
    color: #c9a84c;
    font-weight: bold;
    margin-right: 8px;
}

/* ── Contradiction alert ── */
.contradiction-box {
    background: linear-gradient(135deg, #2a0a0a, #1a0505);
    border: 2px solid #cc3333;
    border-radius: 10px;
    padding: 16px 20px;
    margin: 12px 0;
    color: #ff9999;
    font-size: 0.95rem;
}
.contradiction-title {
    color: #ff4444;
    font-size: 1.1rem;
    font-weight: bold;
    margin-bottom: 8px;
}

/* ── Chat bubbles ── */
.chat-detective {
    background: #1a1a2e;
    border: 1px solid #3a3a6e;
    border-radius: 10px 10px 10px 2px;
    padding: 12px 16px;
    margin: 8px 0;
    color: #a0b8d8;
    font-size: 0.93rem;
    max-width: 85%;
}
.chat-suspect {
    background: #1e150a;
    border: 1px solid #6e4e1a;
    border-radius: 10px 10px 2px 10px;
    padding: 12px 16px;
    margin: 8px 0 8px auto;
    color: #d4b880;
    font-size: 0.93rem;
    max-width: 85%;
}
.chat-label-det {
    font-size: 0.75rem;
    color: #6080a0;
    margin-bottom: 4px;
}
.chat-label-sus {
    font-size: 0.75rem;
    color: #a07840;
    margin-bottom: 4px;
    text-align: right;
}

/* ── Score badge ── */
.score-badge {
    background: linear-gradient(135deg, #2a1f00, #3d2d00);
    border: 2px solid #c9a84c;
    border-radius: 50px;
    padding: 8px 22px;
    text-align: center;
    font-size: 1.3rem;
    color: #f0c040;
    font-weight: bold;
    letter-spacing: 1px;
    margin-bottom: 12px;
}

/* ── Crime scene banner ── */
.crime-banner {
    background: linear-gradient(135deg, #1a0a0a, #2a1010);
    border: 2px solid #8b1a1a;
    border-radius: 10px;
    padding: 20px 24px;
    margin-bottom: 20px;
    color: #e8c8c8;
    font-size: 0.95rem;
    line-height: 1.7;
}
.crime-banner h3 {
    color: #ff6666 !important;
    margin-bottom: 10px;
}

/* ── Verdict box ── */
.verdict-correct {
    background: linear-gradient(135deg, #0a1f0a, #102010);
    border: 2px solid #40a040;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
    color: #80e880;
}
.verdict-wrong {
    background: linear-gradient(135deg, #1f0a0a, #201010);
    border: 2px solid #a04040;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
    color: #e88080;
}

/* ── Loading spinner ── */
.loading-box {
    background: linear-gradient(135deg, #1a1208, #221a08);
    border: 1px solid #8b6914;
    border-radius: 10px;
    padding: 30px 24px;
    text-align: center;
    color: #c9a84c;
    font-size: 1.1rem;
    margin: 20px 0;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #2a1f00, #3d2d00) !important;
    color: #f0c040 !important;
    border: 1px solid #8b6914 !important;
    border-radius: 6px !important;
    font-family: 'Georgia', serif !important;
    font-size: 0.9rem !important;
    transition: all 0.2s;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #3d2d00, #5a4200) !important;
    border-color: #c9a84c !important;
    box-shadow: 0 0 10px rgba(201,168,76,0.4) !important;
}

/* ── Text input ── */
.stTextInput > div > div > input {
    background-color: #1a1208 !important;
    color: #e8dcc8 !important;
    border: 1px solid #6b5010 !important;
    border-radius: 6px !important;
    font-family: 'Georgia', serif !important;
}
.stTextInput > div > div > input:focus {
    border-color: #c9a84c !important;
    box-shadow: 0 0 8px rgba(201,168,76,0.3) !important;
}

/* ── Selectbox ── */
.stSelectbox > div > div {
    background-color: #1a1208 !important;
    color: #e8dcc8 !important;
    border: 1px solid #6b5010 !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: #111 !important;
    border-bottom: 2px solid #8b6914;
}
.stTabs [data-baseweb="tab"] {
    color: #a89060 !important;
    font-family: 'Georgia', serif !important;
}
.stTabs [aria-selected="true"] {
    color: #f0c040 !important;
    border-bottom: 2px solid #f0c040 !important;
}

/* ── Divider ── */
hr {
    border-color: #3a2a10 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0d0d0d; }
::-webkit-scrollbar-thumb { background: #5a4010; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
#  QUESTION KEYWORDS  (unchanged — used to
#  map free-text questions to response keys)
# ─────────────────────────────────────────────
QUESTION_KEYWORDS = {
    "where":  ["where", "alibi", "location", "were you", "doing", "night", "evening"],
    "motive": ["motive", "why", "reason", "money", "inherit", "hate", "wanted"],
    "weapon": ["weapon", "knife", "gun", "poison", "how", "kill", "murder"],
}

# ─────────────────────────────────────────────
#  SUSPECT EMOJIS  (assigned after AI gen)
# ─────────────────────────────────────────────
SUSPECT_EMOJIS = ["🎖️", "🩺", "💼", "🎩", "🌹", "📚"]

# ─────────────────────────────────────────────
#  GEMINI API CALL
# ─────────────────────────────────────────────
def call_gemini(prompt: str) -> str:
    """
    Send a prompt to the Gemini API and return the text response.
    Raises RuntimeError on network / API errors.
    """
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.9,
            "topP": 0.95,
            "maxOutputTokens": 2048,
        },
    }
    try:
        response = requests.post(
            GEMINI_API_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        # Navigate the response structure safely
        candidates = data.get("candidates", [])
        if not candidates:
            raise RuntimeError("Gemini returned no candidates.")
        content = candidates[0].get("content", {})
        parts = content.get("parts", [])
        if not parts:
            raise RuntimeError("Gemini returned empty parts.")
        return parts[0].get("text", "").strip()
    except requests.exceptions.Timeout:
        raise RuntimeError("Gemini API request timed out. Check your internet connection.")
    except requests.exceptions.ConnectionError:
        raise RuntimeError("Cannot reach Gemini API. Check your internet connection.")
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response else "unknown"
        raise RuntimeError(f"Gemini API HTTP error {status}: {e}")
    except (KeyError, IndexError, ValueError) as e:
        raise RuntimeError(f"Unexpected Gemini response format: {e}")


# ─────────────────────────────────────────────
#  DYNAMIC GAME GENERATION  (via Gemini)
# ─────────────────────────────────────────────
GENERATION_PROMPT = """
You are the game master for a murder mystery detective game set in a grand English manor.
Generate a unique, creative murder mystery scenario. Return ONLY valid JSON — no markdown, 
no code fences, no explanation, just the raw JSON object.

The JSON must follow this exact schema:

{
  "victim": "Full name of the victim (a noble or notable person)",
  "time_of_death": "A time between 8:00 PM and 11:00 PM",
  "location": "A dramatic room in a manor (e.g. 'the locked library', 'the wine cellar')",
  "discovered_by": "Name of the person who found the body",
  "suspects": [
    {
      "name": "Full name",
      "role": "Their relation to the victim or occupation",
      "motive": "Why they might commit murder (short phrase, e.g. 'stood to inherit a vast fortune')",
      "alibi": "What they CLAIM they were doing at the time of murder",
      "contradiction_key": "A short unique snake_case key, e.g. 'muddy_boots'",
      "contradiction_hint": "A 1-2 sentence revelation that exposes their alibi as a lie, referencing a physical clue",
      "contradiction_clue_label": "A short description of the physical clue that contradicts them (10-15 words)",
      "responses": {
        "where": "How they respond when asked about their whereabouts (1-2 sentences, slightly defensive)",
        "motive": "How they respond when accused of having a motive (1-2 sentences, denying it)",
        "weapon": "How they respond when asked about a weapon (1-2 sentences, denying involvement)",
        "general": "A generic deflection or misdirection response (1-2 sentences)"
      }
    }
  ],
  "clues": [
    "A physical clue found at the scene (include emoji at start, mention the victim by name occasionally)",
    "Another clue",
    "Another clue",
    "Another clue",
    "Another clue",
    "Another clue",
    "Another clue",
    "Another clue"
  ],
  "scene_details": [
    "A detail about the crime scene (5-6 bullet-point style strings)",
    "Detail 2",
    "Detail 3",
    "Detail 4",
    "Detail 5"
  ],
  "timeline": [
    {"time": "7:00 PM", "event": "What happened at this time"},
    {"time": "8:30 PM", "event": "What happened"},
    {"time": "9:00 PM", "event": "What happened"},
    {"time": "9:45 PM", "event": "Estimated time of death"},
    {"time": "10:15 PM", "event": "Body discovered"},
    {"time": "10:20 PM", "event": "Manor sealed, police notified"}
  ]
}

Rules:
- Generate exactly 3 suspects.
- The murderer should be one of the 3 suspects (chosen randomly by you; do NOT reveal which one in any field).
- All alibis should sound plausible but be contradicted by a physical clue.
- Make the scenario unique, dramatic, and atmospheric.
- The victim, suspects, and setting should all feel cohesive.
- Return ONLY the JSON object. No extra text before or after.
"""


def clean_json_response(raw: str) -> str:
    """Strip markdown code fences if Gemini wraps its response."""
    text = raw.strip()
    # Remove ```json ... ``` or ``` ... ```
    if text.startswith("```"):
        lines = text.split("\n")
        # Drop first line (``` or ```json) and last line (```)
        inner_lines = []
        skip_first = True
        for line in lines:
            if skip_first and line.startswith("```"):
                skip_first = False
                continue
            if line.strip() == "```":
                break
            inner_lines.append(line)
        text = "\n".join(inner_lines).strip()
    return text


def generate_game_data() -> dict:
    """
    Call Gemini to generate a full game scenario.
    Returns a parsed dict on success, or raises RuntimeError.
    """
    raw = call_gemini(GENERATION_PROMPT)
    cleaned = clean_json_response(raw)
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"Gemini returned invalid JSON: {e}\n\nRaw response snippet:\n{raw[:400]}"
        )

    # Basic validation
    required_keys = {"victim", "time_of_death", "location", "suspects", "clues"}
    missing = required_keys - set(data.keys())
    if missing:
        raise RuntimeError(f"Gemini response missing keys: {missing}")
    if not isinstance(data["suspects"], list) or len(data["suspects"]) < 2:
        raise RuntimeError("Gemini did not return enough suspects.")
    if not isinstance(data["clues"], list) or len(data["clues"]) < 3:
        raise RuntimeError("Gemini did not return enough clues.")

    return data


def gemini_interrogate(suspect: dict, victim_name: str, question: str) -> str:
    """
    Use Gemini to generate a dynamic in-character response from a suspect.
    Falls back to the pre-generated static response on error.
    """
    prompt = f"""
You are roleplaying as {suspect['name']}, a {suspect['role']} in a murder mystery game.

Context:
- The victim is {victim_name}.
- Your alibi: {suspect['alibi']}
- Your motive (which you're hiding): {suspect['motive']}

The detective has asked you: "{question}"

Respond in character as {suspect['name']}. Be defensive, slightly evasive, and sound like 
a Victorian-era person of your station. Keep the response to 1-3 sentences. 
Do NOT confess or give away your guilt. Do NOT reveal your motive.
Return only your spoken dialogue, no stage directions, no quotes around it.
"""
    try:
        return call_gemini(prompt)
    except RuntimeError:
        # Graceful fallback to static pre-generated response
        rkey = _get_response_key(question)
        return suspect["responses"].get(rkey, suspect["responses"]["general"])


# ─────────────────────────────────────────────
#  HELPER FUNCTIONS
# ─────────────────────────────────────────────

def _get_response_key(question: str) -> str:
    """Map a free-text question to a response category (fallback only)."""
    q = question.lower()
    for category, keywords in QUESTION_KEYWORDS.items():
        for kw in keywords:
            if kw in q:
                return category
    return "general"


def get_suspect(suspects_list: list, name: str) -> Optional[dict]:
    """Return the suspect dict for the given name."""
    for s in suspects_list:
        if s["name"] == name:
            return s
    return None


def check_contradiction(suspect: dict, question: str) -> Optional[str]:
    """
    Return contradiction hint if newly triggered, else None.
    Awards +20 points and records it in session_state.
    """
    tag = suspect["contradiction_key"]
    if tag in st.session_state.contradictions_found:
        return None
    alibi_kws = ["where", "alibi", "were you", "location", "doing", "night", "evening"]
    if any(kw in question.lower() for kw in alibi_kws):
        st.session_state.contradictions_found.add(tag)
        st.session_state.score += 20
        return suspect["contradiction_hint"]
    return None


def score_rating(score: int) -> Tuple[str, str]:
    """Return emoji + label based on score."""
    if score >= 100:
        return "🌟", "MASTER DETECTIVE"
    elif score >= 60:
        return "🔎", "SHARP INVESTIGATOR"
    elif score >= 30:
        return "📋", "ROOKIE DETECTIVE"
    elif score >= 0:
        return "🕵️", "FUMBLING INSPECTOR"
    else:
        return "💀", "DISGRACED INVESTIGATOR"


# ─────────────────────────────────────────────
#  SESSION STATE INITIALISATION
# ─────────────────────────────────────────────

def init_game():
    """
    Set up a brand-new game in session_state.
    Calls Gemini to generate all dynamic content.
    Sets game_generating=True first; the main render
    loop picks this up and shows a loading spinner.
    """
    # Reset everything
    st.session_state.game_started         = False
    st.session_state.game_generating      = True
    st.session_state.game_error           = None
    st.session_state.victim               = None
    st.session_state.murderer_name        = None
    st.session_state.suspects             = []
    st.session_state.clues                = []
    st.session_state.scene_details        = []
    st.session_state.timeline             = []
    st.session_state.time_of_death        = "9:45 PM"
    st.session_state.crime_location       = "the locked study"
    st.session_state.discovered_by        = "the head butler, Mr. Graves"
    st.session_state.contradictions_found = set()
    st.session_state.score                = 0
    st.session_state.game_over            = False
    st.session_state.verdict              = None
    st.session_state.chat_history         = {}


def do_generate():
    """Actually call Gemini and populate session_state with game data."""
    try:
        data = generate_game_data()

        # Assign emojis to suspects
        emojis = SUSPECT_EMOJIS.copy()
        random.shuffle(emojis)
        suspects = data["suspects"]
        for i, s in enumerate(suspects):
            s["emoji"] = emojis[i % len(emojis)]
            # Ensure all required response keys exist
            if "responses" not in s:
                s["responses"] = {}
            for key in ["where", "motive", "weapon", "general"]:
                if key not in s["responses"]:
                    s["responses"][key] = "I have nothing more to say on that matter."

        # Pick a random murderer
        murderer_index = random.randint(0, len(suspects) - 1)
        murderer_name  = suspects[murderer_index]["name"]

        st.session_state.victim          = data["victim"]
        st.session_state.murderer_name   = murderer_name
        st.session_state.suspects        = suspects
        st.session_state.clues           = data["clues"]
        st.session_state.scene_details   = data.get("scene_details", [])
        st.session_state.timeline        = data.get("timeline", [])
        st.session_state.time_of_death   = data.get("time_of_death", "9:45 PM")
        st.session_state.crime_location  = data.get("location", "the locked study")
        st.session_state.discovered_by   = data.get("discovered_by", "the head butler")
        st.session_state.game_generating = False
        st.session_state.game_started    = True

    except RuntimeError as e:
        st.session_state.game_error      = str(e)
        st.session_state.game_generating = False
        st.session_state.game_started    = False


# ── Bootstrap on first load ──
if "game_started" not in st.session_state and "game_generating" not in st.session_state:
    init_game()

# ── Run generation if flagged ──
if st.session_state.get("game_generating", False):
    do_generate()
    st.rerun()

# ─────────────────────────────────────────────
#  ERROR STATE
# ─────────────────────────────────────────────
if st.session_state.get("game_error"):
    st.error(f"⚠️ Failed to generate game: {st.session_state.game_error}")
    st.markdown("**Common causes:**")
    st.markdown("- Invalid or expired Gemini API key")
    st.markdown("- No internet connection")
    st.markdown("- Gemini API quota exceeded")
    if st.button("🔄 Try Again"):
        init_game()
        st.rerun()
    st.stop()

# ─────────────────────────────────────────────
#  LOADING STATE
# ─────────────────────────────────────────────
if not st.session_state.get("game_started", False):
    st.markdown(
        "<div class='loading-box'>"
        "🔮 <strong>Summoning a unique murder mystery via Gemini AI...</strong><br>"
        "<small style='color:#a89060;'>Generating victim, suspects, alibis, clues & contradictions</small>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.stop()

# ─────────────────────────────────────────────
#  ALIASES  (for brevity below)
# ─────────────────────────────────────────────
suspects_list  = st.session_state.suspects
victim_name    = st.session_state.victim

# ─────────────────────────────────────────────
#  SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔍 Blackwood Manor")
    st.markdown("*A Murder Mystery — Powered by Gemini AI*")
    st.divider()

    # Score badge
    st.markdown(
        f'<div class="score-badge">⭐ {st.session_state.score} pts</div>',
        unsafe_allow_html=True,
    )

    # Progress indicators
    total_contradictions = len(suspects_list)
    found = len(st.session_state.contradictions_found)
    st.markdown(f"**🚨 Contradictions found:** {found} / {total_contradictions}")
    # Guard against division by zero
    progress_val = float(found) / float(total_contradictions) if total_contradictions > 0 else 0.0
    st.progress(min(progress_val, 1.0))

    st.divider()

    # Victim info
    st.markdown("### 💀 The Victim")
    st.markdown(f"**{victim_name}**")
    st.markdown(
        f"*Found dead in {st.session_state.crime_location} "
        f"at {st.session_state.time_of_death}*"
    )

    st.divider()

    # Suspects quick reference
    st.markdown("### 👥 Suspects")
    for s in suspects_list:
        interrogated = s["name"] in st.session_state.chat_history
        tick  = "✅" if interrogated else "⬜"
        contra = "🚨" if s["contradiction_key"] in st.session_state.contradictions_found else ""
        st.markdown(f"{tick} {s['emoji']} **{s['name']}** {contra}")

    st.divider()

    # New game button
    if st.button("🔄 New Game (AI)", use_container_width=True):
        # Full reset + regenerate
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        init_game()
        st.rerun()

    st.markdown(
        "<div style='font-size:0.75rem; color:#6a5a30; text-align:center; margin-top:20px;'>"
        "Tip: Ask about alibi, motive, or weapons during interrogation."
        "<br>Each new game is uniquely AI-generated!"
        "</div>",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
#  MAIN AREA  — title
# ─────────────────────────────────────────────
st.markdown(
    "<h1 style='text-align:center; font-size:2.2rem; letter-spacing:3px;'>"
    "🔍 MURDER AT BLACKWOOD MANOR"
    "</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align:center; color:#a89060; font-style:italic; margin-top:-10px;'>"
    "Find the killer. Score points. Solve the case. — <em>Every game uniquely generated by Gemini AI</em>"
    "</p>",
    unsafe_allow_html=True,
)
st.divider()

# ─────────────────────────────────────────────
#  TABS
# ─────────────────────────────────────────────
tab_scene, tab_suspects, tab_interrogate, tab_clues, tab_accuse = st.tabs([
    "📍 Crime Scene",
    "👥 Suspects",
    "🎤 Interrogate",
    "🗂️ Clues",
    "⚖️ Accuse",
])

# ══════════════════════════════════════════════
#  TAB 1 — CRIME SCENE
# ══════════════════════════════════════════════
with tab_scene:
    st.markdown("### 📍 Crime Scene Report")

    st.markdown(f"""
    <div class="crime-banner">
        <h3>🚨 INCIDENT REPORT — BLACKWOOD MANOR</h3>
        <p>
            <strong>Victim:</strong> {victim_name}<br>
            <strong>Location:</strong> {st.session_state.crime_location.capitalize()}, Blackwood Manor<br>
            <strong>Time of Death:</strong> Approximately {st.session_state.time_of_death}<br>
            <strong>Discovered by:</strong> {st.session_state.discovered_by}<br>
            <strong>Circumstances:</strong> The manor is sealed. No one has left the grounds.
            Three suspects have been detained for questioning.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🏚️ Scene Details")
        if st.session_state.scene_details:
            for detail in st.session_state.scene_details:
                st.markdown(f"- {detail}")
        else:
            st.markdown("""
            - The door was locked from the **inside**
            - A half-burned log still smoulders in the fireplace
            - Papers were scattered across the writing desk
            - One chair was overturned near the window
            - An empty wine glass sat on the mantelpiece
            """)

    with col2:
        st.markdown("#### 🕰️ Timeline of Events")
        if st.session_state.timeline:
            for entry in st.session_state.timeline:
                if isinstance(entry, dict):
                    t = entry.get("time", "")
                    e = entry.get("event", "")
                    st.markdown(f"- **{t}** — {e}")
                else:
                    st.markdown(f"- {entry}")
        else:
            st.markdown("""
            - **7:00 PM** — Dinner served in the main hall
            - **8:30 PM** — Guests retire to separate rooms
            - **9:45 PM** — Estimated time of death
            - **10:15 PM** — Body discovered
            - **10:20 PM** — Manor sealed, police notified
            """)

    st.divider()
    st.markdown(
        "<p style='color:#a89060; font-style:italic; text-align:center;'>"
        "Proceed to the Suspects tab to review the detainees, "
        "or use the Interrogate tab to question them."
        "</p>",
        unsafe_allow_html=True,
    )

# ══════════════════════════════════════════════
#  TAB 2 — SUSPECT CARDS
# ══════════════════════════════════════════════
with tab_suspects:
    st.markdown("### 👥 Detained Suspects")
    st.markdown(
        "<p style='color:#a89060;'>Three individuals were present at the manor "
        "and have been unable to provide verifiable alibis.</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    for suspect in suspects_list:
        interrogated = suspect["name"] in st.session_state.chat_history
        contra_found = suspect["contradiction_key"] in st.session_state.contradictions_found
        status_badge = "✅ Interrogated" if interrogated else "⬜ Not yet questioned"
        contra_badge = (
            " &nbsp; 🚨 <span style='color:#ff6666'>Contradiction found</span>"
            if contra_found else ""
        )

        st.markdown(f"""
        <div class="suspect-card">
            <div class="suspect-name">{suspect['emoji']} {suspect['name']}</div>
            <div class="suspect-role">{suspect['role']}</div>
            <div class="suspect-alibi">📜 <em>Alibi:</em> {suspect['alibi']}</div>
            <div style="margin-top:10px; font-size:0.8rem; color:#806040;">
                {status_badge}{contra_badge}
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.markdown(
        "<p style='color:#806040; font-size:0.85rem;'>"
        "⚠️ Motives are withheld until the case is solved."
        "</p>",
        unsafe_allow_html=True,
    )

# ══════════════════════════════════════════════
#  TAB 3 — INTERROGATION
# ══════════════════════════════════════════════
with tab_interrogate:
    st.markdown("### 🎤 Interrogation Room")

    if not suspects_list:
        st.warning("No suspects loaded. Please start a new game.")
    else:
        # Suspect selector
        suspect_names = [s["name"] for s in suspects_list]
        chosen_name = st.selectbox(
            "Select a suspect to interrogate:",
            options=suspect_names,
            format_func=lambda n: (
                f"{get_suspect(suspects_list, n)['emoji']}  {n}"
                if get_suspect(suspects_list, n) else n
            ),
            key="suspect_selector",
        )

        chosen = get_suspect(suspects_list, chosen_name)

        if chosen is None:
            st.error("Suspect not found. Please start a new game.")
        else:
            # Show suspect mini-card
            st.markdown(f"""
            <div class="suspect-card" style="margin-top:12px;">
                <div class="suspect-name">{chosen['emoji']} {chosen['name']}</div>
                <div class="suspect-role">{chosen['role']}</div>
                <div class="suspect-alibi">📜 {chosen['alibi']}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(
                "<p style='color:#a89060; font-size:0.85rem;'>"
                "💡 Try asking about: <em>alibi, motive, weapon, where were you, why, how...</em>"
                "<br>🤖 <em>Responses are dynamically generated by Gemini AI!</em>"
                "</p>",
                unsafe_allow_html=True,
            )

            # Init chat history for this suspect if needed
            if chosen_name not in st.session_state.chat_history:
                st.session_state.chat_history[chosen_name] = []

            # Chat history display
            chat = st.session_state.chat_history[chosen_name]
            if chat:
                st.markdown("#### 📋 Interview Transcript")
                chat_container = st.container()
                with chat_container:
                    for role, text in chat:
                        if role == "detective":
                            st.markdown(
                                f'<div class="chat-label-det">🕵️ Detective</div>'
                                f'<div class="chat-detective">{text}</div>',
                                unsafe_allow_html=True,
                            )
                        elif role == "suspect":
                            st.markdown(
                                f'<div class="chat-label-sus">'
                                f'{chosen["emoji"]} {chosen_name}</div>'
                                f'<div class="chat-suspect">{text}</div>',
                                unsafe_allow_html=True,
                            )
                        elif role == "contradiction":
                            st.markdown(
                                f'<div class="contradiction-box">'
                                f'<div class="contradiction-title">'
                                f'🚨 CONTRADICTION DETECTED! +20 pts</div>'
                                f'{text}'
                                f'</div>',
                                unsafe_allow_html=True,
                            )
            else:
                st.markdown(
                    "<p style='color:#6a5a30; font-style:italic;'>No questions asked yet.</p>",
                    unsafe_allow_html=True,
                )

            st.divider()

            # Question input
            if not st.session_state.game_over:
                with st.form(key=f"question_form_{chosen_name}", clear_on_submit=True):
                    col_q, col_btn = st.columns([5, 1])
                    with col_q:
                        question = st.text_input(
                            "Your question:",
                            placeholder="e.g. Where were you at the time of the murder?",
                            label_visibility="collapsed",
                        )
                    with col_btn:
                        ask_btn = st.form_submit_button("Ask →")

                if ask_btn and question.strip():
                    q = question.strip()
                    # Add detective question
                    st.session_state.chat_history[chosen_name].append(("detective", q))

                    # Get dynamic Gemini response (with static fallback)
                    with st.spinner(f"{chosen['emoji']} {chosen_name} is thinking..."):
                        reply = gemini_interrogate(chosen, victim_name, q)

                    st.session_state.chat_history[chosen_name].append(("suspect", reply))

                    # Check for contradiction
                    contra = check_contradiction(chosen, q)
                    if contra:
                        st.session_state.chat_history[chosen_name].append(
                            ("contradiction", contra)
                        )
                    st.rerun()
            else:
                st.info("The case is closed. Start a new game to interrogate again.")

# ══════════════════════════════════════════════
#  TAB 4 — CLUES
# ══════════════════════════════════════════════
with tab_clues:
    st.markdown("### 🗂️ Evidence Board")
    st.markdown(
        f"<p style='color:#a89060;'>All physical evidence collected from "
        f"Blackwood Manor relating to the death of "
        f"<strong>{victim_name}</strong>.</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    # Build a map of contradiction labels for highlighting
    # Uses the AI-generated contradiction_clue_label field
    contra_label_map: dict[str, str] = {}
    for s in suspects_list:
        key   = s.get("contradiction_key", "")
        label = s.get("contradiction_clue_label", "").lower()
        if key and label:
            contra_label_map[key] = label

    for i, clue in enumerate(st.session_state.clues, start=1):
        # Check if this clue is linked to a found contradiction
        is_hot = False
        for tag, label_fragment in contra_label_map.items():
            # Check if any meaningful word from the label appears in the clue
            label_words = [w for w in label_fragment.split() if len(w) > 4]
            if (
                tag in st.session_state.contradictions_found
                and any(w in clue.lower() for w in label_words)
            ):
                is_hot = True
                break

        if is_hot:
            st.markdown(
                f'<div class="clue-card" style="border-color:#cc4444; background:#1a0808;">'
                f'<span class="clue-number">#{i}</span>'
                f'<span style="color:#ff8888;">{clue}</span>'
                f' &nbsp;<span style="font-size:0.8rem; color:#ff6666;">⚠️ Linked to contradiction</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="clue-card">'
                f'<span class="clue-number">#{i}</span>{clue}'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.divider()
    found_count = len(st.session_state.contradictions_found)
    if found_count == 0:
        st.markdown(
            "<p style='color:#806040; font-style:italic;'>"
            "🔍 No contradictions uncovered yet. Interrogate suspects and "
            "ask about their alibis to find inconsistencies.</p>",
            unsafe_allow_html=True,
        )
    else:
        found_tags = st.session_state.contradictions_found
        st.markdown(
            "<p style='color:#c05050;'>"
            f"🚨 <strong>{found_count}</strong> contradiction(s) uncovered:</p>",
            unsafe_allow_html=True,
        )
        for s in suspects_list:
            if s["contradiction_key"] in found_tags:
                label = s.get("contradiction_clue_label", s["contradiction_key"])
                st.markdown(f"- 🔴 *{label}*")

# ══════════════════════════════════════════════
#  TAB 5 — ACCUSATION
# ══════════════════════════════════════════════
with tab_accuse:
    st.markdown("### ⚖️ Make Your Accusation")

    if st.session_state.game_over and st.session_state.verdict:
        # ── Show verdict ──
        verdict  = st.session_state.verdict
        murderer = st.session_state.murderer_name
        killer   = get_suspect(suspects_list, murderer)

        if killer is None:
            st.error("Game state error: murderer not found. Please start a new game.")
            st.stop()

        emoji, rating = score_rating(st.session_state.score)

        if verdict == "correct":
            st.markdown(f"""
            <div class="verdict-correct">
                <h2>🎉 CASE SOLVED!</h2>
                <p style="font-size:1.1rem;">
                    Your accusation was <strong>correct</strong>.<br>
                    <strong>{murderer}</strong> is the murderer.
                </p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="verdict-wrong">
                <h2>❌ WRONG ACCUSATION</h2>
                <p style="font-size:1.1rem;">
                    The real murderer was <strong>{murderer}</strong>.<br>
                    They escaped while you pointed at the wrong person.
                </p>
            </div>
            """, unsafe_allow_html=True)

        st.divider()

        # Reveal details
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.markdown("#### 🔎 The Truth Revealed")
            st.markdown(f"**Murderer:** {killer['emoji']} {murderer}")
            st.markdown(f"**Motive:** They {killer['motive']}.")
            st.markdown(f"**Alibi (false):** {killer['alibi']}")
            st.markdown(f"**Contradiction:** {killer['contradiction_hint']}")
        with col_r2:
            st.markdown("#### 🏅 Final Score")
            st.markdown(
                f'<div class="score-badge" style="font-size:2rem;">'
                f'{emoji} {st.session_state.score} pts'
                f'</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f"<p style='text-align:center; color:#c9a84c; font-size:1.1rem;'>"
                f"<strong>{rating}</strong></p>",
                unsafe_allow_html=True,
            )

        st.divider()
        if st.button("🔄 Play Again (New AI Game)", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            init_game()
            st.rerun()

    else:
        # ── Accusation form ──
        st.markdown(
            f"<p style='color:#a89060;'>You have gathered enough evidence. "
            f"Who do you believe murdered <strong>{victim_name}</strong>?</p>",
            unsafe_allow_html=True,
        )

        # Show score summary before accusing
        found = len(st.session_state.contradictions_found)
        total = len(suspects_list)
        st.markdown(f"""
        <div style='background:#1a1208; border:1px solid #5a4010; border-radius:8px;
                    padding:14px 18px; margin-bottom:18px;'>
            <strong style='color:#c9a84c;'>📊 Your current standing</strong><br>
            <span style='color:#a89060;'>Score: {st.session_state.score} pts &nbsp;|&nbsp;
            Contradictions found: {found}/{total} &nbsp;|&nbsp;
            Suspects interrogated: {len(st.session_state.chat_history)}/{total}</span>
        </div>
        """, unsafe_allow_html=True)

        if found < total:
            st.warning(
                f"⚠️ You've only found {found} of {total} contradictions. "
                "Consider interrogating more suspects before accusing!"
            )

        # Guard: ensure we have suspects to display
        if not suspects_list:
            st.error("No suspects available. Please start a new game.")
        else:
            suspect_choice = st.radio(
                "Select the murderer:",
                options=[s["name"] for s in suspects_list],
                format_func=lambda n: (
                    f"{get_suspect(suspects_list, n)['emoji']}  {n}  "
                    f"—  {get_suspect(suspects_list, n)['role']}"
                    if get_suspect(suspects_list, n) else n
                ),
                key="accusation_radio",
            )

            st.markdown("<br>", unsafe_allow_html=True)

            col_acc, col_space = st.columns([2, 3])
            with col_acc:
                if st.button("⚖️ Make Accusation", use_container_width=True):
                    if suspect_choice == st.session_state.murderer_name:
                        st.session_state.score  += 50
                        st.session_state.verdict = "correct"
                    else:
                        st.session_state.score  -= 20
                        st.session_state.verdict = "wrong"
                    st.session_state.game_over = True
                    st.rerun()

            st.markdown(
                "<p style='color:#6a5a30; font-size:0.82rem; margin-top:10px;'>"
                "⚠️ Correct accusation: +50 pts &nbsp;|&nbsp; Wrong accusation: −20 pts"
                "</p>",
                unsafe_allow_html=True,
            )