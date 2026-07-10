import streamlit as st
from datetime import datetime
import json
import os
import base64
import html
import re
from textwrap import dedent
from pathlib import Path

st.set_page_config(
    page_title="Sistem Kontrol Wisuda - Ahlan Herpindo",
    page_icon="⚙️",
    layout="wide"
)

# Streamlit Markdown dapat menganggap HTML multiline yang berindentasi sebagai
# blok kode. Pembungkus ini merapikan indentasi dan menghapus jeda antartag.
_original_markdown = st.markdown

def cleaned_markdown(body, *args, **kwargs):
    if isinstance(body, str):
        body = dedent(body).strip()
        if kwargs.get("unsafe_allow_html", False):
            body = re.sub(r">\s+<", "><", body)
    return _original_markdown(body, *args, **kwargs)

st.markdown = cleaned_markdown

# ── Parameter URL ─────────────────────────────────────
params = st.query_params
nama_tamu_url = params.get("tamu", "")
nama_tamu_aman = html.escape(str(nama_tamu_url), quote=True)

# ── Inisialisasi status sesi ─────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "splash"
if "owner_unlocked" not in st.session_state:
    st.session_state.owner_unlocked = False
if "musik_mulai" not in st.session_state:
    st.session_state.musik_mulai = False

# ── Autentikasi pemilik ──────────────────────────────
OWNER_URL_KEY  = "ahlan2026"
OWNER_PASSWORD = "ahlan123"

if params.get("owner", "") == OWNER_URL_KEY:
    st.session_state.owner_url_valid = True
else:
    if "owner_url_valid" not in st.session_state:
        st.session_state.owner_url_valid = False

is_owner = st.session_state.owner_url_valid and st.session_state.owner_unlocked

# ── Jalur file dan folder ────────────────────────────
UCAPAN_FILE = "ucapan.json"
MUSIC_FILE  = "music.mp3"
PHOTOS_FILE = "photos.json"
PHOTOS_DIR  = "foto_wisuda"
Path(PHOTOS_DIR).mkdir(exist_ok=True)

# ═════════════════════════════════════════════════════
# FUNGSI BANTU
# ═════════════════════════════════════════════════════

def autoplay_audio(filepath: str):
    """Menampilkan pemutar musik yang tetap dapat digunakan saat autoplay diblokir browser."""
    if not os.path.exists(filepath):
        st.warning(
            f"File musik tidak ditemukan. Pastikan file bernama {MUSIC_FILE} "
            "berada satu folder dengan app.py."
        )
        return

    file_size = os.path.getsize(filepath)
    MAX_AUDIO_SIZE = int(10 * 1024 * 1024)

    if file_size > MAX_AUDIO_SIZE:
        st.warning("Ukuran file musik terlalu besar. Gunakan MP3 di bawah 10 MB.")
        return

    st.markdown(
        """
        <div style="
            margin:.4rem 0 .75rem;
            color:#72F1B8;
            font-family:'Share Tech Mono',monospace;
            font-size:.68rem;
            letter-spacing:.08em;
            text-transform:uppercase;">
            Musik Latar Undangan
        </div>
        """,
        unsafe_allow_html=True
    )

    # Browser dapat memblokir autoplay dengan suara. Pemutar tetap ditampilkan
    # agar pengguna dapat menekan tombol Play secara manual.
    st.audio(
        filepath,
        format="audio/mpeg",
        loop=True,
        autoplay=True
    )


def mute_button_html():
    # Tidak lagi diperlukan karena kontrol play/pause tersedia pada st.audio.
    return ""


