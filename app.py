import streamlit as st
import streamlit.components.v1 as components
import requests
import uuid
import os
import io
import PyPDF2
from theme import (
    TAILWIND, card, badge, difficulty_badge, score_ring,
    skill_tag, section_header, stat_card, progress_steps,
)

API_BASE = "http://localhost:8000"

st.set_page_config(page_title="InterviewAI Pro", page_icon="\U0001f3af", layout="wide")

# Raw CSS that replicates all Tailwind utilities used in this app
UTILITY_CSS = r"""
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Sora:wght@600;700;800&display=swap" rel="stylesheet">
<style>
/* --- Base --- */
.stApp { background: #0B0F19 !important; font-family: 'Plus Jakarta Sans', sans-serif; color: #F9FAFB !important; }
/* --- Streamlit overrides --- */
.stButton > button { all:unset; display:block; width:100%; text-align:center; cursor:pointer; background:linear-gradient(135deg,#5B5FED,#8B5CF6)!important; color:#fff!important; border-radius:14px!important; padding:0.7rem 1.5rem!important; font-weight:600!important; font-size:0.95rem!important; box-shadow:0 4px 15px rgba(91,95,237,0.25)!important; transition:all 0.25s!important; }
.stButton > button:hover { transform:translateY(-2px)!important; box-shadow:0 8px 25px rgba(91,95,237,0.35)!important; }
.stTextArea textarea { background: #161F30 !important; border: 1.5px solid rgba(255,255,255,0.1) !important; border-radius:14px!important; color: #F9FAFB !important; }
.stTextArea textarea:focus { border-color:#5B5FED!important; box-shadow:0 0 0 4px rgba(91,95,237,0.1)!important; }
.stSelectbox > div > div { background: #161F30 !important; border: 1.5px solid rgba(255,255,255,0.1) !important; border-radius:14px!important; color: #F9FAFB !important; }
.stProgress > div > div { background:linear-gradient(90deg,#5B5FED,#8B5CF6,#00C9A7)!important; border-radius:10px!important; }
.stTabs [data-baseweb="tab-list"] { background: #161F30 !important; border-radius:14px!important; padding:4px!important; }
.stTabs [aria-selected="true"] { background: #1E293B !important; color: #8B93FF !important; font-weight:600!important; border-radius:10px!important; }
.stExpander { border: 1px solid rgba(255,255,255,0.08) !important; border-radius:14px!important; background: #111827 !important; color: #F9FAFB !important; }
.stFileUploader { border: 2px dashed #5B5FED !important; border-radius:16px!important; background: #161F30 !important; }
input[type="range"] { accent-color:#5B5FED!important; }
/* --- Display --- */
.flex { display:flex; } .inline-flex { display:inline-flex; }
.block { display:block; } .hidden { display:none; }
/* --- Flex --- */
.flex-col { flex-direction:column; } .flex-wrap { flex-wrap:wrap; }
.items-center { align-items:center; } .items-start { align-items:flex-start; }
.justify-center { justify-content:center; } .justify-between { justify-content:space-between; } .justify-end { justify-content:flex-end; }
.gap-1 { gap:0.25rem; } .gap-1\.5 { gap:0.375rem; } .gap-2 { gap:0.5rem; } .gap-3 { gap:0.75rem; } .gap-4 { gap:1rem; }
.flex-1 { flex:1 1 0%; }
/* --- Spacing --- */
.p-3 { padding:0.75rem; } .p-4 { padding:1rem; } .p-5 { padding:1.25rem; } .p-6 { padding:1.5rem; } .p-8 { padding:2rem; }
.px-2 { padding-left:0.5rem; padding-right:0.5rem; } .px-3 { padding-left:0.75rem; padding-right:0.75rem; } .px-4 { padding-left:1rem; padding-right:1rem; } .px-6 { padding-left:1.5rem; padding-right:1.5rem; }
.py-1 { padding-top:0.25rem; padding-bottom:0.25rem; } .py-1\.5 { padding-top:0.375rem; padding-bottom:0.375rem; } .py-2 { padding-top:0.5rem; padding-bottom:0.5rem; } .py-3 { padding-top:0.75rem; padding-bottom:0.75rem; } .py-4 { padding-top:1rem; padding-bottom:1rem; } .py-6 { padding-top:1.5rem; padding-bottom:1.5rem; } .py-8 { padding-top:2rem; padding-bottom:2rem; } .py-10 { padding-top:2.5rem; padding-bottom:2.5rem; } .py-12 { padding-top:3rem; padding-bottom:3rem; }
.mb-1 { margin-bottom:0.25rem; } .mb-2 { margin-bottom:0.5rem; } .mb-3 { margin-bottom:0.75rem; } .mb-4 { margin-bottom:1rem; } .mb-5 { margin-bottom:1.25rem; } .mb-6 { margin-bottom:1.5rem; } .mb-8 { margin-bottom:2rem; } .mb-10 { margin-bottom:2.5rem; }
.mt-1 { margin-top:0.25rem; } .mt-2 { margin-top:0.5rem; } .mt-3 { margin-top:0.75rem; } .mt-4 { margin-top:1rem; }
.-mt-2 { margin-top:-0.5rem; } .ml-10 { margin-left:2.5rem; }
.mr-1 { margin-right:0.25rem; } .my-4 { margin-top:1rem; margin-bottom:1rem; }
.mx-auto { margin-left:auto; margin-right:auto; }
.space-y-1 > * + * { margin-top:0.25rem; }
/* --- Sizing --- */
.w-2 { width:0.5rem; } .w-8 { width:2rem; } .w-9 { width:2.25rem; } .w-10 { width:2.5rem; } .w-12 { width:3rem; } .w-14 { width:3.5rem; } .w-20 { width:5rem; } .w-24 { width:6rem; } .w-full { width:100%; }
.h-0\.5 { height:0.125rem; } .h-2 { height:0.5rem; } .h-2\.5 { height:0.625rem; } .h-8 { height:2rem; } .h-9 { height:2.25rem; } .h-10 { height:2.5rem; } .h-12 { height:3rem; } .h-14 { height:3.5rem; } .h-20 { height:5rem; } .h-24 { height:6rem; }
.max-w-lg { max-width:32rem; } .max-w-md { max-width:28rem; } .max-w-xl { max-width:36rem; }
.min-h-\[120px\] { min-height:120px; }
/* --- Typography --- */
.text-xs { font-size:0.75rem; line-height:1rem; } .text-sm { font-size:0.875rem; line-height:1.25rem; } .text-base { font-size:1rem; line-height:1.5rem; } .text-lg { font-size:1.125rem; line-height:1.75rem; } .text-xl { font-size:1.25rem; line-height:1.75rem; } .text-2xl { font-size:1.5rem; line-height:2rem; } .text-3xl { font-size:1.875rem; line-height:2.25rem; } .text-4xl { font-size:2.25rem; line-height:2.5rem; } .text-5xl { font-size:3rem; line-height:1; }
.font-medium { font-weight:500; } .font-semibold { font-weight:600; } .font-bold { font-weight:700; } .font-extrabold { font-weight:800; }
.font-display { font-family:'Sora',sans-serif; } .font-sans { font-family:'Plus Jakarta Sans',sans-serif; }
.leading-tight { line-height:1.25; } .leading-relaxed { line-height:1.625; }
.tracking-wide { letter-spacing:0.025em; } .tracking-wider { letter-spacing:0.05em; }
.uppercase { text-transform:uppercase; } .text-center { text-align:center; } .text-right { text-align:right; } .text-left { text-align:left; }
/* --- Text Colors --- */
.text-white { color:#fff !important; } .text-transparent { color:transparent !important; }
.text-gray-400 { color:#6B7280 !important; } .text-gray-500 { color:#9CA3AF !important; } .text-gray-600 { color:#E5E7EB !important; } .text-gray-700 { color:#F3F4F6 !important; } .text-gray-800 { color:#F9FAFB !important; } .text-gray-900 { color:#F9FAFB !important; }
.text-brand-100 { color:#DDE1FF !important; } .text-brand-500 { color:#5B5FED !important; } .text-brand-600 { color:#4347D9 !important; }
.text-emerald-600 { color:#10B981 !important; } .text-emerald-700 { color:#059669 !important; }
.text-amber-600 { color:#F59E0B !important; } .text-amber-700 { color:#D97706 !important; } .text-amber-800 { color:#B45309 !important; }
.text-red-500 { color:#EF4444 !important; } .text-red-600 { color:#DC2626 !important; }
.text-green-500 { color:#10B981 !important; } .text-green-600 { color:#059669 !important; }
.text-yellow-500 { color:#F59E0B !important; } .text-yellow-600 { color:#D97706 !important; }
/* --- Backgrounds --- */
.bg-white { background-color:#111827 !important; } .bg-transparent { background-color:transparent; }
.bg-gray-100 { background-color:#161F30 !important; } .bg-gray-200 { background-color:#1E293B !important; }
.bg-brand-50 { background-color:rgba(91,95,237,0.15) !important; } .bg-brand-100 { background-color:rgba(91,95,237,0.25) !important; } .bg-brand-500 { background-color:#5B5FED !important; }
.bg-emerald-50 { background-color:rgba(16,185,129,0.15) !important; } .bg-emerald-500 { background-color:#10B981 !important; }
.bg-amber-50 { background-color:rgba(245,158,11,0.15) !important; }
.bg-red-50 { background-color:rgba(239,68,68,0.15) !important; }
.bg-green-50 { background-color:rgba(16,185,129,0.15) !important; } .bg-yellow-50 { background-color:rgba(245,158,11,0.15) !important; }
.bg-white\/20 { background-color:rgba(255,255,255,0.08) !important; }
/* --- Gradients --- */
.bg-gradient-to-br { background-image:linear-gradient(to bottom right, var(--tw-gradient-from), var(--tw-gradient-to)); }
.bg-gradient-to-r { background-image:linear-gradient(to right, var(--tw-gradient-from), var(--tw-gradient-to)); }
.from-brand-500 { --tw-gradient-from:#5B5FED; --tw-gradient-to:#5B5FED; }
.from-brand-50 { --tw-gradient-from:rgba(91,95,237,0.15); --tw-gradient-to:rgba(91,95,237,0.15); }
.to-purple-500 { --tw-gradient-to:#8B5CF6; } .to-purple-600 { --tw-gradient-to:#7C3AED; } .to-purple-50 { --tw-gradient-to:rgba(139,92,246,0.15); }
.bg-clip-text { -webkit-background-clip:text; background-clip:text; }
/* --- Borders --- */
.border { border-width:1px; border-style:solid; } .border-b { border-bottom-width:1px; border-bottom-style:solid; } .border-l-4 { border-left-width:4px; border-left-style:solid; }
.border-gray-100 { border-color:rgba(255,255,255,0.06) !important; } .border-gray-200 { border-color:rgba(255,255,255,0.08) !important; }
.border-brand-100 { border-color:rgba(91,95,237,0.3) !important; } .border-brand-200 { border-color:rgba(91,95,237,0.4) !important; } .border-brand-500 { border-color:#5B5FED !important; }
.border-emerald-200 { border-color:rgba(16,185,129,0.3) !important; } .border-amber-200 { border-color:rgba(245,158,11,0.3) !important; } .border-red-200 { border-color:rgba(239,68,68,0.3) !important; }
.border-green-200 { border-color:rgba(16,185,129,0.3) !important; } .border-yellow-200 { border-color:rgba(245,158,11,0.3) !important; }
/* --- Radius --- */
.rounded-full { border-radius:9999px; } .rounded-lg { border-radius:0.5rem; } .rounded-xl { border-radius:0.75rem; } .rounded-2xl { border-radius:1rem; } .rounded-3xl { border-radius:1.5rem; }
/* --- Shadows --- */
.shadow-soft { box-shadow:0 2px 15px rgba(0,0,0,0.3); } .shadow-card { box-shadow:0 4px 24px rgba(0,0,0,0.4); }
/* --- Lists --- */
.list-none { list-style:none; } .pl-0 { padding-left:0; }
/* --- Animations --- */
@keyframes fadeIn { from{opacity:0} to{opacity:1} }
@keyframes slideUp { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:translateY(0)} }
@keyframes slideRight { from{opacity:0;transform:translateX(-20px)} to{opacity:1;transform:translateX(0)} }
@keyframes pulseSoft { 0%,100%{opacity:1} 50%{opacity:0.6} }
.animate-fade-in { animation:fadeIn 0.4s ease-out; } .animate-slide-up { animation:slideUp 0.4s ease-out; }
.animate-slide-right { animation:slideRight 0.3s ease-out; } .animate-pulse-soft { animation:pulseSoft 2s infinite; }
/* --- Ring --- */
.ring-4 { box-shadow:0 0 0 4px var(--tw-ring-color,rgba(91,95,237,0.2)); }
.ring-brand-100 { --tw-ring-color:rgba(91,95,237,0.3); }
</style>
"""
st.markdown(UTILITY_CSS, unsafe_allow_html=True)
st.markdown(TAILWIND, unsafe_allow_html=True)

