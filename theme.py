TAILWIND = """
<script src="https://cdn.tailwindcss.com"></script>
<script>
tailwind.config = {
  theme: {
    extend: {
      fontFamily: {
        sans: ['Plus Jakarta Sans', 'sans-serif'],
        display: ['Sora', 'sans-serif'],
      },
      colors: {
        brand: {
          50:  '#EEF0FF',
          100: '#DDE1FF',
          200: '#BCC3FF',
          300: '#8B93FF',
          400: '#6366F1',
          500: '#5B5FED',
          600: '#4347D9',
          700: '#3335B5',
          800: '#252792',
          900: '#1A1D78',
        },
        surface: {
          50:  '#FAFBFF',
          100: '#F0F2FF',
          200: '#E8EAFF',
        },
      },
      boxShadow: {
        'soft':  '0 2px 15px rgba(91,95,237,0.08)',
        'card':  '0 4px 24px rgba(91,95,237,0.10)',
        'hover': '0 8px 30px rgba(91,95,237,0.18)',
        'glow':  '0 0 40px rgba(91,95,237,0.20)',
      },
      borderRadius: {
        'xl2': '1.25rem',
        'xl3': '1.5rem',
      },
      animation: {
        'fade-in':    'fadeIn 0.4s ease-out',
        'slide-up':   'slideUp 0.4s ease-out',
        'slide-right':'slideRight 0.3s ease-out',
        'pulse-soft': 'pulseSoft 2s infinite',
        'bounce-soft':'bounceSoft 1s infinite',
        'spin-slow':  'spin 3s linear infinite',
        'progress':   'progress 1s ease-out',
      },
      keyframes: {
        fadeIn:    { from: { opacity: '0' },              to: { opacity: '1' } },
        slideUp:   { from: { opacity: '0', transform: 'translateY(20px)' }, to: { opacity: '1', transform: 'translateY(0)' } },
        slideRight:{ from: { opacity: '0', transform: 'translateX(-20px)' }, to: { opacity: '1', transform: 'translateX(0)' } },
        pulseSoft: { '0%,100%': { opacity: '1' }, '50%': { opacity: '0.6' } },
        bounceSoft:{ '0%,100%': { transform: 'translateY(0)' }, '50%': { transform: 'translateY(-6px)' } },
        progress:  { from: { width: '0%' }, to: { width: '100%' } },
      },
    }
  }
}
</script>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Sora:wght@600;700;800&display=swap" rel="stylesheet">
<style>
  .stApp { background: #FAFBFF !important; }
  section[data-testid="stSidebar"] { background: #FFFFFF !important; border-right: 1px solid #E5E7EB !important; box-shadow: 4px 0 20px rgba(91,95,237,0.06) !important; }
  .stButton > button { all: unset; display: block; width: 100%; text-align: center; cursor: pointer; background: linear-gradient(135deg,#5B5FED,#8B5CF6) !important; color: white !important; border-radius: 14px !important; padding: 0.7rem 1.5rem !important; font-weight: 600 !important; font-size: 0.95rem !important; box-shadow: 0 4px 15px rgba(91,95,237,0.25) !important; transition: all 0.25s !important; }
  .stButton > button:hover { transform: translateY(-2px) !important; box-shadow: 0 8px 25px rgba(91,95,237,0.35) !important; }
  .stTextArea textarea { background: #fff !important; border: 1.5px solid #E5E7EB !important; border-radius: 14px !important; color: #1A1D3B !important; font-size: 0.95rem !important; }
  .stTextArea textarea:focus { border-color: #5B5FED !important; box-shadow: 0 0 0 4px rgba(91,95,237,0.1) !important; }
  .stSelectbox > div > div { background: #fff !important; border: 1.5px solid #E5E7EB !important; border-radius: 14px !important; }
  .stProgress > div > div { background: linear-gradient(90deg,#5B5FED,#8B5CF6,#00C9A7) !important; border-radius: 10px !important; }
  .stTabs [data-baseweb="tab-list"] { background: #F0F2FF !important; border-radius: 14px !important; padding: 4px !important; }
  .stTabs [aria-selected="true"] { background: #fff !important; color: #5B5FED !important; font-weight: 600 !important; border-radius: 10px !important; }
  div[data-testid="metric-container"] { background: #fff !important; border: 1px solid #E5E7EB !important; border-radius: 18px !important; box-shadow: 0 2px 12px rgba(0,0,0,0.04) !important; }
  .stExpander { border: 1px solid #E5E7EB !important; border-radius: 14px !important; background: #fff !important; }
  input[type="range"] { accent-color: #5B5FED !important; }
  .stFileUploader { border: 2px dashed #BCC3FF !important; border-radius: 16px !important; background: #F0F2FF !important; }
</style>
"""

def card(content, extra_classes=""):
    return f'<div class="bg-white rounded-2xl shadow-card border border-gray-100 p-6 animate-fade-in {extra_classes}">{content}</div>'