def muat_ucapan():
    if os.path.exists(UCAPAN_FILE):
        with open(UCAPAN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def simpan_ucapan(data):
    with open(UCAPAN_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def muat_photos():
    if os.path.exists(PHOTOS_FILE):
        with open(PHOTOS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def simpan_photos(data):
    with open(PHOTOS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def upload_foto(uploaded_files, pengunggah="Ahlan"):
    photos = muat_photos()
    saved  = 0
    for uf in uploaded_files:
        ext      = uf.name.rsplit(".", 1)[-1].lower()
        ts       = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{ts}.{ext}"
        filepath = os.path.join(PHOTOS_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(uf.read())
        photos.insert(0, {
            "filename"  : filename,
            "pengunggah": pengunggah.strip() or "Ahlan",
            "waktu"     : datetime.now().strftime("%d %b %Y, %H:%M"),
        })
        saved += 1
    simpan_photos(photos)
    return saved

# ═════════════════════════════════════════════════════
# CSS UTAMA — DASBOR KONTROL INDUSTRI
# ═════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;600;700&family=Share+Tech+Mono&display=swap');

:root {
    --bg: #070B0D;
    --surface: #0E1518;
    --surface-2: #121C20;
    --panel: rgba(16, 27, 31, .94);
    --line: #24353B;
    --line-bright: #36535C;
    --text: #E7F1F2;
    --muted: #7F969B;
    --green: #72F1B8;
    --green-2: #2FD69B;
    --cyan: #66D9EF;
    --amber: #FFC857;
    --orange: #FF8A4C;
    --red: #FF5D73;
}

html, body, [class*="css"] {
    font-family: 'Rajdhani', sans-serif;
    -webkit-text-size-adjust: 100%;
    text-size-adjust: 100%;
}

.stApp {
    min-height: 100vh;
    color: var(--text);
    background:
        linear-gradient(rgba(102,217,239,.028) 1px, transparent 1px),
        linear-gradient(90deg, rgba(102,217,239,.028) 1px, transparent 1px),
        radial-gradient(circle at 15% 10%, rgba(47,214,155,.08), transparent 32%),
        radial-gradient(circle at 85% 20%, rgba(102,217,239,.07), transparent 28%),
        #070B0D;
    background-size: 34px 34px, 34px 34px, auto, auto, auto;
}

[data-testid="stHeader"] {
    background: rgba(7,11,13,.76);
    backdrop-filter: blur(10px);
}

.block-container {
    max-width: 1120px;
    padding-top: 1.7rem;
    padding-bottom: 3rem;
}

#MainMenu, footer {
    visibility: hidden;
}

/* ── Scan line overlay ── */
.stApp::after {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 999;
    opacity: .13;
    background: repeating-linear-gradient(
        to bottom,
        rgba(255,255,255,.025) 0,
        rgba(255,255,255,.025) 1px,
        transparent 1px,
        transparent 4px
    );
}

/* ── Animation ── */
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(16px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes bootIn {
    from { opacity: 0; filter: blur(4px); transform: scale(.985); }
    to   { opacity: 1; filter: blur(0); transform: scale(1); }
}
@keyframes pulseLight {
    0%, 100% { opacity: .45; box-shadow: 0 0 4px currentColor; }
    50% { opacity: 1; box-shadow: 0 0 16px currentColor; }
}
@keyframes progressSweep {
    from { width: 0; }
    to { width: 100%; }
}
@keyframes borderPulse {
    0%, 100% { border-color: rgba(47,214,155,.28); }
    50% { border-color: rgba(47,214,155,.72); }
}

.anim-fade-up   { animation: fadeUp .5s ease both; }
.anim-fade-up-2 { animation: fadeUp .5s ease .08s both; }
.anim-fade-up-3 { animation: fadeUp .5s ease .16s both; }
.anim-fade-up-4 { animation: fadeUp .5s ease .24s both; }
.anim-fade-up-5 { animation: fadeUp .5s ease .32s both; }
.anim-fade-in   { animation: bootIn .65s ease both; }
.photo-s1 { animation: fadeUp .45s ease both; }
.photo-s2 { animation: fadeUp .45s ease .07s both; }
.photo-s3 { animation: fadeUp .45s ease .14s both; }

/* ── Global typography ── */
.system-mono {
    font-family: 'Share Tech Mono', monospace;
}

.system-title {
    margin: 0;
    color: var(--text);
    font-family: 'Rajdhani', sans-serif;
    font-size: clamp(2rem, 5vw, 4.4rem);
    font-weight: 700;
    letter-spacing: -.025em;
    line-height: .95;
    text-transform: uppercase;
}

.system-subtitle {
    color: var(--green);
    font-family: 'Share Tech Mono', monospace;
    font-size: .74rem;
    letter-spacing: .16em;
    text-transform: uppercase;
}

/* ── Top system bar ── */
.system-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: .8rem;
    margin-bottom: 1rem;
    padding: .65rem .9rem;
    border: 1px solid var(--line);
    border-radius: 6px;
    background: rgba(14,21,24,.86);
    box-shadow: inset 0 1px 0 rgba(255,255,255,.025);
}

.system-bar-left,
.system-bar-right {
    display: flex;
    align-items: center;
    gap: .65rem;
    flex-wrap: wrap;
}

.status-light {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    color: var(--green);
    background: currentColor;
    animation: pulseLight 1.9s ease-in-out infinite;
}

.status-light.amber {
    color: var(--amber);
}

.system-label {
    color: var(--muted);
    font-family: 'Share Tech Mono', monospace;
    font-size: .66rem;
    letter-spacing: .08em;
    text-transform: uppercase;
}

.system-value {
    color: var(--text);
    font-family: 'Share Tech Mono', monospace;
    font-size: .68rem;
    letter-spacing: .05em;
}

/* ── Splash control unit ── */
.control-unit {
    position: relative;
    overflow: hidden;
    padding: clamp(1.2rem, 4vw, 2.5rem);
    border: 1px solid var(--line-bright);
    border-radius: 8px;
    background:
        linear-gradient(135deg, rgba(255,255,255,.018), transparent 45%),
        rgba(12,20,23,.97);
    box-shadow:
        0 24px 80px rgba(0,0,0,.42),
        inset 0 1px 0 rgba(255,255,255,.04);
    animation: bootIn .7s ease both, borderPulse 4s ease-in-out infinite;
}

.control-unit::before {
    content: "UNIT KONTROL / WISUDA-2026";
    position: absolute;
    top: 14px;
    right: 18px;
    color: #48616A;
    font-family: 'Share Tech Mono', monospace;
    font-size: .58rem;
    letter-spacing: .1em;
}

.control-unit::after {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    width: 5px;
    height: 100%;
    background: linear-gradient(var(--green), var(--cyan));
    box-shadow: 0 0 20px rgba(47,214,155,.35);
}

.boot-badge {
    display: inline-flex;
    align-items: center;
    gap: .5rem;
    margin-bottom: 1rem;
    padding: .36rem .62rem;
    color: var(--green);
    border: 1px solid rgba(47,214,155,.35);
    border-radius: 4px;
    background: rgba(47,214,155,.07);
    font-family: 'Share Tech Mono', monospace;
    font-size: .66rem;
    letter-spacing: .12em;
    text-transform: uppercase;
}

.boot-badge::before {
    content: "";
    width: 7px;
    height: 7px;
    border-radius: 50%;
    color: var(--green);
    background: currentColor;
    animation: pulseLight 1.8s infinite;
}

/* ── Hero metadata ── */
.hero-grid {
    display: grid;
    grid-template-columns: 1.45fr .8fr;
    gap: 1rem;
    align-items: stretch;
    margin-top: 1.4rem;
}

.hero-primary,
.hero-secondary {
    padding: 1.1rem;
    border: 1px solid var(--line);
    border-radius: 6px;
    background: rgba(255,255,255,.015);
}

.hero-name {
    margin: .25rem 0 .4rem;
    color: var(--text);
    font-size: clamp(2rem, 6vw, 4.9rem);
    font-weight: 700;
    letter-spacing: -.04em;
    line-height: .86;
    text-transform: uppercase;
}

.hero-degree {
    display: inline-block;
    margin-top: .8rem;
    padding: .3rem .55rem;
    color: #07110E;
    border-radius: 3px;
    background: var(--green);
    font-family: 'Share Tech Mono', monospace;
    font-size: .7rem;
    font-weight: 700;
    letter-spacing: .09em;
}

.data-row {
    display: grid;
    grid-template-columns: 92px 1fr;
    gap: .7rem;
    padding: .55rem 0;
    border-bottom: 1px solid rgba(54,83,92,.55);
}

.data-row:last-child {
    border-bottom: 0;
}

.data-key {
    color: var(--muted);
    font-family: 'Share Tech Mono', monospace;
    font-size: .62rem;
    letter-spacing: .08em;
    text-transform: uppercase;
}

.data-value {
    color: var(--text);
    font-family: 'Share Tech Mono', monospace;
    font-size: .73rem;
    text-align: right;
}

/* ── KPI and process cards ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: .7rem;
    margin: 1rem 0;
}

.kpi-card {
    min-height: 118px;
    padding: .9rem;
    border: 1px solid var(--line);
    border-radius: 6px;
    background: var(--panel);
    box-shadow: inset 0 1px 0 rgba(255,255,255,.025);
}

.kpi-index {
    color: #496068;
    font-family: 'Share Tech Mono', monospace;
    font-size: .58rem;
    letter-spacing: .1em;
}

.kpi-value {
    margin: .55rem 0 .1rem;
    color: var(--green);
    font-family: 'Share Tech Mono', monospace;
    font-size: clamp(1.25rem, 3vw, 2rem);
    font-weight: 700;
    line-height: 1;
}

.kpi-card.amber .kpi-value { color: var(--amber); }
.kpi-card.cyan .kpi-value { color: var(--cyan); }
.kpi-card.orange .kpi-value { color: var(--orange); }

.kpi-label {
    color: var(--muted);
    font-size: .72rem;
    font-weight: 600;
    letter-spacing: .07em;
    text-transform: uppercase;
}

.progress-track {
    height: 5px;
    margin-top: .8rem;
    overflow: hidden;
    border-radius: 99px;
    background: #172429;
}

.progress-fill {
    height: 100%;
    width: 100%;
    border-radius: inherit;
    background: linear-gradient(90deg, var(--green-2), var(--green));
    box-shadow: 0 0 10px rgba(47,214,155,.42);
    animation: progressSweep 1.15s ease both;
}

/* ── General industrial panel ── */
.panel {
    position: relative;
    margin: .9rem 0;
    padding: 1.15rem 1.2rem;
    border: 1px solid var(--line);
    border-radius: 6px;
    background: var(--panel);
    box-shadow:
        0 14px 34px rgba(0,0,0,.18),
        inset 0 1px 0 rgba(255,255,255,.02);
}

.panel::before {
    content: attr(data-panel);
    position: absolute;
    top: 9px;
    right: 12px;
    color: #40545B;
    font-family: 'Share Tech Mono', monospace;
    font-size: .52rem;
    letter-spacing: .12em;
}

.panel-heading {
    margin: 0 0 .9rem;
    color: var(--text);
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: .055em;
    text-transform: uppercase;
}

.panel-heading span {
    color: var(--green);
}

.section-heading {
    margin: 1.25rem 0 .55rem;
    color: var(--text);
    font-family: 'Rajdhani', sans-serif;
    font-size: 1.25rem;
    font-weight: 700;
    letter-spacing: .06em;
    text-transform: uppercase;
}

.section-heading::before {
    content: "// ";
    color: var(--green);
    font-family: 'Share Tech Mono', monospace;
}

/* ── Guest panel ── */
.guest-terminal {
    margin: .85rem 0;
    padding: .9rem 1rem;
    border: 1px solid rgba(102,217,239,.28);
    border-left: 4px solid var(--cyan);
    border-radius: 4px;
    background: rgba(102,217,239,.045);
}

.guest-terminal .prompt {
    color: var(--cyan);
    font-family: 'Share Tech Mono', monospace;
    font-size: .65rem;
    letter-spacing: .08em;
}

.guest-terminal .guest-name {
    margin-top: .25rem;
    color: var(--text);
    font-size: 1.3rem;
    font-weight: 700;
}

/* ── Forms ── */
label, .stTextInput label, .stTextArea label, .stFileUploader label {
    color: var(--green) !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: .72rem !important;
    font-weight: 700 !important;
    letter-spacing: .06em !important;
    text-transform: uppercase !important;
}

.stTextInput input,
.stTextArea textarea {
    color: var(--text) !important;
    border: 1px solid var(--line-bright) !important;
    border-radius: 4px !important;
    background: #0A1012 !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 15px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: var(--green-2) !important;
    box-shadow: 0 0 0 1px rgba(47,214,155,.18) !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #53676D !important;
}

/* ── Buttons ── */
.stButton > button,
.stFormSubmitButton > button {
    width: 100%;
    min-height: 46px;
    padding: .7rem 1.2rem;
    color: #06110D !important;
    border: 1px solid var(--green);
    border-radius: 4px;
    background: linear-gradient(135deg, var(--green-2), var(--green));
    box-shadow: 0 0 20px rgba(47,214,155,.16);
    font-family: 'Share Tech Mono', monospace;
    font-size: .73rem;
    font-weight: 700;
    letter-spacing: .08em;
    text-transform: uppercase;
    transition: transform .18s, box-shadow .18s, filter .18s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    color: #06110D !important;
    filter: brightness(1.06);
    transform: translateY(-1px);
    box-shadow: 0 0 27px rgba(47,214,155,.27);
}

.stButton > button:active,
.stFormSubmitButton > button:active {
    transform: translateY(1px);
}

/* ── Information values ── */
.info-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: .7rem;
}

.info-cell {
    padding: .9rem;
    border: 1px solid var(--line);
    border-radius: 4px;
    background: rgba(255,255,255,.012);
}

.info-label {
    margin-bottom: .4rem;
    color: var(--muted);
    font-family: 'Share Tech Mono', monospace;
    font-size: .6rem;
    letter-spacing: .09em;
    text-transform: uppercase;
}

.info-value {
    color: var(--text);
    font-size: 1rem;
    font-weight: 600;
    line-height: 1.35;
}

/* ── Countdown ── */
.countdown-box {
    margin: 1rem 0;
    padding: 1.25rem;
    border: 1px solid rgba(255,200,87,.32);
    border-radius: 6px;
    background:
        linear-gradient(135deg, rgba(255,200,87,.04), transparent),
        var(--panel);
}

.countdown-title {
    margin-bottom: 1rem;
    color: var(--amber);
    font-family: 'Share Tech Mono', monospace;
    font-size: .66rem;
    font-weight: 700;
    letter-spacing: .1em;
    text-align: center;
    text-transform: uppercase;
}

.countdown-numbers {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: clamp(.25rem, 2vw, .75rem);
    flex-wrap: nowrap;
}

.count-item {
    min-width: 70px;
    padding: .7rem .55rem;
    border: 1px solid #39484D;
    border-radius: 4px;
    background: #080D0F;
    text-align: center;
}

.count-num {
    display: block;
    color: var(--amber);
    font-family: 'Share Tech Mono', monospace;
    font-size: clamp(1.55rem, 5vw, 2.65rem);
    font-weight: 700;
    line-height: 1;
    text-shadow: 0 0 13px rgba(255,200,87,.28);
}

.count-label {
    display: block;
    margin-top: .35rem;
    color: var(--muted);
    font-family: 'Share Tech Mono', monospace;
    font-size: .52rem;
    letter-spacing: .08em;
    text-transform: uppercase;
}

.count-sep {
    color: #5D6F75;
    font-family: 'Share Tech Mono', monospace;
    font-size: 1.4rem;
}

/* ── Gallery ── */
.stImage img {
    border: 1px solid var(--line-bright);
    border-radius: 3px;
    box-shadow: 0 10px 24px rgba(0,0,0,.28);
    filter: saturate(.9) contrast(1.03);
}

.empty-monitor {
    margin: .7rem 0;
    padding: 2.2rem 1rem;
    border: 1px dashed #395057;
    border-radius: 5px;
    background:
        linear-gradient(rgba(102,217,239,.02) 1px, transparent 1px),
        linear-gradient(90deg, rgba(102,217,239,.02) 1px, transparent 1px),
        #0B1215;
    background-size: 18px 18px;
    text-align: center;
}

.empty-monitor .code {
    color: var(--amber);
    font-family: 'Share Tech Mono', monospace;
    font-size: .68rem;
    letter-spacing: .09em;
}

.empty-monitor .title {
    margin-top: .35rem;
    color: var(--text);
    font-size: 1rem;
    font-weight: 700;
}

/* ── Message log ── */
.ucapan-item {
    margin-bottom: .6rem;
    padding: .85rem .95rem;
    border: 1px solid var(--line);
    border-left: 3px solid var(--green-2);
    border-radius: 3px;
    background: rgba(14,21,24,.9);
    animation: fadeUp .4s ease both;
}

.ucapan-nama {
    color: var(--green);
    font-family: 'Share Tech Mono', monospace;
    font-size: .68rem;
    font-weight: 700;
}

.ucapan-teks {
    margin-top: .28rem;
    color: var(--text);
    font-size: .9rem;
    line-height: 1.55;
}

.ucapan-waktu {
    margin-top: .28rem;
    color: #53676D;
    font-family: 'Share Tech Mono', monospace;
    font-size: .58rem;
}

.ucapan-locked {
    padding: 1.2rem 1rem;
    border: 1px dashed #395057;
    border-radius: 4px;
    background: rgba(255,255,255,.012);
    text-align: center;
}

/* ── Dividers and footer ── */
.divider {
    margin: .8rem 0;
    color: #3F555D;
    text-align: center;
    font-family: 'Share Tech Mono', monospace;
    font-size: .62rem;
    letter-spacing: .17em;
}

.quote-text {
    color: #C9D6D8;
    font-family: 'Share Tech Mono', monospace;
    font-size: .83rem;
    line-height: 1.75;
}

.footer-dashboard {
    margin-top: 1.4rem;
    padding: 1rem;
    border-top: 1px solid var(--line);
    color: #60767C;
    font-family: 'Share Tech Mono', monospace;
    font-size: .62rem;
    letter-spacing: .08em;
    text-align: center;
}

/* ── Streamlit notifications ── */
[data-testid="stAlert"] {
    border-radius: 4px;
}

/* ── Responsive ── */
@media (max-width: 850px) {
    .hero-grid {
        grid-template-columns: 1fr;
    }
    .kpi-grid {
        grid-template-columns: repeat(2, 1fr);
    }
    .info-grid {
        grid-template-columns: 1fr;
    }
}

@media (max-width: 520px) {
    .block-container {
        padding-top: .8rem;
        padding-left: .75rem;
        padding-right: .75rem;
    }
    .system-bar {
        align-items: flex-start;
        flex-direction: column;
    }
    .kpi-grid {
        grid-template-columns: 1fr 1fr;
        gap: .45rem;
    }
    .kpi-card {
        min-height: 102px;
        padding: .7rem;
    }
    .data-row {
        grid-template-columns: 74px 1fr;
    }
    .count-item {
        min-width: 48px;
        padding: .55rem .25rem;
    }
    .count-sep {
        font-size: 1rem;
    }
    .control-unit {
        padding: 1.25rem .9rem;
    }
    .control-unit::before {
        display: none;
    }
}
</style>
""", unsafe_allow_html=True)


# ═════════════════════════════════════════════════════
# KOMPONEN ANTARMUKA YANG DAPAT DIGUNAKAN ULANG
# ═════════════════════════════════════════════════════

def render_system_bar(screen_code: str):
    st.markdown(
        f"""
        <div class="system-bar anim-fade-in">
            <div class="system-bar-left">
                <span class="status-light"></span>
                <span class="system-label">Sistem</span>
                <span class="system-value">KONTROL-WISUDA / AKTIF</span>
            </div>
            <div class="system-bar-right">
                <span class="status-light amber"></span>
                <span class="system-label">Layar</span>
                <span class="system-value">{screen_code}</span>
                <span class="system-label">Unit</span>
                <span class="system-value">AHLAN-HERPINDO</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ═════════════════════════════════════════════════════
# HALAMAN PEMBUKA — LAYAR AWAL
# ═════════════════════════════════════════════════════
if st.session_state.page == "splash":

    render_system_bar("AWAL-01")

    guest_block = ""
    if nama_tamu_aman:
        guest_block = f"""
        <div class="guest-terminal">
            <div class="prompt">&gt; AKSES DIBERIKAN UNTUK TAMU UNDANGAN</div>
            <div class="guest-name">{nama_tamu_aman}</div>
        </div>
        """

    st.markdown(
        f"""
        <div class="control-unit">
            <div class="boot-badge">Sistem Siap · Undangan Wisuda Tersedia</div>

            <div class="system-subtitle">Sistem Kontrol Wisuda Teknik Industri</div>
            <div class="hero-grid">
                <div class="hero-primary">
                    <div class="system-label">Wisudawan Terverifikasi</div>
                    <div class="hero-name">Ahlan<br>Herpindo</div>
                    <div class="hero-degree">GELAR DIPEROLEH · S.T.</div>
                    {guest_block}
                </div>

                <div class="hero-secondary">
                    <div class="data-row">
                        <span class="data-key">Program Studi</span>
                        <span class="data-value">S1 TEKNIK INDUSTRI</span>
                    </div>
                    <div class="data-row">
                        <span class="data-key">Institusi</span>
                        <span class="data-value">UNIVERSITAS ANDALAS</span>
                    </div>
                    <div class="data-row">
                        <span class="data-key">Tanggal</span>
                        <span class="data-value">12 JUL 2026</span>
                    </div>
                    <div class="data-row">
                        <span class="data-key">Waktu</span>
                        <span class="data-value">14:00–16:00 WIB</span>
                    </div>
                    <div class="data-row">
                        <span class="data-key">Status</span>
                        <span class="data-value" style="color:#72F1B8;">SIAP UNTUK WISUDA</span>
                    </div>
                </div>
            </div>

            <div class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-index">PROSES_01</div>
                    <div class="kpi-value">100%</div>
                    <div class="kpi-label">Proses Akademik</div>
                    <div class="progress-track"><div class="progress-fill"></div></div>
                </div>
                <div class="kpi-card cyan">
                    <div class="kpi-index">PROSES_02</div>
                    <div class="kpi-value">S.T.</div>
                    <div class="kpi-label">Gelar Akademik</div>
                </div>
                <div class="kpi-card amber">
                    <div class="kpi-index">PROSES_03</div>
                    <div class="kpi-value">SIAP</div>
                    <div class="kpi-label">Status Wisuda</div>
                </div>
                <div class="kpi-card orange">
                    <div class="kpi-index">PROSES_04</div>
                    <div class="kpi-value">LANJUT</div>
                    <div class="kpi-label">Tahap Karier</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.6, 1])
    with col2:
        if st.button("Buka Undangan", key="btn_buka", use_container_width=True):
            st.session_state.page = "main"
            st.session_state.musik_mulai = True
            st.rerun()

    st.markdown(
        '<div class="footer-dashboard">ID SISTEM: WISUDA-2026-AH · UNIT UNIVERSITAS: UNAND · SELURUH PARAMETER NORMAL</div>',
        unsafe_allow_html=True
    )


# ═════════════════════════════════════════════════════
# HALAMAN UTAMA — RUANG KONTROL
# ═════════════════════════════════════════════════════
elif st.session_state.page == "main":

    if st.session_state.musik_mulai:
        autoplay_audio(MUSIC_FILE)

    render_system_bar("KONTROL-02")

    st.markdown(
        """
        <div class="anim-fade-up" style="margin:.35rem 0 1rem;">
            <div class="system-subtitle">Pusat Kontrol Wisuda</div>
            <h1 class="system-title">Proses<br>Selesai.</h1>
            <div style="margin-top:.8rem;color:#7F969B;font-family:'Share Tech Mono',monospace;font-size:.72rem;line-height:1.7;">
                SIKLUS AKADEMIK SELESAI &nbsp; / &nbsp; TAHAP PROFESIONAL BARU DIMULAI
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if nama_tamu_aman:
        st.markdown(
            f"""
            <div class="guest-terminal anim-fade-up-2">
                <div class="prompt">&gt; TAMU TERDAFTAR / AKSES UNDANGAN</div>
                <div class="guest-name">{nama_tamu_aman}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # ── KPI SUMMARY ──────────────────────────────────
    st.markdown(
        """
        <div class="kpi-grid anim-fade-up-2">
            <div class="kpi-card">
                <div class="kpi-index">KPI-A01</div>
                <div class="kpi-value">100%</div>
                <div class="kpi-label">Penyelesaian Akademik</div>
                <div class="progress-track"><div class="progress-fill"></div></div>
            </div>
            <div class="kpi-card cyan">
                <div class="kpi-index">KPI-A02</div>
                <div class="kpi-value">S.T.</div>
                <div class="kpi-label">Gelar Diperoleh</div>
            </div>
            <div class="kpi-card amber">
                <div class="kpi-index">KPI-A03</div>
                <div class="kpi-value">12 JUL</div>
                <div class="kpi-label">Tanggal Wisuda</div>
            </div>
            <div class="kpi-card orange">
                <div class="kpi-index">KPI-A04</div>
                <div class="kpi-value">SIAP</div>
                <div class="kpi-label">Tahap Berikutnya</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ── GRADUATE PROFILE ─────────────────────────────
    st.markdown(
        """
        <div class="panel anim-fade-up-3" data-panel="PROFILE / UNIT-01">
            <div class="panel-heading"><span>01.</span> Identitas Wisudawan</div>
            <div class="hero-grid" style="margin-top:0;">
                <div class="hero-primary">
                    <div class="system-label">Identitas Utama</div>
                    <div class="hero-name" style="font-size:clamp(2rem,5vw,4.2rem);">Ahlan<br>Herpindo</div>
                    <div class="hero-degree">SARJANA TEKNIK · S.T.</div>
                </div>
                <div class="hero-secondary">
                    <div class="data-row">
                        <span class="data-key">Program Studi</span>
                        <span class="data-value">TEKNIK INDUSTRI</span>
                    </div>
                    <div class="data-row">
                        <span class="data-key">Kampus</span>
                        <span class="data-value">UNIVERSITAS ANDALAS</span>
                    </div>
                    <div class="data-row">
                        <span class="data-key">Hasil</span>
                        <span class="data-value" style="color:#72F1B8;">SELESAI</span>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ── PANEL PEMILIK ────────────────────────────────
    if st.session_state.owner_url_valid:
        if not st.session_state.owner_unlocked:
            with st.expander("AKSES PANEL PEMILIK"):
                pw_input = st.text_input("Kata sandi keamanan", type="password", key="pw_input")
                if st.button("Masuk ke Panel Pemilik", key="btn_login"):
                    if pw_input == OWNER_PASSWORD:
                        st.session_state.owner_unlocked = True
                        st.rerun()
                    else:
                        st.error("AKSES DITOLAK: kata sandi tidak sesuai.")
        else:
            with st.expander("KONTROL MEDIA PEMILIK", expanded=True):
                with st.form("upload_foto_form", clear_on_submit=True):
                    uploaded_files = st.file_uploader(
                        "Unggah foto wisuda",
                        type=["jpg", "jpeg", "png"],
                        accept_multiple_files=True,
                        key="foto_upload"
                    )
                    submit_foto = st.form_submit_button(
                        "Unggah Foto",
                        use_container_width=True
                    )
                if submit_foto:
                    if uploaded_files:
                        jumlah = upload_foto(uploaded_files, pengunggah="Ahlan")
                        st.success(f"{jumlah} foto berhasil ditambahkan.")
                        st.rerun()
                    else:
                        st.warning("Pilih foto terlebih dahulu.")
                if st.button("Keluar dari Panel Pemilik", key="btn_logout"):
                    st.session_state.owner_unlocked = False
                    st.rerun()

    # ── GALERI FOTO ──────────────────────────────────
    st.markdown('<p class="section-heading anim-fade-up">Galeri Foto Wisuda</p>', unsafe_allow_html=True)

    photos_meta = muat_photos()
    if photos_meta:
        cols = st.columns(3)
        stagger_cls = ["photo-s1", "photo-s2", "photo-s3"]
        for i, meta in enumerate(photos_meta[:12]):
            filepath = os.path.join(PHOTOS_DIR, meta["filename"])
            if os.path.exists(filepath):
                with cols[i % 3]:
                    st.markdown(
                        f'<div class="{stagger_cls[i % 3]}">',
                        unsafe_allow_html=True
                    )
                    st.image(filepath, use_container_width=True)
                    st.markdown(
                        f'<div style="margin:.3rem 0 .75rem;color:#60767C;'
                        f'font-family:Share Tech Mono,monospace;font-size:.55rem;">'
                        f'FOTO {i+1:02d} / {html.escape(str(meta.get("waktu", "")))}</div>',
                        unsafe_allow_html=True
                    )
                    st.markdown('</div>', unsafe_allow_html=True)
        if len(photos_meta) > 12:
            st.markdown(
                f'<div class="system-label" style="text-align:center;">'
                f'+ {len(photos_meta)-12} FOTO DALAM ARSIP</div>',
                unsafe_allow_html=True
            )
    else:
        st.markdown(
            """
            <div class="empty-monitor">
                <div class="code">STATUS_GALERI: BELUM_ADA_FOTO</div>
                <div class="title">Belum ada foto wisuda pada arsip.</div>
                <div style="margin-top:.35rem;color:#60767C;font-size:.75rem;">
                    Pemilik dapat menambahkan foto melalui panel kontrol.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # ── JADWAL ACARA ─────────────────────────────────
    st.markdown(
        """
        <div class="panel anim-fade-up" data-panel="JADWAL / ACR-12JUL">
            <div class="panel-heading"><span>02.</span> Jadwal Acara</div>
            <div class="info-grid">
                <div class="info-cell">
                    <div class="info-label">Hari dan Tanggal</div>
                    <div class="info-value">Minggu<br>12 Juli 2026</div>
                </div>
                <div class="info-cell">
                    <div class="info-label">Waktu Acara</div>
                    <div class="info-value">14.00–16.00<br>WIB</div>
                </div>
                <div class="info-cell">
                    <div class="info-label">Lokasi Acara</div>
                    <div class="info-value">Gedung Teknik Industri<br>Universitas Andalas</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ── HITUNG MUNDUR ────────────────────────────────
    wisuda_dt = datetime(2026, 7, 12, 14, 0, 0)

    @st.fragment(run_every=1)
    def tampilkan_countdown():
        now = datetime.now()
        total_secs = int((wisuda_dt - now).total_seconds())

        if total_secs <= 0:
            st.markdown(
                """
                <div class="countdown-box">
                    <div class="countdown-title">Acara Wisuda Sedang Berlangsung</div>
                    <div style="color:#72F1B8;text-align:center;font-family:'Share Tech Mono',monospace;
                        font-size:clamp(1rem,4vw,1.7rem);">
                        HARI WISUDA SEDANG BERLANGSUNG
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            days = total_secs // 86400
            hours = (total_secs % 86400) // 3600
            minutes = (total_secs % 3600) // 60
            seconds = total_secs % 60

            st.markdown(
                f"""
                <div class="countdown-box anim-fade-up">
                    <div class="countdown-title">Hitung Mundur Menuju Hari Wisuda</div>
                    <div class="countdown-numbers">
                        <div class="count-item">
                            <span class="count-num">{days:02d}</span>
                            <span class="count-label">Hari</span>
                        </div>
                        <div class="count-sep">:</div>
                        <div class="count-item">
                            <span class="count-num">{hours:02d}</span>
                            <span class="count-label">Jam</span>
                        </div>
                        <div class="count-sep">:</div>
                        <div class="count-item">
                            <span class="count-num">{minutes:02d}</span>
                            <span class="count-label">Menit</span>
                        </div>
                        <div class="count-sep">:</div>
                        <div class="count-item">
                            <span class="count-num">{seconds:02d}</span>
                            <span class="count-label">Detik</span>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    tampilkan_countdown()

    # ── LOKASI ───────────────────────────────────────
    st.markdown('<p class="section-heading anim-fade-up">Lokasi Acara</p>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="panel anim-fade-up-2" data-panel="PETA / LOKASI-UNAND">
            <div style="overflow:hidden;border:1px solid #36535C;border-radius:3px;">
                <iframe
                    src="https://maps.google.com/maps?q=Gedung+Teknik+Industri+Universitas+Andalas+Padang&output=embed"
                    width="100%"
                    height="280"
                    style="border:0;display:block;filter:grayscale(.55) contrast(1.08) brightness(.82);"
                    allowfullscreen=""
                    loading="lazy"
                    referrerpolicy="no-referrer-when-downgrade">
                </iframe>
            </div>
            <div style="display:flex;justify-content:space-between;gap:.8rem;flex-wrap:wrap;
                margin-top:.65rem;font-family:'Share Tech Mono',monospace;font-size:.62rem;">
                <span style="color:#60767C;">STATUS LOKASI: TERVERIFIKASI</span>
                <a href="https://maps.google.com/?q=Gedung+Teknik+Industri+Universitas+Andalas+Padang"
                    target="_blank" rel="noopener"
                    style="color:#66D9EF;text-decoration:none;">
                    BUKA GOOGLE MAPS →
                </a>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ── CATATAN SISTEM / KUTIPAN ────────────────────
    st.markdown(
        """
        <div class="panel anim-fade-up" data-panel="CATATAN / PESAN-01">
            <div class="panel-heading"><span>03.</span> Catatan Akhir Sistem</div>
            <div class="quote-text">
                [14:00:00] Proses akademik berhasil diselesaikan.<br>
                [14:00:01] Gelar S.T. berhasil diperoleh.<br>
                [14:00:02] Terima kasih kepada semua pihak yang mendukung perjalanan ini.<br>
                [14:00:03] Tahap profesional yang baru siap dimulai.
            </div>
            <div style="margin-top:.9rem;color:#72F1B8;font-family:'Share Tech Mono',monospace;font-size:.65rem;">
                — AHLAN HERPINDO, S.T.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # ── FORM UCAPAN TAMU ─────────────────────────────
    st.markdown('<p class="section-heading anim-fade-up">Form Ucapan dan Doa</p>', unsafe_allow_html=True)

    with st.form("ucapan_form", clear_on_submit=True):
        nama_pengirim = st.text_input(
            "Nama pengirim",
            placeholder="Masukkan nama Anda"
        )
        ucapan_text = st.text_area(
            "Ucapan dan doa",
            placeholder="Tuliskan ucapan dan doa untuk Ahlan...",
            height=120
        )
        submitted = st.form_submit_button(
            "Kirim Ucapan",
            use_container_width=True
        )

    if submitted:
        if nama_pengirim.strip() and ucapan_text.strip():
            daftar = muat_ucapan()
            daftar.insert(0, {
                "nama": nama_pengirim.strip(),
                "ucapan": ucapan_text.strip(),
                "waktu": datetime.now().strftime("%d %b %Y, %H:%M"),
            })
            simpan_ucapan(daftar)
            st.balloons()
            st.success(
                f"PENGIRIMAN BERHASIL: pesan dari {nama_pengirim} berhasil diterima."
            )
        else:
            st.warning("Lengkapi identitas pengirim dan isi pesan.")

    # ── TAMPILAN UCAPAN ──────────────────────────────
    daftar_ucapan = muat_ucapan()
    jumlah_ucapan = len(daftar_ucapan)

    if is_owner:
        if jumlah_ucapan > 0:
            st.markdown(
                f'<div class="system-label" style="margin:.85rem 0 .45rem;color:#72F1B8;">'
                f'DAFTAR PESAN / {jumlah_ucapan} PESAN</div>',
                unsafe_allow_html=True
            )
            for u in daftar_ucapan[:50]:
                nama_aman = html.escape(str(u.get("nama", "")), quote=True)
                ucapan_aman = html.escape(str(u.get("ucapan", "")), quote=True)
                waktu_aman = html.escape(str(u.get("waktu", "")), quote=True)
                st.markdown(
                    f"""
                    <div class="ucapan-item">
                        <div class="ucapan-nama">&gt; PENGIRIM: {nama_aman}</div>
                        <div class="ucapan-teks">{ucapan_aman}</div>
                        <div class="ucapan-waktu">DITERIMA: {waktu_aman}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                '<div class="ucapan-locked"><div class="system-label">BELUM ADA PESAN</div></div>',
                unsafe_allow_html=True
            )
    else:
        if jumlah_ucapan > 0:
            st.markdown(
                f"""
                <div class="ucapan-locked">
                    <div style="color:#FFC857;font-family:'Share Tech Mono',monospace;font-size:.7rem;">
                        ARSIP PESAN PRIBADI
                    </div>
                    <div style="margin-top:.35rem;color:#E7F1F2;font-weight:700;">
                        {jumlah_ucapan} pesan telah diterima
                    </div>
                    <div style="margin-top:.25rem;color:#60767C;font-size:.74rem;">
                        Isi pesan hanya dapat dilihat melalui panel pemilik.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                """
                <div class="ucapan-locked">
                    <div style="color:#60767C;font-family:'Share Tech Mono',monospace;font-size:.68rem;">
                        ARSIP PESAN SIAP / MENUNGGU PESAN PERTAMA
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    # ── TOMBOL KEMBALI DAN KAKI HALAMAN ─────────────
    st.markdown("<div style='height:.7rem'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        if st.button(
            "Kembali ke Halaman Awal",
            key="btn_back",
            use_container_width=True
        ):
            st.session_state.page = "splash"
            st.rerun()

    st.markdown(
        """
        <div class="footer-dashboard">
            SISTEM KONTROL WISUDA · AHLAN HERPINDO, S.T.<br>
            TEKNIK INDUSTRI · UNIVERSITAS ANDALAS · 12 JULI 2026<br>
            STATUS SISTEM: SELURUH PARAMETER NORMAL
        </div>
        """,
        unsafe_allow_html=True
    )