DEFAULTS = {
    "screen": "login", "mode": None, "session_id": None,
    "domain": "Python", "difficulty_mode": "Easy→Hard",
    "total_questions": 5, "proctoring": False,
    "timer_enabled": False, "timer_seconds": 120,
    "current_question": 1, "scores": [], "questions": [],
    "answers": [], "feedbacks": [], "ideal_answers": [],
    "difficulties": [], "topics": [], "asked_questions": [],
    "cached_question": None, "cached_difficulty": None,
    "cached_topic": None, "last_evaluation": None,
    "report_data": None, "summary_data": None,
    "resume_data": None, "jd_data": None,
    "resume_text": None, "jd_text": None,
    "match_result": None, "warnings": 0, "candidate_name": "",
    "user": None,
}
for key, val in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val

# Callback for Google OAuth callback redirection
if "code" in st.query_params:
    auth_code = st.query_params["code"]
    with st.spinner("Authenticating with Google..."):
        try:
            resp = requests.post(f"{API_BASE}/auth/google", json={"code": auth_code}, timeout=15)
            if resp.status_code == 200:
                user_data = resp.json()
                if "error" not in user_data:
                    st.session_state.user = user_data
                    st.session_state.screen = "home"
                    st.toast(f"Welcome, {user_data.get('name', 'User')}! 🎉")
                else:
                    st.error(f"Authentication failed: {user_data['error']}")
            else:
                st.error("Failed to communicate with authentication API.")
        except Exception as e:
            st.error(f"Connection error: {e}")
    # Clear query parameters
    st.query_params.clear()
    st.rerun()