def badge(text, color="brand"):
    colors = {
        "brand":   "bg-brand-50 text-brand-600 border border-brand-200",
        "green":   "bg-green-50 text-green-600 border border-green-200",
        "yellow":  "bg-yellow-50 text-yellow-600 border border-yellow-200",
        "red":     "bg-red-50 text-red-600 border border-red-200",
        "gray":    "bg-gray-100 text-gray-500 border border-gray-200",
    }
    cls = colors.get(color, colors["brand"])
    return f'<span class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold {cls}">{text}</span>'

def difficulty_badge(level):
    mapping = {
        "Easy":   ("bg-emerald-50 text-emerald-600 border border-emerald-200", "●"),
        "Medium": ("bg-amber-50 text-amber-600 border border-amber-200",       "●"),
        "Hard":   ("bg-red-50 text-red-600 border border-red-200",             "●"),
    }
    cls, dot = mapping.get(level, mapping["Medium"])
    return f'<span class="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-bold {cls}">{dot} {level}</span>'

def score_ring(score, size="lg"):
    if score >= 7:   color, bg = "#10B981", "#ECFDF5"
    elif score >= 4: color, bg = "#F59E0B", "#FFFBEB"
    else:            color, bg = "#EF4444", "#FEF2F2"
    dim = "80px" if size == "lg" else "56px"
    font = "1.6rem" if size == "lg" else "1.1rem"
    return f'''
    <div style="width:{dim};height:{dim};border-radius:50%;background:{bg};
         border:3px solid {color};display:flex;align-items:center;
         justify-content:center;font-weight:800;font-size:{font};
         color:{color};font-family:Sora,sans-serif;box-shadow:0 4px 12px {color}33;">
      {score}
    </div>'''

def skill_tag(skill, matched=True):
    if matched:
        return f'<span class="inline-flex items-center gap-1 px-2.5 py-1 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded-full text-xs font-medium mr-1 mb-1">✓ {skill}</span>'
    return f'<span class="inline-flex items-center gap-1 px-2.5 py-1 bg-red-50 text-red-600 border border-red-200 rounded-full text-xs font-medium mr-1 mb-1">✗ {skill}</span>'

def section_header(title, subtitle="", icon=""):
    return f'''
    <div class="mb-6 animate-slide-up">
      <div class="flex items-center gap-3 mb-1">
        <span class="text-2xl">{icon}</span>
        <h2 class="font-display text-2xl font-bold text-gray-900">{title}</h2>
      </div>
      {'<p class="text-gray-500 text-sm ml-10">' + subtitle + '</p>' if subtitle else ''}
    </div>'''

def stat_card(icon, value, label, color="brand"):
    colors = {
        "brand":  ("bg-brand-50",  "text-brand-500"),
        "green":  ("bg-green-50",  "text-green-500"),
        "yellow": ("bg-yellow-50", "text-yellow-500"),
        "red":    ("bg-red-50",    "text-red-500"),
    }
    icon_bg, icon_col = colors.get(color, colors["brand"])
    return f'''
    <div class="bg-white rounded-2xl border border-gray-100 shadow-soft p-5 flex items-center gap-4 animate-fade-in">
      <div class="w-12 h-12 {icon_bg} rounded-xl flex items-center justify-center text-xl {icon_col}">{icon}</div>
      <div>
        <div class="text-2xl font-bold font-display text-gray-900">{value}</div>
        <div class="text-xs text-gray-400 font-medium">{label}</div>
      </div>
    </div>'''

def progress_steps(steps, current):
    items = ""
    for i, step in enumerate(steps):
        if i < current:
            dot_cls = "w-8 h-8 rounded-full bg-brand-500 text-white flex items-center justify-center text-xs font-bold"
            line_cls = "flex-1 h-0.5 bg-brand-400"
            label_cls = "text-xs text-brand-500 font-semibold mt-1"
            icon = "✓"
        elif i == current:
            dot_cls = "w-8 h-8 rounded-full bg-brand-500 text-white flex items-center justify-content text-xs font-bold ring-4 ring-brand-100"
            line_cls = "flex-1 h-0.5 bg-gray-200"
            label_cls = "text-xs text-brand-600 font-bold mt-1"
            icon = str(i + 1)
        else:
            dot_cls = "w-8 h-8 rounded-full bg-gray-100 text-gray-400 flex items-center justify-center text-xs font-semibold"
            line_cls = "flex-1 h-0.5 bg-gray-200"
            label_cls = "text-xs text-gray-400 mt-1"
            icon = str(i + 1)
        connector = f'<div class="{line_cls}"></div>' if i < len(steps) - 1 else ""
        items += f'''
        <div class="flex flex-col items-center">
          <div class="{dot_cls}">{icon}</div>
          <span class="{label_cls}">{step}</span>
        </div>
        {connector}'''
    return f'<div class="flex items-start justify-between px-4 py-3 bg-white rounded-2xl border border-gray-100 shadow-soft mb-6">{items}</div>'