def reset_session():
    for key, val in DEFAULTS.items():
        st.session_state[key] = val

def get_difficulty_for_question(q_num, total, mode):
    if mode == "All Medium": return "Medium"
    if mode == "All Hard": return "Hard"
    if mode == "Easy\u2192Hard":
        ratio = q_num / total
        if ratio <= 0.33: return "Easy"
        if ratio <= 0.66: return "Medium"
        return "Hard"
    return "Medium"

def load_camera_html():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "camera_component.html")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "<p style='color:#EF4444'>camera_component.html not found.</p>"

def load_voice_recorder_html(session_id, q_num):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_recorder.html")
    try:
        with open(path, "r", encoding="utf-8") as f:
            html = f.read()
        # Replace the placeholders
        html = html.replace("urlParams.get('session_id') || 'demo'", f"'{session_id}'")
        html = html.replace("urlParams.get('q_num') || '1'", f"'{q_num}'")
        html = html.replace("urlParams.get('api_base') || 'http://localhost:8000'", f"'{API_BASE}'")
        return html
    except FileNotFoundError:
        return "<p style='color:#EF4444'>voice_recorder.html not found.</p>"

# --- Top Navbar ---
user = st.session_state.get("user")
if user:
    pic_url = user.get("picture", "https://api.dicebear.com/7.x/adventurer/svg?seed=Default")
    user_name = user.get("name", "User")
    user_email = user.get("email", "")
    user_html = f'<div style="display:flex;align-items:center;gap:10px;"><img src="{pic_url}" style="width:32px;height:32px;border-radius:50%;border:1.5px solid #5B5FED;" /><div style="display:flex;flex-direction:column;align-items:flex-start;"><span style="font-size:0.85rem;font-weight:600;color:#F9FAFB !important;line-height:1.2;">{user_name}</span><span style="font-size:0.7rem;color:#9CA3AF !important;">{user_email}</span></div></div>'
else:
    user_html = '<span class="px-3 py-1 rounded-full text-xs font-semibold" style="background-color: rgba(16,185,129,0.15) !important; color: #10B981 !important; border: 1px solid rgba(16,185,129,0.3) !important;">\u2728 AI-Powered</span>'

st.markdown(f"""
<nav class="flex items-center justify-between px-6 py-4 border-b" style="margin:-1rem -1rem 1.5rem -1rem;padding:1rem 2rem; background-color: #0D1322 !important; border-bottom: 1px solid rgba(255,255,255,0.06) !important;">
  <div class="flex items-center gap-3">
    <div class="w-9 h-9 bg-gradient-to-br from-brand-500 to-purple-500 rounded-xl flex items-center justify-center text-white font-bold text-sm">AI</div>
    <span class="font-display font-bold text-lg" style="color: #F9FAFB !important;">InterviewAI Pro</span>
  </div>
  <div class="flex items-center gap-2">
    {user_html}
  </div>
</nav>
""", unsafe_allow_html=True)

# Add sidebar Sign Out when user is logged in
if user:
    with st.sidebar:
        st.markdown("<br><br>", unsafe_allow_html=True)
        if st.button("🚪 Sign Out", key="sidebar_signout", use_container_width=True):
            reset_session()
            st.rerun()

# === LOGIN ===
if st.session_state.screen == "login":
    # If somehow user is already set, jump to home
    if st.session_state.user:
        st.session_state.screen = "home"
        st.rerun()
        
    st.markdown("""
    <div class="text-center py-10 px-4 animate-fade-in">
      <div class="inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold mb-6" style="background-color: rgba(91,95,237,0.15) !important; color: #8B93FF !important; border: 1px solid rgba(91,95,237,0.3) !important; display: inline-flex;">✨ Welcome to InterviewAI Pro</div>
      <h1 class="font-display text-4xl font-extrabold leading-tight mb-4" style="color: #F9FAFB !important;">Let's Get Started</h1>
      <p class="text-sm max-w-md mx-auto mb-8" style="color: #9CA3AF !important;">Sign up or sign in to configure AI-powered mock interviews tailored to your profile.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check auth config
    google_enabled = False
    client_id = ""
    try:
        cfg = requests.get(f"{API_BASE}/auth/config", timeout=5).json()
        google_enabled = cfg.get("google_enabled", False)
        client_id = cfg.get("client_id", "")
    except Exception:
        pass
        
    c1, c2, c3 = st.columns([1, 1.5, 1])
    with c2:
        st.markdown("""
        <div class="rounded-3xl border shadow-card p-8 animate-slide-up text-center mb-6" style="margin-bottom:20px; background-color: #111827 !important; border: 1px solid rgba(255,255,255,0.06) !important;">
          <div class="w-14 h-14 bg-gradient-to-br from-brand-500 to-purple-500 rounded-2xl flex items-center justify-center text-white font-bold text-lg mx-auto mb-6">AI</div>
          <h3 class="font-display font-bold text-lg mb-2" style="color: #F9FAFB !important;">Create Your Account</h3>
          <p class="text-xs mb-6" style="color: #9CA3AF !important;">Access smart resume parsing, customizable questions, and detailed hiring reports.</p>
        </div>
        """, unsafe_allow_html=True)
        
        if google_enabled:
            # Custom styled Google Button
            google_url = f"https://accounts.google.com/o/oauth2/v2/auth?client_id={client_id}&redirect_uri=http://localhost:8501&response_type=code&scope=openid%20email%20profile"
            st.markdown(f"""
            <a href="{google_url}" target="_self" style="text-decoration:none;margin-bottom:15px;display:block;">
              <div style="display:flex;align-items:center;justify-content:center;gap:12px;background-color:#ffffff;border:1.5px solid #E5E7EB;border-radius:14px;padding:0.75rem 1.5rem;cursor:pointer;transition:all 0.2s;box-shadow:0 2px 5px rgba(0,0,0,0.05);">
                <svg width="18" height="18" viewBox="0 0 18 18">
                  <path fill="#4285F4" d="M17.64 9.2c0-.63-.06-1.25-.16-1.84H9v3.47h4.84c-.21 1.12-.84 2.07-1.79 2.7v2.25h2.9c1.7-1.57 2.69-3.88 2.69-6.58z"/>
                  <path fill="#34A853" d="M9 18c2.43 0 4.47-.8 5.96-2.2l-2.9-2.25c-.8.54-1.84.87-3.06.87-2.35 0-4.34-1.58-5.05-3.71H.95v2.3C2.43 15.89 5.5 18 9 18z"/>
                  <path fill="#FBBC05" d="M3.95 10.71a5.4 5.4 0 0 1 0-3.42V4.99H.95A9.01 9.01 0 0 0 0 9c0 1.45.35 2.82.95 4.01l3-2.3z"/>
                  <path fill="#EA4335" d="M9 3.58c1.32 0 2.5.45 3.44 1.35L15 2.4C13.46.97 11.41 0 9 0 5.5 0 2.43 2.11.95 4.99l3 2.3c.71-2.13 2.7-3.71 5.05-3.71z"/>
                </svg>
                <span style="font-family:'Plus Jakarta Sans',sans-serif;font-weight:600;font-size:0.95rem;color:#1F2937 !important;">Sign up with Google</span>
              </div>
            </a>
            """, unsafe_allow_html=True)
        else:
            # Custom styled alert box for local testing warnings
            st.markdown("""
            <div style="background-color: #FEF3C7 !important; border: 1.5px solid #FCD34D !important; border-radius: 14px; padding: 1rem; margin-bottom: 20px; text-align: left; display: flex; align-items: flex-start; gap: 8px;">
              <span style="font-size: 1.1rem; line-height: 1.2;">⚠️</span>
              <div style="display: flex; flex-direction: column; gap: 2px;">
                <span style="color: #92400E !important; font-size: 0.85rem; font-weight: 700; line-height: 1.3;">Google Credentials Not Configured</span>
                <span style="color: #B45309 !important; font-size: 0.75rem; font-weight: 500; line-height: 1.3;">We will automatically fallback to the Demo/Mock Login button below for local trial runs.</span>
              </div>
            </div>
            """, unsafe_allow_html=True)
            
        # Demo/Mock login button
        if st.button("👥 Use Demo Account / Mock Login", key="btn_mock_login", use_container_width=True):
            st.session_state.user = {
                "name": "Demo Candidate",
                "email": "demo.candidate@gmail.com",
                "picture": "https://api.dicebear.com/7.x/adventurer/svg?seed=Demo"
            }
            st.session_state.screen = "home"
            st.toast("Signed in with Demo Account! 🚀")
            st.rerun()

# === HOME ===
if st.session_state.screen == "home":
    # Force authentication check
    if not st.session_state.user:
        st.session_state.screen = "login"
        st.rerun()
        
    st.markdown("""
    <div class="text-center py-12 px-4 animate-fade-in">
      <div class="inline-flex items-center gap-2 px-4 py-2 bg-brand-50 text-brand-600 rounded-full text-xs font-semibold mb-6">\U0001f680 AI-Powered Interview Training</div>
      <h1 class="font-display text-5xl font-extrabold text-gray-900 leading-tight mb-4">Ace Your Next<br><span class="bg-gradient-to-r from-brand-500 to-purple-500 bg-clip-text text-transparent">Interview</span></h1>
      <p class="text-gray-500 text-lg max-w-xl mx-auto mb-10">Practice with AI-generated questions tailored to your resume and job description.</p>
    </div>
    """, unsafe_allow_html=True)

    s1, s2, s3, s4 = st.columns(4)
    with s1: st.markdown(stat_card("\U0001f9e0", "500+", "Questions", "brand"), unsafe_allow_html=True)
    with s2: st.markdown(stat_card("\U0001f310", "5", "Domains", "green"), unsafe_allow_html=True)
    with s3: st.markdown(stat_card("\u26a1", "Real-time", "AI Feedback", "yellow"), unsafe_allow_html=True)
    with s4: st.markdown(stat_card("\U0001f4b0", "Free", "to Use", "brand"), unsafe_allow_html=True)
    st.markdown("")

    m1, m2 = st.columns(2)
    with m1:
        st.markdown("""<div class="bg-white rounded-2xl border border-gray-100 shadow-soft p-6 text-center animate-fade-in">
          <div class="w-14 h-14 bg-brand-50 rounded-2xl flex items-center justify-center text-2xl mx-auto mb-3">\u26a1</div>
          <h3 class="font-display font-bold text-gray-900 text-base mb-2">Quick Practice</h3>
          <p class="text-gray-400 text-sm leading-relaxed">Jump right in \u2014 no resume needed</p></div>""", unsafe_allow_html=True)
        if st.button("\u26a1 Quick Practice", key="btn_quick", use_container_width=True):
            st.session_state.mode = "quick"; st.session_state.session_id = str(uuid.uuid4()); st.session_state.screen = "setup"; st.rerun()
    with m2:
        st.markdown("""<div class="bg-white rounded-2xl border border-gray-100 shadow-soft p-6 text-center animate-fade-in">
          <div class="w-14 h-14 bg-brand-50 rounded-2xl flex items-center justify-center text-2xl mx-auto mb-3">\U0001f3af</div>
          <h3 class="font-display font-bold text-gray-900 text-base mb-2">Full Simulation</h3>
          <p class="text-gray-400 text-sm leading-relaxed">Upload resume + JD for tailored prep</p></div>""", unsafe_allow_html=True)
        if st.button("\U0001f3af Full Simulation", key="btn_full", use_container_width=True):
            st.session_state.mode = "full"; st.session_state.session_id = str(uuid.uuid4()); st.session_state.screen = "setup"; st.rerun()

# === SETUP ===
elif st.session_state.screen == "setup":
    st.markdown(progress_steps(["Setup", "Camera", "Interview", "Results"], 0), unsafe_allow_html=True)
    st.markdown(section_header("Interview Setup", "Configure your session", "\u2699\ufe0f"), unsafe_allow_html=True)
    tabs = st.tabs(["\U0001f4c4 Resume & Job Description", "\u2699\ufe0f Interview Settings"])
    with tabs[0]:
        left, right = st.columns(2)
        with left:
            st.markdown("""<div class="bg-white rounded-2xl border border-gray-100 shadow-soft p-6 mb-4"><div class="flex items-center gap-3 mb-4">
              <div class="w-10 h-10 bg-brand-50 rounded-xl flex items-center justify-center text-lg">\U0001f4c4</div><div>
              <h3 class="font-semibold text-gray-900">Your Resume</h3><p class="text-xs text-gray-400">PDF or TXT format</p></div></div></div>""", unsafe_allow_html=True)
            uploaded = st.file_uploader("", type=["pdf", "txt"], key="resume_upload")
            paste_mode = st.toggle("Paste text instead", key="paste_toggle")
            if paste_mode:
                resume_input = st.text_area("Paste your resume:", height=200, placeholder="Paste resume content\u2026", key="resume_paste")
                if resume_input: st.session_state.resume_text = resume_input
            elif uploaded:
                if uploaded.name.lower().endswith(".pdf"):
                    reader = PyPDF2.PdfReader(io.BytesIO(uploaded.read()))
                    txt = ""
                    for page in reader.pages:
                        pt = page.extract_text()
                        if pt: txt += pt + "\n"
                    st.session_state.resume_text = txt
                else:
                    st.session_state.resume_text = uploaded.read().decode("utf-8", errors="replace")
            if st.session_state.resume_text and not st.session_state.resume_data:
                if st.button("Analyze Resume \u2192", key="btn_analyze_resume", use_container_width=True):
                    with st.spinner("Analyzing resume\u2026"):
                        try:
                            resp = requests.post(f"{API_BASE}/parse-resume", data={"text": st.session_state.resume_text}, timeout=45)
                            st.session_state.resume_data = resp.json()
                            name = st.session_state.resume_data.get("name", "")
                            if name: st.session_state.candidate_name = name
                            st.rerun()
                        except Exception as e: st.error(f"Resume parsing failed: {e}")
            if st.session_state.resume_data:
                rd = st.session_state.resume_data
                skills_html = " ".join(skill_tag(s, True) for s in rd.get("skills", [])[:8])
                st.markdown(f"""<div class="bg-gradient-to-br from-brand-50 to-purple-50 rounded-2xl border border-brand-100 p-6 animate-fade-in">
                  <div class="flex items-center gap-3 mb-4"><div class="w-12 h-12 bg-white rounded-xl shadow-soft flex items-center justify-center text-xl">\U0001f464</div>
                  <div><h3 class="font-bold text-gray-900">{rd.get("name","Candidate")}</h3><p class="text-sm text-gray-500">{rd.get("experience_years","?")} years exp \u00b7 {rd.get("education","N/A")}</p></div></div>
                  <div class="flex flex-wrap gap-1 mt-3">{skills_html}</div></div>""", unsafe_allow_html=True)
        with right:
            st.markdown("""<div class="bg-white rounded-2xl border border-gray-100 shadow-soft p-6 mb-4"><div class="flex items-center gap-3 mb-4">
              <div class="w-10 h-10 bg-brand-50 rounded-xl flex items-center justify-center text-lg">\U0001f4cb</div><div>
              <h3 class="font-semibold text-gray-900">Job Description</h3><p class="text-xs text-gray-400">Paste the full JD</p></div></div></div>""", unsafe_allow_html=True)
            jd_input = st.text_area("Paste JD:", height=260, placeholder="Paste the full job description\u2026", key="jd_paste")
            if jd_input: st.session_state.jd_text = jd_input
            if st.session_state.jd_text and not st.session_state.jd_data:
                if st.button("Analyze JD \u2192", key="btn_analyze_jd", use_container_width=True):
                    with st.spinner("Analyzing JD\u2026"):
                        try:
                            resp = requests.post(f"{API_BASE}/parse-jd", json={"text": st.session_state.jd_text}, timeout=45)
                            st.session_state.jd_data = resp.json(); st.rerun()
                        except Exception as e: st.error(f"JD parsing failed: {e}")
            if st.session_state.resume_data and st.session_state.jd_data:
                if not st.session_state.match_result:
                    with st.spinner("Matching skills\u2026"):
                        try:
                            resp = requests.post(f"{API_BASE}/match-resume-jd", json={"resume_data": st.session_state.resume_data, "jd_data": st.session_state.jd_data}, timeout=15)
                            st.session_state.match_result = resp.json(); st.rerun()
                        except Exception as e: st.error(f"Matching failed: {e}")
                if st.session_state.match_result:
                    mr = st.session_state.match_result; match_pct = mr.get("match_score", 0)
                    matched_tags = " ".join(skill_tag(s, True) for s in mr.get("matched_skills", []))
                    missing_tags = " ".join(skill_tag(s, False) for s in mr.get("missing_skills", []))
                    st.markdown(f"""<div class="bg-white rounded-2xl border border-gray-100 shadow-card p-6 animate-slide-up">
                      <h3 class="font-bold text-gray-900 mb-4">Match Analysis</h3>
                      <div class="flex items-center justify-between mb-3"><span class="text-sm text-gray-500">Resume Match</span><span class="font-bold text-brand-500 text-lg">{match_pct}%</span></div>
                      <div class="w-full bg-gray-100 rounded-full h-2.5 mb-5"><div class="bg-gradient-to-r from-brand-500 to-purple-500 h-2.5 rounded-full" style="width:{match_pct}%"></div></div>
                      <div class="mb-3"><p class="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Matched Skills</p><div class="flex flex-wrap">{matched_tags}</div></div>
                      <div><p class="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Missing Skills</p><div class="flex flex-wrap">{missing_tags}</div></div></div>""", unsafe_allow_html=True)
    with tabs[1]:
        sc1, sc2 = st.columns(2)
        with sc1:
            st.markdown('<div class="text-sm font-semibold text-gray-700 mb-2">\U0001f3af Domain</div>', unsafe_allow_html=True)
            domain = st.selectbox("Domain:", ["Python", "Machine Learning", "SQL", "Java", "Web Development"], index=["Python", "Machine Learning", "SQL", "Java", "Web Development"].index(st.session_state.domain), key="sel_domain")
            st.markdown('<div class="text-sm font-semibold text-gray-700 mb-2 mt-4">\U0001f4ca Difficulty</div>', unsafe_allow_html=True)
            difficulty_mode = st.selectbox("Difficulty:", ["Easy\u2192Hard", "All Medium", "All Hard", "Adaptive"], key="sel_diff")
            st.markdown('<div class="text-sm font-semibold text-gray-700 mb-2 mt-4">\U0001f4dd Questions</div>', unsafe_allow_html=True)
            total_q = st.slider("Number of Questions:", 3, 10, st.session_state.total_questions, key="sl_questions")
        with sc2:
            st.markdown('<div class="text-sm font-semibold text-gray-700 mb-2">\U0001f4f9 Proctoring</div>', unsafe_allow_html=True)
            proctoring = st.toggle("Enable Proctoring (Camera)", key="tog_proctor")
            st.markdown('<p class="text-xs text-gray-400 -mt-2 mb-4">Monitor gaze & attention during interview</p>', unsafe_allow_html=True)
            st.markdown('<div class="text-sm font-semibold text-gray-700 mb-2">\u23f1\ufe0f Timer</div>', unsafe_allow_html=True)
            timer_enabled = st.toggle("Timer per Question", key="tog_timer")
            timer_secs = 120
            if timer_enabled: timer_secs = st.number_input("Seconds per question:", 30, 600, 120, step=30, key="inp_timer")
    st.markdown("")
    if st.button("Start Interview \u2192", key="btn_start_interview", use_container_width=True):
        st.session_state.domain = domain; st.session_state.difficulty_mode = difficulty_mode
        st.session_state.total_questions = total_q; st.session_state.proctoring = proctoring
        st.session_state.timer_enabled = timer_enabled; st.session_state.timer_seconds = int(timer_secs)
        st.session_state.current_question = 1; st.session_state.scores = []; st.session_state.questions = []
        st.session_state.answers = []; st.session_state.feedbacks = []; st.session_state.ideal_answers = []
        st.session_state.difficulties = []; st.session_state.topics = []; st.session_state.asked_questions = []
        st.session_state.cached_question = None; st.session_state.warnings = 0
        st.session_state.screen = "camera_check" if proctoring else "interview"; st.rerun()


# === CAMERA CHECK ===
elif st.session_state.screen == "camera_check":
    st.markdown(progress_steps(["Setup", "Camera", "Interview", "Results"], 1), unsafe_allow_html=True)
    st.markdown("""<div class="max-w-lg mx-auto text-center animate-fade-in">
      <div class="w-20 h-20 bg-brand-50 rounded-3xl flex items-center justify-center text-4xl mx-auto mb-4">\U0001f4f9</div>
      <h2 class="font-display text-2xl font-bold text-gray-900 mb-2">Camera Setup</h2>
      <p class="text-gray-400 mb-8">We'll monitor your gaze to simulate real interview conditions</p></div>""", unsafe_allow_html=True)
    for title, desc in [("Camera Access", "Allow browser camera permissions"), ("Face Position", "Center your face in the frame"), ("Lighting", "Ensure good, even lighting")]:
        st.markdown(f"""<div class="flex items-center gap-4 bg-white rounded-xl border border-gray-100 shadow-soft p-4 mb-3 animate-fade-in">
          <div class="w-10 h-10 bg-emerald-50 rounded-xl flex items-center justify-center text-lg">\u2705</div>
          <div><p class="font-semibold text-gray-900 text-sm">{title}</p><p class="text-xs text-gray-400">{desc}</p></div></div>""", unsafe_allow_html=True)
    components.html(load_camera_html(), height=420)
    st.markdown("")
    if st.button("Begin Interview \u2192", key="btn_begin", use_container_width=True):
        st.session_state.screen = "interview"; st.rerun()

# === INTERVIEW ===
elif st.session_state.screen == "interview":
    st.markdown(progress_steps(["Setup", "Camera", "Interview", "Results"], 2), unsafe_allow_html=True)
    q_num = st.session_state.current_question
    total = st.session_state.total_questions
    diff = get_difficulty_for_question(q_num, total, st.session_state.difficulty_mode)
    tb1, tb2, tb3 = st.columns([3, 1, 1])
    with tb1:
        st.markdown(f'<div class="flex items-center gap-3 animate-slide-right"><span class="font-display text-xl font-bold text-gray-900">Q{q_num}/{total}</span>&nbsp;{difficulty_badge(diff)}</div>', unsafe_allow_html=True)
        st.progress((q_num - 1) / total)
    with tb2:
        if st.session_state.timer_enabled:
            ts = st.session_state.timer_seconds
            circ = 2 * 3.14159 * 22
            st.markdown(f'<div class="text-center animate-fade-in"><svg width="52" height="52" viewBox="0 0 52 52"><circle cx="26" cy="26" r="22" stroke="#E5E7EB" stroke-width="3" fill="none"/><circle cx="26" cy="26" r="22" stroke="#5B5FED" stroke-width="3" fill="none" stroke-dasharray="{circ}" stroke-dashoffset="0" transform="rotate(-90 26 26)"/><text x="26" y="31" text-anchor="middle" fill="#5B5FED" font-size="13" font-family="Sora,sans-serif" font-weight="700">{ts}s</text></svg></div>', unsafe_allow_html=True)
    with tb3:
        if st.session_state.proctoring:
            st.markdown('<div class="flex items-center justify-end"><div class="bg-emerald-50 border border-emerald-200 rounded-lg px-3 py-1.5 text-emerald-600 text-xs font-semibold flex items-center gap-1.5"><span class="w-2 h-2 rounded-full bg-emerald-500 animate-pulse-soft"></span>LIVE</div></div>', unsafe_allow_html=True)
    if st.session_state.cached_question is None:
        with st.spinner("\U0001f9e0 Generating question\u2026"):
            try:
                payload = {"domain": st.session_state.domain, "question_number": q_num, "difficulty": diff, "resume_data": st.session_state.resume_data, "jd_data": st.session_state.jd_data, "asked_questions": st.session_state.asked_questions}
                resp = requests.post(f"{API_BASE}/generate-question-smart", json=payload, timeout=30)
                data = resp.json()
                st.session_state.cached_question = data["question"]
                st.session_state.cached_difficulty = data.get("difficulty", diff)
                st.session_state.cached_topic = data.get("topic", st.session_state.domain)
            except Exception as e:
                st.error(f"Failed to generate question: {e}"); st.stop()
    q_diff = st.session_state.cached_difficulty or diff
    q_topic = st.session_state.cached_topic or ""
    topic_badge = "&nbsp;" + badge(q_topic, "gray") if q_topic else ""
    st.markdown(f'<div class="bg-white rounded-2xl shadow-card border border-brand-100 p-8 my-4 animate-slide-up"><div class="flex items-center gap-2 mb-4">{difficulty_badge(q_diff)}{topic_badge}</div><div class="text-gray-900 text-base leading-relaxed font-medium">{st.session_state.cached_question}</div></div>', unsafe_allow_html=True)
    if st.session_state.proctoring:
        with st.sidebar:
            st.markdown('<div class="px-2 text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">\U0001f4f9 Camera Feed</div>', unsafe_allow_html=True)
            components.html(load_camera_html(), height=200)
            w = st.session_state.warnings
            w_c = "#10B981" if w == 0 else "#F59E0B" if w < 3 else "#EF4444"
            st.markdown(f'<div class="text-center text-xs font-semibold mt-1" style="color:{w_c};">\u26a0\ufe0f Warnings: {w}</div>', unsafe_allow_html=True)
    student_answer_key = f"answer_{q_num}"
    student_answer = st.text_area("Your Answer:", height=200, placeholder="Type your answer here or record below...", key=student_answer_key)
    wc = len(student_answer.split()) if student_answer.strip() else 0
    st.markdown(f'<div class="text-right text-xs text-gray-400 -mt-2 mb-3">Word count: <span class="font-semibold text-gray-600">{wc}</span></div>', unsafe_allow_html=True)
    
    # Custom embedded Voice Recorder component
    components.html(load_voice_recorder_html(st.session_state.session_id, q_num), height=120)
    
    # Import Spoken Answer button
    if st.button("📥 Import Spoken Answer", key=f"btn_import_{q_num}", use_container_width=True):
        with st.spinner("Importing recording..."):
            try:
                resp = requests.get(f"{API_BASE}/session/{st.session_state.session_id}/transcript/{q_num}", timeout=10)
                if resp.status_code == 200:
                    txt = resp.json().get("transcript", "")
                    if txt:
                        st.session_state[student_answer_key] = txt
                        st.toast("Answer imported successfully! 🎙️")
                        st.rerun()
                    else:
                        st.warning("No spoken transcript found. Click record below and speak your answer first.")
                else:
                    st.error("Failed to load transcript from the server.")
            except Exception as e:
                st.error(f"Error loading transcript: {e}")
                
    st.markdown('<div style="margin-top:15px;"></div>', unsafe_allow_html=True)
    b1, b2 = st.columns(2)
    with b1:
        if st.button("\U0001f4dd Submit Answer", key="btn_submit", use_container_width=True):
            if not student_answer.strip():
                st.warning("Please provide an answer before submitting.")
            else:
                with st.spinner("\U0001f50d Evaluating\u2026"):
                    try:
                        resp = requests.post(f"{API_BASE}/evaluate-answer-detailed", json={"domain": st.session_state.domain, "question": st.session_state.cached_question, "student_answer": student_answer.strip(), "difficulty": q_diff, "session_id": st.session_state.session_id}, timeout=30)
                        ev = resp.json()
                        st.session_state.scores.append(ev["score"]); st.session_state.questions.append(st.session_state.cached_question)
                        st.session_state.answers.append(student_answer.strip()); st.session_state.feedbacks.append(ev["feedback"])
                        st.session_state.ideal_answers.append(ev["ideal_answer"]); st.session_state.difficulties.append(q_diff)
                        st.session_state.topics.append(q_topic); st.session_state.asked_questions.append(st.session_state.cached_question)
                        st.session_state.last_evaluation = ev; st.session_state.screen = "feedback"; st.rerun()
                    except Exception as e: st.error(f"Evaluation failed: {e}")
    with b2:
        if st.button("\u23e9 Skip Question", key="btn_skip", use_container_width=True):
            st.session_state.scores.append(0); st.session_state.questions.append(st.session_state.cached_question)
            st.session_state.answers.append("(Skipped)"); st.session_state.feedbacks.append("Question was skipped.")
            st.session_state.ideal_answers.append(""); st.session_state.difficulties.append(q_diff)
            st.session_state.topics.append(q_topic); st.session_state.asked_questions.append(st.session_state.cached_question)
            if q_num < total:
                st.session_state.current_question += 1; st.session_state.cached_question = None
                st.session_state.cached_difficulty = None; st.session_state.cached_topic = None; st.session_state.screen = "interview"
            else:
                with st.spinner("\U0001f4ca Generating report\u2026"):
                    try:
                        resp = requests.post(f"{API_BASE}/final-report", json={"scores": st.session_state.scores, "domain": st.session_state.domain}, timeout=15)
                        st.session_state.report_data = resp.json()
                    except Exception:
                        st.session_state.report_data = {"average_score": sum(st.session_state.scores) / max(len(st.session_state.scores), 1), "performance": "N/A", "total_questions": len(st.session_state.scores)}
                st.session_state.screen = "report"
            st.rerun()

# === FEEDBACK ===
elif st.session_state.screen == "feedback":
    q_num = st.session_state.current_question
    total = st.session_state.total_questions
    ev = st.session_state.last_evaluation
    sc = ev["score"]
    q_topic = st.session_state.cached_topic or st.session_state.domain
    st.markdown(f'<div class="text-center py-8 animate-fade-in"><div class="flex justify-center mb-4">{score_ring(sc, "lg")}</div><p class="text-gray-500 text-sm font-medium">Score for this question</p></div>', unsafe_allow_html=True)
    fc1, fc2 = st.columns(2)
    with fc1:
        st.markdown(f'<div class="bg-white rounded-2xl border-l-4 border-brand-500 border border-gray-100 shadow-soft p-5"><p class="text-xs font-bold text-brand-500 uppercase tracking-wide mb-2">\U0001f5e8\ufe0f Feedback</p><p class="text-gray-700 text-sm leading-relaxed">{ev["feedback"]}</p></div>', unsafe_allow_html=True)
    with fc2:
        st.markdown(f'<div class="bg-emerald-50 rounded-2xl border border-emerald-200 shadow-soft p-5"><p class="text-xs font-bold text-emerald-600 uppercase tracking-wide mb-2">\u2705 Ideal Answer</p><p class="text-gray-700 text-sm leading-relaxed">{ev["ideal_answer"]}</p></div>', unsafe_allow_html=True)
    fc3, fc4 = st.columns(2)
    with fc3:
        st.markdown(f'<div class="bg-white rounded-2xl border border-gray-100 shadow-soft p-5"><p class="text-xs font-bold text-gray-400 uppercase tracking-wide mb-2">\U0001f3af Skill Demonstrated</p>{badge(q_topic, "brand")}</div>', unsafe_allow_html=True)
    with fc4:
        tip = ev.get("tip", "Review the ideal answer and practice similar questions.")
        st.markdown(f'<div class="bg-amber-50 rounded-2xl border border-amber-200 shadow-soft p-5"><p class="text-xs font-bold text-amber-600 uppercase tracking-wide mb-2">\U0001f4a1 Improvement Tip</p><p class="text-gray-700 text-sm leading-relaxed">{tip}</p></div>', unsafe_allow_html=True)
    st.markdown("")
    st.progress(q_num / total)
    if q_num < total:
        if st.button("Next Question \u2192", key="btn_next", use_container_width=True):
            st.session_state.current_question += 1; st.session_state.cached_question = None
            st.session_state.cached_difficulty = None; st.session_state.cached_topic = None
            st.session_state.last_evaluation = None; st.session_state.screen = "interview"; st.rerun()
    else:
        if st.button("See Final Report \u2192", key="btn_report", use_container_width=True):
            with st.spinner("\U0001f4ca Generating final report\u2026"):
                try:
                    resp = requests.post(f"{API_BASE}/final-report", json={"scores": st.session_state.scores, "domain": st.session_state.domain}, timeout=15)
                    st.session_state.report_data = resp.json()
                except Exception:
                    a = sum(st.session_state.scores) / max(len(st.session_state.scores), 1)
                    st.session_state.report_data = {"average_score": round(a, 2), "performance": "Strong" if a >= 7 else "Average" if a >= 4 else "Needs Practice", "total_questions": len(st.session_state.scores)}
                try:
                    resp2 = requests.post(f"{API_BASE}/generate-summary", json={"domain": st.session_state.domain, "questions": st.session_state.questions, "answers": st.session_state.answers, "scores": st.session_state.scores, "feedbacks": st.session_state.feedbacks, "session_id": st.session_state.session_id}, timeout=45)
                    st.session_state.summary_data = resp2.json()
                except Exception:
                    st.session_state.summary_data = None
            st.session_state.screen = "report"; st.rerun()

# === REPORT ===
elif st.session_state.screen == "report":
    st.markdown(progress_steps(["Setup", "Camera", "Interview", "Results"], 3), unsafe_allow_html=True)
    st.balloons()
    report = st.session_state.report_data or {}
    summary = st.session_state.summary_data or {}
    avg = report.get("average_score", 0)
    perf = report.get("performance", "N/A")
    total = report.get("total_questions", len(st.session_state.scores))
    hiring = summary.get("hiring_recommendation", "N/A")
    hc = {"Strong Yes": "green", "Yes": "green", "Maybe": "yellow", "No": "red"}
    h_badge_type = hc.get(hiring, "gray")
    candidate = st.session_state.candidate_name or "Candidate"
    role = st.session_state.jd_data.get("role", "") if st.session_state.jd_data else ""
    dom = st.session_state.domain
    # Hero card
    st.markdown(f"""<div class="bg-gradient-to-br from-brand-500 to-purple-600 rounded-3xl p-8 text-white animate-fade-in">
      <div class="text-5xl mb-4">\U0001f3c6</div>
      <h2 class="font-display text-3xl font-extrabold mb-1">Interview Complete!</h2>
      <p class="text-brand-100 mb-6">{role + " \u00b7 " if role else ""}{dom} \u00b7 {total} Questions</p>
      <div class="flex justify-center mb-4"><div class="w-24 h-24 bg-white/20 rounded-full flex items-center justify-center">
        <span class="font-display text-4xl font-extrabold">{avg}</span></div></div>
      <div class="inline-flex items-center gap-2 px-4 py-2 bg-white/20 rounded-full text-sm font-semibold">{hiring}</div></div>""", unsafe_allow_html=True)
    st.markdown("")
    if summary:
        c1, c2, c3 = st.columns(3)
        with c1:
            items = "".join(f'<div class="flex items-start gap-3 bg-white rounded-xl border border-gray-100 p-3 mb-2"><span class="text-lg">\u2705</span><p class="text-sm text-gray-700">{s}</p></div>' for s in summary.get("strengths", []))
            st.markdown(f'<div><h4 class="font-semibold text-gray-900 mb-3">\U0001f4aa Strengths</h4>{items}</div>', unsafe_allow_html=True)
        with c2:
            items = "".join(f'<div class="flex items-start gap-3 bg-white rounded-xl border border-gray-100 p-3 mb-2"><span class="text-lg">\U0001f4a1</span><p class="text-sm text-gray-700">{s}</p></div>' for s in summary.get("improvements", []))
            st.markdown(f'<div><h4 class="font-semibold text-gray-900 mb-3">\U0001f4c8 Improve</h4>{items}</div>', unsafe_allow_html=True)
        with c3:
            plan = summary.get("study_plan", "")
            st.markdown(f'<div><h4 class="font-semibold text-gray-900 mb-3">\U0001f4da Study Plan</h4><div class="bg-white rounded-xl border border-gray-100 p-3"><p class="text-sm text-gray-700">{plan}</p></div></div>', unsafe_allow_html=True)
        if summary.get("summary"):
            st.markdown(card(f'<div class="flex items-center gap-2 mb-2"><span class="text-lg">\U0001f4dd</span><span class="font-semibold text-gray-900">Summary</span></div><p class="text-sm text-gray-600 leading-relaxed">{summary["summary"]}</p>'), unsafe_allow_html=True)
    st.markdown('<div style="border-bottom:1px solid #E5E7EB;margin:1.5rem 0;"></div>', unsafe_allow_html=True)
    st.markdown('<div class="font-display text-lg font-bold text-gray-900 mb-3">\U0001f4cb Full Q&A History</div>', unsafe_allow_html=True)
    for i in range(len(st.session_state.questions)):
        sc = st.session_state.scores[i]
        dl = st.session_state.difficulties[i] if i < len(st.session_state.difficulties) else ""
        with st.expander(f"Question {i+1} \u2014 {dl} \u2014 Score: {sc}/10"):
            st.markdown(f"**Question:** {st.session_state.questions[i]}")
            st.markdown(f"**Your Answer:** {st.session_state.answers[i]}")
            sc_c = "#10B981" if sc >= 7 else "#F59E0B" if sc >= 4 else "#EF4444"
            st.markdown(f'**Score:** <span style="color:{sc_c};font-weight:700;">{sc}/10</span>', unsafe_allow_html=True)
            st.markdown(f"**Feedback:** {st.session_state.feedbacks[i]}")
            if st.session_state.ideal_answers[i]: st.markdown(f"**Ideal Answer:** {st.session_state.ideal_answers[i]}")
    st.markdown("")
    rt = f"InterviewAI Pro Report\n{'='*40}\nCandidate: {candidate}\n"
    if role: rt += f"Role: {role}\n"
    rt += f"Domain: {dom}\nAverage Score: {avg}\nPerformance: {perf}\nHiring: {hiring}\n\n"
    if summary:
        rt += f"Strengths: {', '.join(summary.get('strengths', []))}\nImprove: {', '.join(summary.get('improvements', []))}\nStudy Plan: {summary.get('study_plan', '')}\n\n"
    for i in range(len(st.session_state.questions)):
        rt += f"\nQ{i+1}: {st.session_state.questions[i]}\nAnswer: {st.session_state.answers[i]}\nScore: {st.session_state.scores[i]}/10\nFeedback: {st.session_state.feedbacks[i]}\n"
    st.download_button("\U0001f4e5 Download Report", data=rt, file_name="interview_report.txt", mime="text/plain", use_container_width=True)
    st.markdown("")
    if st.button("\U0001f504 Start New Interview", key="btn_restart", use_container_width=True):
        reset_session(); st.rerun()

# === TERMINATED ===
elif st.session_state.screen == "terminated":
    st.markdown(f"""<div class="max-w-md mx-auto text-center py-12 animate-fade-in">
      <div class="w-24 h-24 bg-red-50 rounded-3xl flex items-center justify-center text-5xl mx-auto mb-4">\U0001f6ab</div>
      <h2 class="font-display text-2xl font-bold text-gray-900 mb-2">Interview Terminated</h2>
      <p class="text-gray-400 mb-6">You looked away from the screen too many times. This session has been ended.</p>
      <div class="bg-red-50 rounded-2xl border border-red-200 p-5 mb-6 text-left">
        <p class="text-xs font-bold text-red-500 uppercase tracking-wide mb-2">\u26a0\ufe0f Violation</p>
        <p class="text-sm text-gray-700">{st.session_state.warnings} gaze warnings \u00b7 Session ended</p></div></div>""", unsafe_allow_html=True)
    if st.session_state.scores:
        st.markdown(section_header("Partial Results", "", "\U0001f4cb"), unsafe_allow_html=True)
        avg = sum(st.session_state.scores) / max(len(st.session_state.scores), 1)
        pc1, pc2 = st.columns(2)
        with pc1: st.markdown(stat_card("\U0001f4ca", f"{len(st.session_state.scores)}/{st.session_state.total_questions}", "Questions Answered", "brand"), unsafe_allow_html=True)
        with pc2: st.markdown(stat_card("\U0001f3af", f"{avg:.1f}/10", "Average Score", "yellow"), unsafe_allow_html=True)
        for i in range(len(st.session_state.questions)):
            with st.expander(f"Q{i+1} \u2014 Score: {st.session_state.scores[i]}/10"):
                st.markdown(f"**Question:** {st.session_state.questions[i]}")
                st.markdown(f"**Your Answer:** {st.session_state.answers[i]}")
                st.markdown(f"**Feedback:** {st.session_state.feedbacks[i]}")
    st.markdown("")
    if st.button("\U0001f504 Try Again", key="btn_try_again", use_container_width=True):
        reset_session(); st.rerun()
